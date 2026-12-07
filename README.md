# job-finder

A personal daily job digest pipeline. Pulls co-op/intern listings from job APIs, filters them by job title and location (Ontario), stores them in a local SQLite database, and shows them on a local website (Flask) where you track each job: viewed, applied (and where), interview, offer, rejected, ghosted. A daily email digest links back to the site. Runs on your own machine — nothing is deployed.

## How it works

1. Fetches listings from Adzuna (official API) and Indeed Canada + LinkedIn (via [JobSpy](https://github.com/speedyapply/JobSpy), no key needed) across ~32 hardware-focused search queries (mechanical, robotics, embedded, aerospace, manufacturing, etc.). Each source fails independently.
2. Keeps titles that are both student-level (intern, co-op, new grad…) and hardware/mechanical, in Ontario; drops senior/PhD and software/civil/business roles
3. Drops any listings already seen in previous runs (SQLite dedup) and saves the new ones
4. Emails a digest of the new ones (newest first) via Gmail SMTP; every link opens the local site

Only new listings trigger an email. A run is skipped if the last successful one was under 20 hours ago (`MIN_HOURS_BETWEEN_RUNS`), so it runs about once a day no matter how often it's triggered.

## Setup

Needs **Python 3.10–3.12** (the pinned `python-jobspy` doesn't install on 3.14). The website and pipeline work on any OS; the `scheduler/*.bat` helpers are Windows-only.

**1. Get the code and install dependencies**
```bash
git clone https://github.com/jacobluoo/job-finder.git
cd job-finder
pip install -r requirements.txt
```

**2. (Optional) Add keys** — copy `.env.example` to `.env` and fill in what you want:
- **Nothing at all:** still works — Indeed + LinkedIn are scraped and new jobs show up on the site; Adzuna and the email are skipped.
- **Adzuna** (`ADZUNA_APP_ID`, `ADZUNA_APP_KEY`): free keys from [developer.adzuna.com](https://developer.adzuna.com); adds a third source.
- **Email digest** (`GMAIL_ADDRESS`, `GMAIL_APP_PASSWORD`, optional `RECIPIENT_EMAIL`): `GMAIL_APP_PASSWORD` must be a [Gmail App Password](https://support.google.com/accounts/answer/185833) (16 chars), not your account password. The digest goes to `RECIPIENT_EMAIL`, or to `GMAIL_ADDRESS` if that's blank.

**3. Make it search for *your* jobs** — out of the box it looks for hardware/mechanical engineering co-ops and internships in Ontario (searches centred on Toronto). To change the field or region, edit `config.py` — see [Customizing searches](#customizing-searches).

**4. Start it** — `python app.py`, open http://localhost:5000, and click **Refresh now** for the first run (takes ~6 minutes).

**5. (Optional) Apply with Claude Code** — `starter/` has two Claude Code skills: one that applies to the new jobs for you in Chrome from your saved answers, and one that picks or tailors a resume for each job. Run `python starter/setup_claude.py` and follow [starter/README.md](starter/README.md).

## Running

**Website (the normal way):**
```bash
python app.py          # or scheduler\start_site.bat to run it in the background
```
Open http://localhost:5000. Tabs: **New**, **Viewed**, **Applied** (applied / interview / offer), **Closed** (rejected / ghosted / withdrawn), **Hidden**, **All**.
- Each page shows the jobs **posted on one day**, newest day first — use the date chips or **‹ Newer day / Older day ›** to move between days.
- **Search** (title, company, location) applies across all tabs; **Clear** — or emptying the box — brings back the full list.
- Clicking a job opens the posting and marks it **viewed**.
- Click a job's **status** to move it to the next one: new → viewed → applied → interview → offer → rejected (then back to new).
- A job's **Details** page shows its timeline and lets you set any status with a note, including ghosted / withdrawn, and where you applied (company site, LinkedIn, Indeed…).
- **Hide** removes jobs you don't want from the list.
- **Refresh now** runs the pipeline immediately and shows the log as it goes.

While running, the site checks hourly and runs the pipeline when the last run is over 20h old. To have it start when you log on, see `scheduler/SETUP.md`. The background site runs as `pythonw.exe` — end it in Task Manager to stop it. Links in the digest email open this site, so it needs to be running to use them.

**CLI (one-shot):**
```bash
python run.py          # skipped if the last run was < 20h ago
python run.py --force  # run anyway
```
Logs to `logs/run.log` and stdout. Exit 0 = success, exit 1 = error.

**Tests:**
```bash
python test_filters.py && python test_app.py
```

## Project structure

```
run.py                  # Pipeline entry point
config.py               # All constants, search queries, keywords and locations — edit this to change what gets searched
db.py                   # SQLite: jobs + status tracking, status timeline, run history
filters.py              # Job-title + location filtering
email_sender.py         # Builds and sends HTML digest via Gmail
app.py                  # Flask website: job list, tracking, refresh, hourly run check
templates/              # base.html, index.html (list), job.html (detail + timeline)
sources/
  adzuna.py             # Adzuna API source
  jobspy_source.py      # Indeed CA + LinkedIn via python-jobspy (pinned; scraper, not an official API)
  __init__.py           # BaseSource ABC
scheduler/
  start_site.bat        # Starts the website in the background (use at logon)
  run_daily.bat         # Runs the pipeline once (CLI fallback)
  SETUP.md              # Start-at-logon instructions
data/                   # SQLite DB lives here (gitignored)
.env.example            # Template for .env (all keys optional)
logs/                   # Log files (gitignored)
CLAUDE.md               # Notes for Claude Code sessions working on this repo
starter/                # Optional Claude Code skills (apply-to-jobs, tailor-resume) + answer/resume templates
```

## Adding a new job source

1. Create `sources/<name>.py` implementing `BaseSource` — `name` attribute + `fetch() -> list[dict]`
2. Use source-prefixed IDs: `f"{self.name}:{raw_id}"`
3. Register in `run.py` by adding to the `sources` list in `main()`

## Customizing searches

Edit `SEARCH_QUERIES` and the keyword lists (`STUDENT_KEYWORDS`, `CORE_KEYWORDS`, `DISCIPLINE_KEYWORDS`, `OFF_SCOPE_KEYWORDS`, `EXCLUDE_KEYWORDS`) in `config.py` — the comment above them explains how they combine. `LOCATION_KEYWORDS` sets which locations are kept (Ontario + remote by default); if you're elsewhere, change it and the `where` values in `SEARCH_QUERIES` together. `JOBSPY_SITES` controls which sites JobSpy scrapes (drop `"linkedin"` if it rate-limits you). No code changes needed elsewhere.
