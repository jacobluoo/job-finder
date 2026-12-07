"""List resume variants and tailored resumes, and rank variants for a job.

    python variants.py list                      # every variant: id, label, use_for, PDF path
    python variants.py rank "<job title>" [desc.txt]   # variants ranked by keyword hits
    python variants.py tailored                  # tailored resumes made so far (folder, variant, job)

The ranking is only a starting point; read the description and decide (see SKILL.md).
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
VARIANTS = ROOT / "resumes" / "variants"
TAILORED = ROOT / "resumes" / "tailored"


def load():
    out = []
    for f in sorted(p for p in VARIANTS.glob("*.json") if p.name != "example.json"):
        v = json.loads(f.read_text(encoding="utf-8"))
        v["pdf"] = next((VARIANTS / v["id"]).glob("*.pdf"), None)
        out.append(v)
    return out


def hits(text, words):
    text = text.lower()
    return [w for w in words if re.search(rf"(?<![a-z0-9]){re.escape(w)}(?![a-z0-9])", text)]


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "list":
        for v in load():
            print(f"{v['id']}  [{v['label']}]\n  use for: {v['use_for']}\n  pdf: {v['pdf']}\n")
    elif cmd == "rank":
        title = sys.argv[2]
        desc = Path(sys.argv[3]).read_text(encoding="utf-8", errors="replace") if len(sys.argv) > 3 else ""
        rows = []
        for v in load():
            t, d = hits(title, v["title_keywords"]), hits(desc, v["title_keywords"])
            rows.append((3 * len(t) + len(d), v["id"], t, d))
        for score, vid, t, d in sorted(rows, reverse=True):
            print(f"{score:3d}  {vid:26s} title:{t} desc:{d}")
    elif cmd == "tailored":
        for d in sorted(TAILORED.iterdir()) if TAILORED.exists() else []:
            spec = d / "spec.json"
            if spec.exists():
                s = json.loads(spec.read_text(encoding="utf-8"))
                print(f"{d.name}  based_on={s.get('based_on')}  job={s.get('job')}  approved={s.get('approved')}")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
