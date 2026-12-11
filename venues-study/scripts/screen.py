"""Step 2 screening through the Claude Message Batches API (INSTRUCTIONS_ML.md Sections 4, 5 and 7).

Prompt prompts/screen_ml_v1.txt (title + abstract, 20 papers per request), responses validated against
schemas/screen.json. Every raw response is saved untouched under runs/<run>/.

Subcommands (run in order):
  prepare  --run NAME --set matches|all|audit --model MODEL [--backend anthropic|openai] [--years 2024-2026]
           [--effort LEVEL] [--per 20] [--sample CSV (for --set audit)] [--prompt screen_ml_v1.txt]
           writes runs/NAME/requests.jsonl and runs/NAME/config.json; sends nothing
           --rescreen RUN (instead of --set): re-sends the requests listed in runs/RUN/failures.json, same papers in
           the same order and same custom_ids; build_screening.py uses them for papers RUN left unscreened
  submit   --run NAME --confirm         backend anthropic: creates the batch (costs money); writes runs/NAME/batch-<n>.json
  run      --run NAME --confirm [--workers 8]
           backend openai: sends each request to an OpenAI-compatible chat-completions endpoint
           (env LLM_BASE_URL, LLM_API_KEY; never stored); resumable, raw responses appended to
           runs/NAME/results-main.jsonl (results-retry.jsonl for the retry batch)
  status   --run NAME                   shows batch progress
  collect  --run NAME                   saves raw results to runs/NAME/results-<n>.jsonl (untouched)
  validate --run NAME                   parses + validates; writes runs/NAME/parsed.jsonl and failures.json;
                                        failed requests can be retried ONCE: `retry --run NAME` then submit/collect
  retry    --run NAME                   writes a retry batch of the failed requests (each retried at most once)

Notes
- Sampling parameters (temperature) are rejected by current models (Claude, and gpt-5.6-luna on the openai backend,
  which accepts only the default 1), so the instruction "temperature 0" cannot be applied; the model ID, effort
  (openai backend: reasoning_effort) and prompt version are recorded instead (decisions.md).
- Papers with no abstract are sent with an empty abstract (2 papers); the label is then from the title alone.
- Stop rule: if more than 2% of requests still fail after the retry, validate exits with an error.
"""
import json, sys, time, hashlib, datetime, pathlib
from _common import now
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
PROMPTS = ROOT / "prompts"
SCHEMA = ROOT / "schemas/screen.json"
SETS = ("matches", "all", "audit")


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def rundir():
    run = arg("--run")
    if not run:
        sys.exit("--run NAME is required")
    return ROOT / "runs" / run


def load_prompt(name="screen_ml_v1.txt"):
    text = (PROMPTS / name).read_text()
    system = text.split("SYSTEM\n", 1)[1].split("\nUSER\n", 1)[0].strip()
    user_head = text.split("\nUSER\n", 1)[1].splitlines()[0]  # "Screen these papers:"
    return system, user_head, hashlib.sha256(text.encode()).hexdigest()


def papers_path():
    """--papers lets the same screening code run over the NLP venue family (2026-11-26)."""
    return ROOT / arg("--papers", "data/db/papers.parquet")


def prefilter_path():
    d = "data/db/prefilter_nlp.parquet" if "_nlp" in str(papers_path()) else "data/db/prefilter.parquet"
    return ROOT / arg("--prefilter", d)


def select(which, years=None):
    p = pd.read_parquet(papers_path(), columns=["paper_id", "title", "abstract"])
    kw = pd.read_parquet(prefilter_path(), columns=["paper_id", "kw_match"])
    p = p.merge(kw)
    if years:
        lo, hi = (int(y) for y in years.split("-"))
        yr = pd.read_parquet(papers_path(), columns=["paper_id", "year"])
        p = p[p.paper_id.isin(yr[(yr.year >= lo) & (yr.year <= hi)].paper_id)]
    if which == "matches":
        p = p[p.kw_match]
    elif which == "audit":
        p = p[p.paper_id.isin(pd.read_csv(ROOT / arg("--sample", "data/db/recall_audit_sample.csv")).paper_id)]
    # deterministic order that mixes venues and years within a request
    p = p.assign(_h=p.paper_id.map(lambda x: hashlib.sha256(x.encode()).hexdigest())).sort_values("_h")
    return p


