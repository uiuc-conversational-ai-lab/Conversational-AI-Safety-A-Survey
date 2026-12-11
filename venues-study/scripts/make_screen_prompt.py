"""Write prompts/screen_ml_v1.txt from INSTRUCTIONS_ML.md: the Prompt 2 template of Section 7, with the
<paste rules R1-R32 ...> line replaced by the rule table of Section 4, one line per rule ("ID | case | decision").
Rule text is copied word for word; only markdown markup is removed (** bold, the \\[ML\\] change markers).
The file is versioned: if it already exists with different content, this script refuses to overwrite it.

Variant v1b (screen_ml_v1b.txt) = v1 plus one output instruction (ID_LINE) after the output-format line, nothing else
changed. Made for re-sending the requests whose paper_ids came back altered under v1 (decisions.md, 2026-11-25).

Usage: python scripts/make_screen_prompt.py [v1|v1b]
"""
import re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
ID_LINE = ("Copy every paper_id exactly as given, character by character: do not shorten, correct or reformat it. "
           "Return exactly one object for every input paper and no other objects.")


def clean(s):
    s = s.replace("**", "").replace("\\[ML\\]", "")
    return re.sub(r"\s+", " ", s).strip()


def main():
    doc = (ROOT / "INSTRUCTIONS_ML.md").read_text()
    sec4 = doc.split("### Decision rules for borderline cases")[1].split("## 5.")[0]
    rules = []
    for line in sec4.splitlines():
        cells = [c for c in line.strip().strip("|").split("|")]
        if len(cells) == 3 and re.match(r"\s*\**R\d+b?\**\s*$", cells[0]):
            rules.append(" | ".join(clean(c) for c in cells))
    assert len(rules) == 34, len(rules)  # R1-R32 plus R5b and R8b
    tmpl = doc.split("### Prompt 2: screening (`screen_ml_v1.txt`)")[1].split("```")[1].strip("\n")
    marker = "<paste rules R1-R32 from Section 4, one line each: ID, case, decision>"
    assert marker in tmpl
    text = tmpl.replace(marker, "\n".join(rules)) + "\n"
    version = sys.argv[1] if len(sys.argv) > 1 else "v1"
    if version == "v1b":
        fmt = '"confidence": "high|medium|low"}\n'
        assert text.count(fmt) == 1
        text = text.replace(fmt, fmt + ID_LINE + "\n")
    elif version != "v1":
        sys.exit("version: v1 or v1b")
    OUT = ROOT / f"prompts/screen_ml_{version}.txt"
    if OUT.exists() and OUT.read_text() != text:
        sys.exit(f"{OUT} exists with different content: make a new version instead of overwriting")
    OUT.write_text(text)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(rules)} rules")


if __name__ == "__main__":
    main()
