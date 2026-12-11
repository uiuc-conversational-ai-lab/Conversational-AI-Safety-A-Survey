"""Record what produced a result: versions, prompt hashes, table digests, run configs.

A number in results_coding.md is only reproducible if you can tell which prompt, which
model and which tables produced it. The scripts already save a config.json per run;
this collects that, the prompt hashes and the shape of every committed table into one
JSON file, so a result can be tied to a state of the repository.

    python -m repro provenance                 print it
    python -m repro provenance --out FILE      write it
"""
import datetime
import hashlib
import json
import platform
import subprocess
import sys

from repro import pipeline, scope
from repro import DB, PROMPTS, ROOT, RUNS, SCHEMAS, rel


def _git(*args):
    try:
        r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, timeout=15)
        return r.stdout.strip() if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def _sha256(path, limit=None):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
            if limit and f.tell() > limit:
                break
    return h.hexdigest()


def environment():
    return {
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "git_commit": _git("rev-parse", "HEAD"),
        "git_branch": _git("rev-parse", "--abbrev-ref", "HEAD"),
        "git_dirty": bool(_git("status", "--porcelain")),
        "packages": _packages(),
    }


def _packages():
    out = {}
    for name in ("pandas", "pyarrow", "numpy", "matplotlib", "scipy",
                 "requests", "bs4", "jsonschema"):
        try:
            mod = __import__(name)
            out[name] = getattr(mod, "__version__", "unknown")
        except ImportError:
            out[name] = None
    return out


def prompts():
    """sha256 of every frozen prompt and schema, as the file stands.

    Note this is not always the hash a run recorded. coding.py hashes the whole prompt
    file, so code_ml_v2.txt matches its runs (4c2bb4a4...); adjudicate.py hashes the
    system body it built before wrapping it in SYSTEM/USER, so adjudicate_ml_v1.txt
    reads 7ebeeaa2... here against b56f937c... in its run configs. Both are correct and
    the file is unchanged - do not read the difference as a changed prompt.
    """
    out = {}
    for d in (PROMPTS, SCHEMAS):
        for p in sorted(d.glob("*")):
            if p.is_file():
                out[rel(p)] = _sha256(p)
    return out


def tables():
    """Shape and digest of every committed table, so a result can name its inputs."""
    import pandas as pd
    out = {}
    for p in sorted(DB.glob("*.parquet")):
        try:
            df = pd.read_parquet(p)
            out[rel(p)] = {"rows": int(len(df)), "columns": int(df.shape[1]),
                           "sha256": _sha256(p)}
        except Exception as e:                                       # noqa: BLE001
            out[rel(p)] = {"error": f"{type(e).__name__}: {e}"}
    return out


def runs():
    """The model, prompt and prompt hash of every run, from its own config.json."""
    out = {}
    for d in sorted(RUNS.iterdir()):
        cfg = d / "config.json"
        if not cfg.is_dir() and cfg.exists():
            try:
                j = json.loads(cfg.read_text())
            except json.JSONDecodeError as e:
                out[d.name] = {"error": str(e)}
                continue
            out[d.name] = {k: j.get(k) for k in
                           ("set", "pass", "model", "effort", "prompt", "prompt_sha256",
                            "backend", "schema", "rescreen_of", "prepared_at")
                           if j.get(k) is not None}
    return out


def collect():
    sc = scope.load()
    return {
        "study": "Conversational AI safety at ML conferences and journals, 2020-2026",
        "repro_version": __import__("repro").__version__,
        "environment": environment(),
        "scope": {
            "years": [sc.first_year, sc.last_year],
            "partial_years": list(sc.partial_years),
            "freeze_date": sc.freeze_date or None,
            "keywords": sc.keywords,
            "venues": {v.name: {"family": v.family, "source": v.source,
                                "years": list(v.years)} for v in sc.venues},
            "runs_per_table": {f: {k: list(v) for k, v in stages.items()}
                               for f, stages in sc.runs.items()},
        },
        "pipeline": {"steps": len(pipeline.STEPS),
                     "llm_steps": [s.id for s in pipeline.STEPS if s.kind == "llm"]},
        "prompts": prompts(),
        "tables": tables(),
        "runs": runs(),
    }
