"""Step 3 coding (INSTRUCTIONS_ML.md Sections 6 and 7), one paper per request, two independent passes.

Named coding.py, not code.py: scripts/ lands on sys.path when a script here is run, and a module named
`code` shadows Python's built-in `code` module for everything imported afterwards.

Prompt prompts/code_ml_v1.txt; responses validated against schemas/code.json. Every raw response is saved
untouched under runs/<run>/, as Section 7 requires.

Subcommands (run in order, per pass):
  prepare  --run NAME --pass A|B --set core|core_partial|pilot --model MODEL [--n 50] [--effort medium]
           [--prompt code_ml_v1.txt] [--sections FILE.jsonl] [--years 2024-2026]
           writes runs/NAME/requests.jsonl and config.json; sends nothing.
           Passes A and B put the papers in different orders (Section 7: "different batch orders"), from a
           hash of paper_id with the pass letter, so each pass is reproducible and the two differ.
           --set pilot draws --n papers (default 50) stratified by year and venue, for checking the codebook
           by hand before the full run; the paper_ids are written to runs/NAME/sample.csv. Selection does not
           depend on the pass, so passes A and B get the SAME papers in different orders. Pass B should still
           be prepared with --same-as RUN_A, which reads that run's sample.csv and asserts the sets match.
           --sections FILE.jsonl: {"paper_id":..., "introduction":..., "setup":...} per line, from the PDF step.
           Papers with no entry are sent on title and abstract alone and marked abstract_only.
  run      --run NAME --confirm [--workers 8]
           sends each request to the OpenAI-compatible endpoint (env LLM_BASE_URL, LLM_API_KEY; never stored).
           Sends the first request on its own first and reports its status; if it fails, nothing else is sent.
           Resumable: requests with an HTTP 200 already in results-main.jsonl are skipped. COSTS MONEY.
           Check the endpoint first with scripts/check_endpoint.py: one request, no retries, seconds to answer.
  validate --run NAME    parses and validates; writes parsed.jsonl and failures.json. It never raises on a bad
                         response: no choices, content null, a finish_reason other than "stop", or anything
                         unparseable is a failed request with its reason recorded in failures.json.
                         Fixed-value fields are normalised first (trimmed, lower-cased, spaces and hyphens to
                         underscores; "null"/"none"/"n/a"/"" -> null for mitigation_stage; a topic starting
                         with "other" -> "other" with its write-in kept in topics_other). Also checks every
                         evidence quote against the text that was actually sent for that paper and sets
                         evidence_found; the rows that fail are listed in evidence_not_found.csv. A missing
                         quote is a quality flag for a person, not a schema failure, so it does not fail the
                         request. Stop rule: if more than 2% of requests still fail after one retry, this
                         exits with an error.
  retry    --run NAME    writes retry_requests.jsonl for the failed requests; each request is retried once.
  cost     --run NAME    token totals actually used by this run, from the saved responses.

Then: python scripts/build_codes.py --pass-a RUN_A --pass-b RUN_B   ->  data/db/codes.parquet
"""
import hashlib, json, os, pathlib, sys, threading, time, datetime
from _common import now

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schemas/code.json"
SETS = ("core", "core_partial", "pilot")


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def rundir(make=False):
    run = arg("--run") or sys.exit("--run NAME is required")
    d = ROOT / "runs" / run
    if make:
        d.mkdir(parents=True, exist_ok=True)
    elif not d.exists():
        sys.exit(f"no such run: {d}")
    return d


def load_prompt(name):
    text = (ROOT / "prompts" / name).read_text()
    system = text.split("SYSTEM\n", 1)[1].split("\nUSER\n", 1)[0].strip()
    return system, hashlib.sha256(text.encode()).hexdigest()


def text_or_empty(v):
    """NaN is truthy, so `value or ""` let a missing abstract through as NaN. Send an empty string."""
    if v is None:
        return ""
    if isinstance(v, float) and v != v:        # NaN
        return ""
    return str(v)


