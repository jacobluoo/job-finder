# Starter kit: applying with Claude Code

The Job Finder site works on its own. This folder adds two optional [Claude Code](https://claude.com/claude-code) skills that turn the job list into submitted applications:

- **apply-to-jobs**: works through the new jobs (from the digest email or the local tracker), opens each posting in Chrome via [Claude in Chrome](https://claude.com/chrome), fills the application from your saved answers, asks you only for logins/CAPTCHAs and new questions (batched), marks each job applied on the site, and writes a daily log.
- **tailor-resume**: for each job, picks the best of your resume variants or builds a tailored one-page resume from your full experience list, and shows it to you for approval before anything is submitted.

Your personal files (answers, resumes, logs) stay on your machine: they're all gitignored.

## Requirements
- The Job Finder itself set up (see the main README).
- Claude Code, and the Claude in Chrome extension for applying.
- Optional: a Gmail connector in Claude, if you want it to read the digest email (otherwise it uses the local tracker).
- For tailor-resume: `pip install python-docx pypdf`, plus **Microsoft Word on Windows** for PDF export.

## Setup
1. From the project root:
   ```bash
   python starter/setup_claude.py
   ```
   It copies the skills into `.claude/skills/` and creates `application_answers.md` and the `resumes/` folders. It never overwrites files you already have.
2. Fill in every `<fill in>` in `application_answers.md` (personal details, availability, wage, EEO answers). Claude never guesses identity questions.
3. Put your resume as a Word file in `resumes/base/` (e.g. `Your Name - Resume.docx`), and your transcript PDF in `resumes/transcript/` if you have one.
4. Put your master experience doc (every job, project and skill you have) in `resumes/base/` as `Master_Experience.docx`, `.md` or `.txt`. Then open Claude Code in the project and say **"set up my resumes"**. If you don't have a master doc it will write one with you; then it will calibrate `resumes/base/layout.json` to your resume's formatting, and build 3–5 resume variants for you to approve.
5. Then each day: **"apply to today's jobs"**.

## What goes where
```
.claude/skills/apply-to-jobs/   SKILL.md, references/portals.md (portal tricks), scripts/tracker.py
.claude/skills/tailor-resume/   SKILL.md, scripts/build_resume.py, variants.py, word_export.ps1
application_answers.md          your answers; Claude adds new ones as they come up
application_logs/               one log per application day + saved job descriptions
resumes/base/                   your resume .docx (formatting template), layout.json, Master_Experience.md
resumes/variants/               <id>.json + built PDFs, one per kind of role (example.json shows the format)
resumes/tailored/               one folder per job-specific resume
resumes/transcript/             your transcript PDF
```

## Tips
- The skills learn: new answers go into `application_answers.md`, and new portal tricks go into `references/portals.md`. Let them.
- Edit the skills' wording to fit you (e.g. which jobs to skip), they're plain Markdown.
- `python .claude/skills/apply-to-jobs/scripts/tracker.py new` lists the jobs still marked new; `today` lists what changed today.
