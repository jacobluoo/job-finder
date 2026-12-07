"""Find jobs in the Job Finder DB and update their tracking status.

Usage (run from anywhere with the project's Python):
  python tracker.py find "Mechanical Engineering Co-Op"        # title/company substring
  python tracker.py find --id 4468899707                        # id substring (e.g. LinkedIn job id)
  python tracker.py mark <job_id> applied --via "LinkedIn Easy Apply" --url https://... --note "..."
  python tracker.py mark <job_id> hidden --note "Skipped: full-time grad role"
  python tracker.py today                                       # jobs whose status changed today
  python tracker.py new [--days 3]                              # status 'new' jobs posted in the last N days

Writes directly to data/jobs.db through db.set_status, so it works whether or not
the Flask site is running and appends to the job's status timeline like the site does.
"""
import argparse
import sqlite3
import sys
from datetime import date, timedelta
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[4]  # .claude/skills/apply-to-jobs/scripts -> project root
sys.path.insert(0, str(PROJECT))

import config  # noqa: E402
import db  # noqa: E402


def _rows(sql, args=()):
    db.init_db(config.DB_PATH)  # fresh install: create tables so queries don't fail
    con = sqlite3.connect(config.DB_PATH)
    con.row_factory = sqlite3.Row
    try:
        return [dict(r) for r in con.execute(sql, args)]
    finally:
        con.close()


def cmd_find(a):
    if a.id:
        rows = _rows("SELECT id,title,company,status,url FROM jobs WHERE id LIKE ?", (f"%{a.id}%",))
    else:
        q = f"%{a.text}%"
        rows = _rows(
            "SELECT id,title,company,status,url FROM jobs WHERE title LIKE ? OR company LIKE ? "
            "ORDER BY date_posted DESC LIMIT 30", (q, q))
    for r in rows:
        print(f"{r['id']}\t{r['status']}\t{r['company']}\t{r['title']}\t{r['url']}")
    if not rows:
        print("no match")


def cmd_mark(a):
    if a.status not in db.STATUSES:
        sys.exit(f"status must be one of {db.STATUSES}")
    if not db.get_job(config.DB_PATH, a.job_id):
        sys.exit(f"no job with id {a.job_id!r} (use `find` first)")
    db.set_status(config.DB_PATH, a.job_id, a.status, note=a.note or "",
                  applied_via=a.via or "", application_url=a.url or "")
    print(f"{a.job_id} -> {a.status}")


def cmd_today(a):
    day = a.date or date.today().isoformat()
    rows = _rows("SELECT id,title,company,status,applied_via FROM jobs WHERE updated_at >= ? "
                 "ORDER BY status, company", (day,))
    for r in rows:
        print(f"{r['status']}\t{r['company']}\t{r['title']}\t{r['applied_via'] or ''}\t{r['id']}")


def cmd_new(a):
    since = (date.today() - timedelta(days=a.days)).isoformat()
    rows = _rows("SELECT id,title,company,location,date_posted,url FROM jobs WHERE status='new' "
                 "AND date_posted >= ? ORDER BY date_posted DESC, company", (since,))
    for i, r in enumerate(rows, 1):
        print(f"{i}	{r['date_posted'][:10]}	{r['company']}	{r['title']}	{r['location']}	{r['url']}	{r['id']}")
    if not rows:
        print("no new jobs")


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("find")
    f.add_argument("text", nargs="?", default="")
    f.add_argument("--id")
    f.set_defaults(fn=cmd_find)
    m = sub.add_parser("mark")
    m.add_argument("job_id")
    m.add_argument("status")
    m.add_argument("--via")
    m.add_argument("--url")
    m.add_argument("--note")
    m.set_defaults(fn=cmd_mark)
    t = sub.add_parser("today")
    t.add_argument("--date")
    t.set_defaults(fn=cmd_today)
    n = sub.add_parser("new")
    n.add_argument("--days", type=int, default=3)
    n.set_defaults(fn=cmd_new)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