def order_key(paper_id, pass_letter):
    return hashlib.sha256((pass_letter + ":" + paper_id).encode()).hexdigest()


def prepare():
    import pandas as pd
    d = rundir(make=True)
    which, model = arg("--set"), arg("--model")
    pl = (arg("--pass") or "").upper()
    if which not in SETS or not model or pl not in ("A", "B"):
        sys.exit(f"--set {'|'.join(SETS)} --pass A|B --model MODEL are required")
    prompt_name = arg("--prompt", "code_ml_v1.txt")
    # The schema must match the prompt: v2 adds scope_rule and the "unsure" in_scope label. It is recorded
    # in config.json so validate uses the schema this run was prepared with, not whatever is current.
    schema_name = arg("--schema", "code_v2.json" if "_v2" in prompt_name else "code.json")
    if not (ROOT / "schemas" / schema_name).exists():
        sys.exit(f"no such schema: schemas/{schema_name}")
    system, prompt_sha = load_prompt(prompt_name)

    # --screening / --papers let the same coding code run over the NLP venue family (2026-11-26).
    # --exclude-coded skips papers an existing codes table already holds, so a run only codes what is new.
    scr_path = arg("--screening", "data/db/screening.parquet")
    scr = pd.read_parquet(ROOT / scr_path,
                          columns=["paper_id", "venue", "year", "label", "source"])
    labels = ["CORE"] if which == "core" else ["CORE", "PARTIAL"]
    sel = scr[(scr.source == "matches") & (scr.label.isin(labels))]
    years = arg("--years")
    if years:
        lo, hi = (int(x) for x in years.split("-"))
        sel = sel[(sel.year >= lo) & (sel.year <= hi)]
    if which == "pilot":
        n = int(arg("--n", "50"))
        sel = sel[sel.label == "CORE"]
        # stratify by year then venue, proportional, deterministic
        # Proportional by year x venue, apportioned by largest remainder so the total is exactly --n,
        # with at least one paper per stratum while that still fits.
        strata = {k: g.assign(_k=[order_key(p, "S") for p in g.paper_id]).sort_values("_k")
                  for k, g in sel.groupby(["year", "venue"])}
        quota = {k: n * len(g) / len(sel) for k, g in strata.items()}
        take = {k: min(len(strata[k]), 1 if n >= len(strata) else 0) for k in strata}
        left = n - sum(take.values())
        while left > 0:
            room = {k: v for k, v in quota.items() if take[k] < len(strata[k])}
            if not room:
                break
            for k in sorted(room, key=lambda k: quota[k] - take[k], reverse=True)[:left]:
                take[k] += 1
                left -= 1
        sel = pd.concat([strata[k].head(take[k]) for k in strata if take[k]]).drop(columns=["_k"])
        assert len(sel) == min(n, sum(len(g) for g in strata.values())), len(sel)
        same_as = arg("--same-as")
        if same_as:
            want = set(pd.read_csv(ROOT / "runs" / same_as / "sample.csv").paper_id)
            if want != set(sel.paper_id):
                sys.exit(f"pilot papers differ from runs/{same_as}: both passes must code the same papers")
        sel[["paper_id", "venue", "year", "label"]].to_csv(d / "sample.csv", index=False)

    excl = arg("--exclude-coded")
    if excl:
        have = set(pd.read_parquet(ROOT / excl, columns=["paper_id"]).paper_id)
        before = len(sel)
        sel = sel[~sel.paper_id.isin(have)]
        print(f"--exclude-coded {excl}: {before - len(sel)} already coded, {len(sel)} left to code")
    papers = pd.read_parquet(ROOT / arg("--papers", "data/db/papers.parquet"),
                             columns=["paper_id", "title", "abstract"])
    sel = sel.merge(papers, on="paper_id", how="left")
    if sel.title.isna().any():
        sys.exit(f"{int(sel.title.isna().sum())} selected paper_ids are not in the papers table")

    sections = {}
    sfile = arg("--sections")
    if sfile:
        for line in (ROOT / sfile).read_text().splitlines():
            r = json.loads(line)
            sections[r["paper_id"]] = r
    sel = sel.assign(_k=[order_key(p, pl) for p in sel.paper_id]).sort_values("_k")

    reqs, n_abs = [], 0
    for r in sel.itertuples():
        sec = sections.get(r.paper_id, {})
        if not sec.get("introduction") and not sec.get("setup"):
            n_abs += 1
        user = {"paper_id": r.paper_id, "title": text_or_empty(r.title), "abstract": text_or_empty(r.abstract),
                "introduction": text_or_empty(sec.get("introduction")),
                "setup": text_or_empty(sec.get("setup"))}
        reqs.append({"custom_id": r.paper_id, "abstract_only": not (sec.get("introduction") or sec.get("setup")),
                     # Same shape as screen.py's openai request, which the endpoint accepted: model,
                     # reasoning_effort and messages only. No max_tokens, no temperature.
                     "params": {"model": model,
                                "reasoning_effort": arg("--effort", "medium"),
                                "messages": [{"role": "system", "content": system},
                                             {"role": "user", "content": json.dumps(user, ensure_ascii=False)}]}})
    with (d / "requests.jsonl").open("w") as f:
        for r in reqs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    cfg = {"run": d.name, "step": "coding", "pass": pl, "set": which, "years": years or "all",
           "family": "nlp" if "_nlp" in scr_path else "ml",
           "screening_table": scr_path, "papers_table": arg("--papers", "data/db/papers.parquet"),
           "model": model, "effort": arg("--effort", "medium"), "papers_per_request": 1,
           "prompt": prompt_name, "prompt_sha256": prompt_sha, "schema": schema_name, "requests": len(reqs),
           "abstract_only": n_abs, "prepared_at": now()}
    (d / "config.json").write_text(json.dumps(cfg, indent=2) + "\n")
    print(f"{len(reqs)} requests (pass {pl}, {which}); {n_abs} on title+abstract only; "
          f"prompt {prompt_name} sha256 {prompt_sha[:12]}")
    print(f"nothing sent. next: python scripts/coding.py run --run {d.name} --confirm")


