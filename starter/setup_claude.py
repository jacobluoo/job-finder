"""Copy the starter Claude Code skills and templates into place. Never overwrites existing files.

    python starter/setup_claude.py

Creates (only where missing):
  .claude/skills/apply-to-jobs/       apply to jobs via Claude in Chrome
  .claude/skills/tailor-resume/       pick/build a resume per job
  application_answers.md              your standard answers (fill in the <fill in> lines)
  application_logs/descriptions/
  resumes/base/ variants/ tailored/ transcript/  (+ variants/example.json)
All of these are gitignored, so your personal details never get committed.
"""
import shutil
from pathlib import Path

STARTER = Path(__file__).resolve().parent
ROOT = STARTER.parent


def copy_tree(src: Path, dst: Path):
    for f in src.rglob("*"):
        if f.is_dir() or "__pycache__" in f.parts:
            continue
        out = dst / f.relative_to(src)
        if out.exists():
            print(f"  keep    {out.relative_to(ROOT)} (already exists)")
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, out)
        print(f"  created {out.relative_to(ROOT)}")


def main():
    copy_tree(STARTER / "skills", ROOT / ".claude" / "skills")
    copy_tree(STARTER / "resumes", ROOT / "resumes")
    answers = ROOT / "application_answers.md"
    if answers.exists():
        print("  keep    application_answers.md (already exists)")
    else:
        shutil.copy2(STARTER / "application_answers.md", answers)
        print("  created application_answers.md")
    for d in ("resumes/base", "resumes/tailored", "resumes/transcript", "application_logs/descriptions"):
        (ROOT / d).mkdir(parents=True, exist_ok=True)
    print("\nNext: fill in application_answers.md, put your resume .docx in resumes/base/,"
          "\nthen open Claude Code here and say \"set up my resumes\" (see starter/README.md).")


if __name__ == "__main__":
    main()