def prepare():
    d = rundir()
    which, model, rescreen = arg("--set"), arg("--model"), arg("--rescreen")
    if rescreen:
        which = "rescreen"
    if (which not in SETS and not rescreen) or not model:
        sys.exit(f"--set {SETS} (or --rescreen RUN) and --model are required")
    if (d / "requests.jsonl").exists():
        sys.exit(f"{d}/requests.jsonl exists: use a new --run name")
    effort, per = arg("--effort", "medium"), int(arg("--per", "20"))
    backend, years = arg("--backend", "anthropic"), arg("--years")
    if backend not in ("anthropic", "openai"):
        sys.exit("--backend anthropic|openai")
    prompt = arg("--prompt", "screen_ml_v1.txt")
    system, user_head, sha = load_prompt(prompt)
    if rescreen:
        src = ROOT / "runs" / rescreen
        failed = json.loads((src / "failures.json").read_text())
        src_cfg = json.loads((src / "config.json").read_text())
        which, years = f"rescreen of {src_cfg['set']}", src_cfg["years"]
        allp = pd.read_parquet(ROOT / src_cfg.get("papers_table", "data/db/papers.parquet"),
                               columns=["paper_id", "title", "abstract"])
        allp = allp.set_index("paper_id")
        chunks = [(r["custom_id"], allp.loc[r["paper_ids"]].reset_index())
                  for r in requests_for(src) if r["custom_id"] in failed]
        papers = pd.concat([c for _, c in chunks])
    else:
        papers = select(which, years)
        chunks = [(None, papers.iloc[i:i + per]) for i in range(0, len(papers), per)]
    d.mkdir(parents=True)
    n = 0
    with (d / "requests.jsonl").open("w") as f:
        for cid, chunk in chunks:
            items = [{"paper_id": r.paper_id, "title": r.title or "", "abstract": r.abstract or ""}
                     for r in chunk.itertuples()]
            user = user_head + "\n" + json.dumps(items, ensure_ascii=False)
            if backend == "anthropic":
                params = {"model": model, "max_tokens": 16000, "output_config": {"effort": effort},
                          "system": [{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
                          "messages": [{"role": "user", "content": user}]}
            else:  # OpenAI-compatible chat completions; reasoning models reject temperature 0, so none is sent
                params = {"model": model, "reasoning_effort": effort,
                          "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
            f.write(json.dumps({"custom_id": cid or f"s{n:05d}", "paper_ids": [x["paper_id"] for x in items],
                                "params": params}, ensure_ascii=False) + "\n")
            n += 1
    cfg = {"run": d.name, "set": which, "years": years or "2020-2026", "backend": backend, "model": model, "effort": effort, "papers_per_request": per,
           "papers_table": str(papers_path().relative_to(ROOT)),
           "prefilter_table": str(prefilter_path().relative_to(ROOT)),
           "family": "nlp" if "_nlp" in str(papers_path()) else "ml",
           "prompt": prompt, "prompt_sha256": sha, "rescreen_of": rescreen, "schema": SCHEMA.name, "papers": len(papers),
           "requests": n, "prepared_at": now()}
    (d / "config.json").write_text(json.dumps(cfg, indent=1))
    print(json.dumps(cfg, indent=1))


def requests_for(d, retry=False):
    path = d / ("retry_requests.jsonl" if retry else "requests.jsonl")
    return [json.loads(l) for l in path.read_text().splitlines()]


def submit():
    import anthropic
    d = rundir()
    if "--confirm" not in sys.argv:
        sys.exit("submit sends paid API requests: add --confirm")
    retry = (d / "retry_requests.jsonl").exists() and not (d / "batch-retry.json").exists()
    tag = "retry" if retry else "main"
    if (d / f"batch-{tag}.json").exists():
        sys.exit(f"batch-{tag}.json exists: already submitted")
    reqs = requests_for(d, retry)
    client = anthropic.Anthropic()
    batch = client.messages.batches.create(
        requests=[{"custom_id": r["custom_id"], "params": r["params"]} for r in reqs])
    (d / f"batch-{tag}.json").write_text(json.dumps({"batch_id": batch.id, "requests": len(reqs),
                                                     "submitted_at": now()}, indent=1))
    print(tag, batch.id, len(reqs), "requests")


def run():
    """Backend openai: one HTTP request per chunk, resumable (chunks with an HTTP 200 result are skipped)."""
    import os, threading, requests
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
        rec = {"custom_id": r["custom_id"], "sent_at": now()}
        for attempt in range(4):
            try:
                resp = s.post(url, json=r["params"], timeout=600)
                rec["status"] = resp.status_code
                try:
                    rec["response"] = resp.json()
                except ValueError:
                    rec["response_text"] = resp.text[:2000]
                if resp.status_code in (429, 500, 502, 503, 504):
                    time.sleep(20 * (attempt + 1))
                    continue
                break
            except requests.RequestException as ex:
                rec["status"] = f"error:{type(ex).__name__}"
                time.sleep(20 * (attempt + 1))
        with lock, out.open("a") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        return rec["status"]

    with ThreadPoolExecutor(int(arg("--workers", "8"))) as ex:
        for i, st in enumerate(ex.map(one, todo), 1):
            if i % 50 == 0 or st != 200:
                print(f"{i}/{len(todo)} status {st}", flush=True)
    print("finished", flush=True)


def batches(d):
    return [(t, json.loads((d / f"batch-{t}.json").read_text())["batch_id"])
            for t in ("main", "retry") if (d / f"batch-{t}.json").exists()]


def status():
    import anthropic
    client = anthropic.Anthropic()
    for tag, bid in batches(rundir()):
        b = client.messages.batches.retrieve(bid)
        print(tag, bid, b.processing_status, b.request_counts)


def collect():
    import anthropic
    d, client = rundir(), anthropic.Anthropic()
    for tag, bid in batches(d):
        out = d / f"results-{tag}.jsonl"
        if out.exists():
            continue
        if client.messages.batches.retrieve(bid).processing_status != "ended":
            print(tag, "not ended yet")
            continue
        with out.open("w") as f:
            for r in client.messages.batches.results(bid):
                f.write(r.to_json(indent=None) + "\n")
        print("saved", out.name)


def check(raw, paper_ids, validator):
    """Return (rows, error) for one raw batch result."""
    if "result" in raw:  # Anthropic batch result
        res = raw["result"]
        if res["type"] != "succeeded":
            return None, f"result {res['type']}"
        msg = res["message"]
        if msg.get("stop_reason") != "end_turn":
            return None, f"stop_reason {msg.get('stop_reason')}"
        text = "".join(b.get("text", "") for b in msg["content"] if b["type"] == "text").strip()
    else:  # OpenAI-compatible chat completion
        if raw.get("status") != 200:
            return None, f"HTTP {raw.get('status')}"
        ch = raw["response"]["choices"][0]
        if ch.get("finish_reason") != "stop":
            return None, f"finish_reason {ch.get('finish_reason')}"
        text = (ch["message"].get("content") or "").strip()
    if text.startswith("```"):
        text = text.strip("`").split("\n", 1)[1] if "\n" in text else text
    try:
        rows = json.loads(text)
    except json.JSONDecodeError as e:
        return None, f"invalid JSON: {e.msg}"
    errs = sorted(validator.iter_errors(rows), key=str)
    if errs:
        return None, f"schema: {errs[0].message[:200]}"
    returned = [r["paper_id"] for r in rows]
    if returned != paper_ids:
        rows, repairs, err = repair_ids(rows, paper_ids)
        if err:
            return None, err
        return rows, None
    return rows, None


def _within_two(a, b):
    """True if a and b differ by at most two single-character edits. Lengths within 2 is a cheap gate."""
    if a == b:
        return True
    if abs(len(a) - len(b)) > 2:
        return False
    # Levenshtein, capped at 3: these are short IDs and the cap keeps it linear enough.
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
        if min(prev) > 2:
            return False
    return prev[-1] <= 2


def repair_ids(rows, paper_ids):
    """Accept a returned ID that is not in the request when it is within two characters of exactly one
    requested ID that has no row yet (coordinator, 2026-11-26). 20 papers share a request here, so an ID carries
    real information and cannot simply be overwritten from the custom_id: it has to be matched.

    Returns (rows, repairs, error). Rows come back in the order of paper_ids. Anything ambiguous, missing
    or extra is still an error: a repair must be unique to be safe.
    """
    want = list(paper_ids)
    by_id, extra, repairs = {}, [], []
    for r in rows:
        if r["paper_id"] in want and r["paper_id"] not in by_id:
            by_id[r["paper_id"]] = r
        else:
            extra.append(r)
    for r in extra:
        bad = r["paper_id"]
        cands = [w for w in want if w not in by_id and _within_two(str(bad), str(w))]
        if len(cands) != 1:
            return None, [], (f"paper_id {bad!r} matches {len(cands)} unresolved requested IDs "
                              f"(needs exactly 1)")
        r = dict(r, paper_id=cands[0], _id_repaired=bad)
        by_id[cands[0]] = r
        repairs.append((bad, cands[0]))
    missing = [w for w in want if w not in by_id]
    if missing:
        return None, [], f"{len(missing)} requested paper_ids have no row (e.g. {missing[0]})"
    if repairs:
        print(f"    repaired {len(repairs)} paper_id(s): "
              + ", ".join(f"{b!r}->{g!r}" for b, g in repairs[:4])
              + (" ..." if len(repairs) > 4 else ""), flush=True)
    return [by_id[w] for w in want], repairs, None


def validate():
    import jsonschema
    d = rundir()
    validator = jsonschema.Draft202012Validator(json.loads(SCHEMA.read_text()))
    cfg = json.loads((d / "config.json").read_text())
    ids = {r["custom_id"]: r["paper_ids"] for r in requests_for(d)}
    if (d / "retry_requests.jsonl").exists():
        ids.update({r["custom_id"]: r["paper_ids"] for r in requests_for(d, True)})
    got, failures = {}, {}
    for tag in ("main", "retry"):
        path = d / f"results-{tag}.jsonl"
        if not path.exists():
            continue
        for line in path.read_text().splitlines():
            raw = json.loads(line)
            cid = raw["custom_id"]
            base = cid.split("-r")[0]
            rows, err = check(raw, ids[cid], validator)
            if rows is not None:
                got[base] = (cid, rows, None)
                failures.pop(base, None)
            elif base not in got:
                failures[base] = {"custom_id": cid, "error": err}
    missing = [c for c in ids if "-r" not in c and c not in got and c not in failures]
    for c in missing:
        failures[c] = {"custom_id": c, "error": "no result"}
    with (d / "parsed.jsonl").open("w") as f:
        for base, (cid, rows, usage) in sorted(got.items()):
            for r in rows:
                f.write(json.dumps({**r, "custom_id": cid, "model": cfg["model"], "prompt": cfg["prompt"]}) + "\n")
    (d / "failures.json").write_text(json.dumps(failures, indent=1))
    n = cfg["requests"]
    rate = len(failures) / n
    print(f"{len(got)} of {n} requests valid; {len(failures)} failed ({rate:.1%})")
    if rate > 0.02 and (d / "results-retry.jsonl").exists():
        sys.exit("more than 2% of requests failed after the retry: stop and ask a person (Section 7)")


def retry():
    d = rundir()
    fails = json.loads((d / "failures.json").read_text())
    if (d / "retry_requests.jsonl").exists():
        sys.exit("a retry batch already exists: each request is retried once only")
    reqs = {r["custom_id"]: r for r in requests_for(d)}
    with (d / "retry_requests.jsonl").open("w") as f:
        for base in sorted(fails):
            r = dict(reqs[base], custom_id=base + "-r1")
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(len(fails), "requests in the retry batch")


if __name__ == "__main__":
    cmds = {"prepare": prepare, "submit": submit, "run": run, "status": status, "collect": collect,
            "validate": validate, "retry": retry}
    if len(sys.argv) < 2 or sys.argv[1] not in cmds:
        sys.exit(__doc__)
    cmds[sys.argv[1]]()