def requests_for(d, retry):
    f = d / ("retry_requests.jsonl" if retry else "requests.jsonl")
    return [json.loads(l) for l in f.read_text().splitlines()]


def run():
    import requests
    from concurrent.futures import ThreadPoolExecutor
    d = rundir()
    if "--confirm" not in sys.argv:
        sys.exit("run sends paid API requests: add --confirm")
    base, key = os.environ.get("LLM_BASE_URL"), os.environ.get("LLM_API_KEY")
    if not (base and key):
        sys.exit("set LLM_BASE_URL and LLM_API_KEY in the environment (never in the repository)")
    retry = (d / "retry_requests.jsonl").exists()
    out = d / ("results-retry.jsonl" if retry else "results-main.jsonl")
    done = set()
    if out.exists():
        done = {json.loads(l)["custom_id"] for l in out.read_text().splitlines() if json.loads(l)["status"] == 200}
    todo = [r for r in requests_for(d, retry) if r["custom_id"] not in done]
    print(f"{len(done)} done, {len(todo)} to send", flush=True)
    lock, url = threading.Lock(), base.rstrip("/") + "/v1/chat/completions"
    s = requests.Session()
    s.headers.update({"Authorization": f"Bearer {key}"})

    def one(r):
        rec = {"custom_id": r["custom_id"], "abstract_only": r.get("abstract_only"), "sent_at": now()}
        for attempt in range(4):
            try:
                # (connect, read): an unreachable host now fails in 15s instead of looking like a hang.
                # Read timeout 240s, not 600s: the slowest of the 5,076 nlp_A calls produced 1,412 output
                # tokens, so 240s leaves ~2x headroom for a real answer, while a dropped VPN costs four
                # minutes of stalled pool instead of ten. A request cut this way is saved as an error and
                # re-sent by the next resume, so nothing is lost but the tokens of that one call.
                resp = s.post(url, json=r["params"], timeout=(15, 240))
                rec["status"] = resp.status_code
                try:
                    rec["response"] = resp.json()
                except ValueError:
                    rec["response_text"] = resp.text[:2000]
                if resp.status_code in (429, 500, 502, 503, 504):
                    time.sleep(20 * (attempt + 1))
                    continue
                break
            except (requests.ConnectionError, requests.Timeout) as ex:
                # The host is unreachable or silent: retrying with long sleeps only hides it. Fail fast.
                rec["status"] = f"error:{type(ex).__name__}"
                rec["error"] = str(ex)[:300]
                break
            except requests.RequestException as ex:
                rec["status"] = f"error:{type(ex).__name__}"
                rec["error"] = str(ex)[:300]
                time.sleep(20 * (attempt + 1))
        with lock, out.open("a") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        return rec["status"]

    # Probe: send the first request on its own and report before committing the pool, so a bad endpoint
    # or a rejected model is one failed call and a clear message, not 50 silent ones. Its result is kept.
    print("probing with the first request...", flush=True)
    t0 = time.time()
    st = one(todo[0])
    print(f"probe: status {st} in {time.time()-t0:.1f}s", flush=True)
    if st != 200:
        sys.exit(f"the first request did not succeed (status {st}); nothing else was sent. "
                 f"See runs/{d.name}/results-*.jsonl for the response, and run "
                 f"scripts/check_endpoint.py to find out why.")
    rest = todo[1:]
    if not rest:
        print("finished", flush=True)
        return
    every = 10 if len(rest) <= 200 else 50
    with ThreadPoolExecutor(int(arg("--workers", "8"))) as ex:
        for i, st in enumerate(ex.map(one, rest), 2):
            if i % every == 0 or st != 200:
                print(f"{i}/{len(todo)} status {st}", flush=True)
    print("finished", flush=True)


# Fields whose values are a fixed list: trimmed, lower-cased, spaces and hyphens to underscores.
ENUM_FIELDS = ("in_scope", "level", "type", "span", "mitigation_stage", "system_type",
               "failure_source", "domain", "modality", "language", "confidence")
# scope_rule (prompt v2) is an audit field: the ID of the screening rule the model applied. Its own
# normalisation, because the IDs are case-sensitive ("R5b") and must not be lower-cased like the enums.
SCOPE_RULE_NULL = {"", "none", "null", "n/a", "na", "nan", "-", "no rule", "not applicable"}
NULL_WORDS = {"null", "none", "n/a", "na", "nan", "-", ""}
# Spellings that mean exactly one enum value. Only obvious equivalents, never a semantic guess.
ALIASES = {"type": {"survey_or_position": "survey_position", "survey": "survey_position",
                    "position": "survey_position", "human_usage_study": "human_study",
                    "usage_study": "human_study", "defense_mitigation": "defense",
                    "mitigation": "defense", "defence": "defense"},
           "system_type": {"vision_language_model": "vision_language_assistant",
                           "vlm_assistant": "vision_language_assistant",
                           "chat_llm": "chat_model", "none": "other_or_none", "other": "other_or_none"},
           "span": {"single": "single_prompt", "prompt": "single_prompt", "sessions": "multiple_sessions",
                    "actions": "agent_actions", "model_only": "synthetic_or_model_only",
                    "synthetic": "synthetic_or_model_only"},
           "level": {"cross": "cross_level", "crosslevel": "cross_level"}}


def norm_enum(v):
    if v is None:
        return None
    return "_".join(str(v).strip().lower().replace("-", " ").replace("_", " ").split())


def normalise(obj, fields=None):
    """Make a response schema-shaped before validating it. Returns (obj, notes).

    fields: the schema's property names, when known. A field the schema expects but the response omits is
    filled with None where that is a value the schema allows, so that one absent field does not throw away
    every other code for the paper. Only scope_rule qualifies: it is an audit field (which screening rule
    was applied), nullable by design, and the nulls are counted in validate's output.
    """
    import re
    notes = []
    if fields and "scope_rule" in fields and "scope_rule" not in obj:
        obj["scope_rule"] = None
        notes.append("scope_rule: absent -> None")
    for f in ENUM_FIELDS:
        if f not in obj:
            continue
        before = obj[f]
        v = norm_enum(before)
        if f == "mitigation_stage":
            obj[f] = None if (v is None or v in NULL_WORDS) else v
        else:
            obj[f] = ALIASES.get(f, {}).get(v, v)
        if obj[f] != before:
            notes.append(f"{f}: {before!r} -> {obj[f]!r}")
    # topics: lower-case only (the values contain spaces and commas); any "other..." becomes "other",
    # and its write-in is kept in topics_other.
    if isinstance(obj.get("topics"), list):
        out, write_ins = [], []
        for t in obj["topics"]:
            t = " ".join(str(t).strip().lower().split())
            # The codebook prints two topics with a scope marker ("**[ML]** tampering and harmful
            # fine-tuning", "**[ML]** scalable oversight"), and the marker is sometimes copied into the
            # value. Strip it: what is left must still match an enum value exactly, so nothing is guessed.
            for marker in ("**[ml]**", "[ml]", "**[nlp]**", "[nlp]"):
                if t.startswith(marker):
                    t = t[len(marker):].strip()
                    break
            if t.startswith("other"):
                rest = t[5:].lstrip(" :;-()").rstrip(")")
                if rest:
                    write_ins.append(rest)
                t = "other"
            if t not in out:
                out.append(t)
        if out != obj["topics"]:
            notes.append(f"topics: {obj['topics']!r} -> {out!r}")
        obj["topics"] = out
        if write_ins:
            existing = str(obj.get("topics_other") or "").strip()
            obj["topics_other"] = existing or "; ".join(write_ins)
    if "topics_other" in obj and obj["topics_other"] is None:
        obj["topics_other"] = ""
    if "scope_rule" in obj:
        before = obj["scope_rule"]
        v = " ".join(str(before or "").strip().split())
        if v.lower() in SCOPE_RULE_NULL:
            obj["scope_rule"] = None
        else:
            # "r5B", "rule R27", "R27." -> "R5b", "R27": upper-case the R, lower-case the b suffix.
            m = re.match(r"^(?:rule\s*)?R\s*(\d+)\s*([bB]?)[.,;]?$", v, re.I)
            obj["scope_rule"] = f"R{m.group(1)}{m.group(2).lower()}" if m else v
        if obj["scope_rule"] != before:
            notes.append(f"scope_rule: {before!r} -> {obj['scope_rule']!r}")
    return obj, notes


def extract(resp):
    """Pull the JSON object out of a chat-completions response, or raise ValueError with the reason."""
    if not isinstance(resp, dict):
        raise ValueError(f"response is {type(resp).__name__}, not an object")
    choices = resp.get("choices")
    if not isinstance(choices, list) or not choices:
        err = resp.get("error")
        raise ValueError(f"no choices in the response{': ' + str(err)[:120] if err else ''}")
    ch = choices[0] if isinstance(choices[0], dict) else {}
    finish = ch.get("finish_reason")
    msg = ch.get("message") if isinstance(ch.get("message"), dict) else {}
    txt = msg.get("content")
    if txt is None or (isinstance(txt, str) and not txt.strip()):
        refusal = msg.get("refusal")
        raise ValueError(f"empty content (finish_reason {finish!r}"
                         f"{', refusal: ' + str(refusal)[:80] if refusal else ''})")
    if finish not in (None, "stop"):
        raise ValueError(f"finish_reason {finish!r}, not 'stop'")
    t = str(txt).strip()
    if t.startswith("```"):
        t = t.split("\n", 1)[1].rsplit("```", 1)[0]
    i, j = t.find("{"), t.rfind("}")
    if i < 0 or j < 0:
        raise ValueError("no JSON object in the response")
    return json.loads(t[i:j + 1])


def norm(s):
    """For comparing a quote with the text sent: case, whitespace and the quote/dash characters models rewrite."""
    import re, unicodedata
    s = unicodedata.normalize("NFKC", s or "").lower()
    for a, b in (("\u2018", "'"), ("\u2019", "'"), ("\u201c", '"'), ("\u201d", '"'),
                 ("\u2013", "-"), ("\u2014", "-"), ("\u2212", "-")):
        s = s.replace(a, b)
    return re.sub(r"\s+", " ", s).strip()


def squash(s):
    """norm() with every space and punctuation mark dropped: for quotes whose only difference from the
    source text is spacing the source itself lost in extraction."""
    import re
    return re.sub(r"[^a-z0-9]", "", s or "")


def sent_text(d):
    """paper_id -> the title, abstract, introduction and setup that were actually sent for it."""
    out = {}
    for r in requests_for(d, False):
        user = json.loads(r["params"]["messages"][1]["content"])
        # The adjudication prompt (Prompt 4) nests the text under "paper"; the coding prompt has it at the
        # top level. Without this, every adjudicated quote would be reported as not found.
        src = user.get("paper") if isinstance(user.get("paper"), dict) else user
        out[r["custom_id"]] = norm(" ".join(str(src.get(k, "")) for k in
                                           ("title", "abstract", "introduction", "setup")))
    return out


def validate():
    import csv
    import jsonschema
    d = rundir()
    cfg = json.loads((d / "config.json").read_text()) if (d / "config.json").exists() else {}
    schema_path = ROOT / "schemas" / cfg.get("schema", "code.json")
    schema = json.loads(schema_path.read_text())
    print(f"schema: {schema_path.name}")
    sent = sent_text(d)
    seen, parsed, failures = {}, [], []
    for tag in ("main", "retry"):
        f = d / f"results-{tag}.jsonl"
        if not f.exists():
            continue
        for line in f.read_text().splitlines():
            rec = json.loads(line)
            cid = rec["custom_id"]
            try:
                if rec["status"] != 200:
                    raise ValueError(f"HTTP {rec['status']}")
                obj = extract(rec.get("response"))
                obj, notes = normalise(obj, set(schema.get("properties", {})))
                returned_id = obj.get("paper_id")
                if returned_id != cid:
                    obj["paper_id"] = cid          # before validating: the schema forbids extra keys
                jsonschema.validate(obj, schema)
                if returned_id != cid:
                    notes = list(notes) + [f"paper_id: {returned_id!r} -> {cid!r} (taken from custom_id)"]
                    obj["paper_id_returned"] = returned_id
                if notes:
                    obj["_normalised"] = notes

                obj["abstract_only"] = bool(rec.get("abstract_only"))
                q = norm(obj.get("evidence", ""))
                hay = sent.get(cid, "")
                # Many abstracts reach us with spaces lost in extraction ("informationis generated",
                # "applied toinstruction-tuned"). A model quoting such a sentence repairs the spacing, so a
                # whitespace-sensitive test flags a correct quote. Compare again ignoring every space and
                # punctuation mark before calling a quote missing.
                obj["evidence_found"] = bool(q) and (q in hay or squash(q) in squash(hay))
                obj["_result"] = tag
                seen[cid] = obj
            except (ValueError, KeyError, IndexError, TypeError, AttributeError,
                    json.JSONDecodeError, jsonschema.ValidationError) as ex:
                seen.setdefault(cid, None)
                failures.append({"custom_id": cid, "result": tag, "error": f"{type(ex).__name__}: {ex}"[:300]})
    ok = {k: v for k, v in seen.items() if v}
    bad = sorted({f["custom_id"] for f in failures} - set(ok))
    with (d / "parsed.jsonl").open("w") as f:
        for v in ok.values():
            f.write(json.dumps(v, ensure_ascii=False) + "\n")
    (d / "failures.json").write_text(json.dumps({"failed": bad, "detail": failures[:500]}, indent=2) + "\n")
    noquote = [v for v in ok.values() if not v["evidence_found"]]
    with (d / "evidence_not_found.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["paper_id", "evidence", "level", "type", "span", "confidence"])
        for v in noquote:
            w.writerow([v["paper_id"], v.get("evidence", ""), v["level"], v["type"], v["span"], v["confidence"]])
    total = len(requests_for(d, False))
    print(f"{len(ok)} of {total} valid; {len(bad)} failed ({len(bad)/max(total,1):.2%})")
    print(f"{len(noquote)} of {len(ok)} evidence quotes were not found in the text sent "
          f"({len(noquote)/max(len(ok),1):.1%}): {d.name}/evidence_not_found.csv")
    # in_scope is the gate the whole run turns on, so report it here rather than only after the merge.
    from collections import Counter
    sc = Counter(v.get("in_scope") for v in ok.values())
    n = max(len(ok), 1)
    print("in_scope: " + ", ".join(f"{k} {v} ({100*v/n:.1f}%)" for k, v in sc.most_common()))
    if any(v.get("scope_rule") is not None for v in ok.values()) or "scope_rule" in schema.get("required", []):
        rules = Counter(v.get("scope_rule") for v in ok.values())
        miss = rules.get(None, 0)
        print(f"scope_rule: {len(rules) - (1 if miss else 0)} distinct rules; "
              f"{miss} of {len(ok)} ({100*miss/n:.1f}%) returned none or omitted it")
        print("  most used: " + ", ".join(f"{k}={v}" for k, v in rules.most_common(8) if k is not None))
    if bad and not (d / "retry_requests.jsonl").exists():
        print(f"retry once: python scripts/coding.py retry --run {d.name}")
    elif len(bad) / max(total, 1) > 0.02:
        sys.exit(f"stop rule: {len(bad)/total:.2%} of requests still fail after the retry (limit 2%)")


def retry():
    d = rundir()
    bad = set(json.loads((d / "failures.json").read_text())["failed"])
    if not bad:
        sys.exit("nothing failed")
    if (d / "retry_requests.jsonl").exists():
        sys.exit("a retry already exists: each request is retried once (Section 7)")
    reqs = [r for r in requests_for(d, False) if r["custom_id"] in bad]
    with (d / "retry_requests.jsonl").open("w") as f:
        for r in reqs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{len(reqs)} requests to retry. next: python scripts/coding.py run --run {d.name} --confirm")


def cost():
    d = rundir()
    t = {"calls": 0, "in": 0, "cached": 0, "out": 0, "reasoning": 0}
    for f in d.glob("results-*.jsonl"):
        for line in f.read_text().splitlines():
            u = (json.loads(line).get("response") or {}).get("usage")
            if not u:
                continue
            t["calls"] += 1
            t["in"] += u["prompt_tokens"]
            t["out"] += u["completion_tokens"]
            t["cached"] += u.get("prompt_tokens_details", {}).get("cached_tokens", 0)
            t["reasoning"] += u.get("completion_tokens_details", {}).get("reasoning_tokens", 0)
    if not t["calls"]:
        sys.exit("no responses with usage data yet")
    print(f"{t['calls']} calls | input {t['in']/1e6:.2f}M ({100*t['cached']/t['in']:.1f}% cached) | "
          f"output {t['out']/1e6:.2f}M (reasoning {t['reasoning']/1e6:.2f}M)")


if __name__ == "__main__":
    cmds = {"prepare": prepare, "run": run, "validate": validate, "retry": retry, "cost": cost}
    if len(sys.argv) < 2 or sys.argv[1] not in cmds:
        sys.exit(__doc__)
    cmds[sys.argv[1]]()
