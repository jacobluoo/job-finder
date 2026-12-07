---
name: apply-to-jobs
description: Apply to co-op/internship jobs found by this Job Finder project using Claude in Chrome. It works through the list of new jobs (the daily digest email or the local tracker), fills each application from the user's saved answers, pings them only for logins and new questions, updates the local tracker, and writes a daily log. Use this whenever the user says things like "apply to today's jobs", "apply to the rest of the list", "next job", "apply to the first job in the email", "do the <company> ones", or asks to continue or summarize a job-application session, even if they don't say "skill" or name the digest.
---

# Apply to jobs from the Job Finder list

The Job Finder pipeline in this repo collects new co-op/intern listings every day. This skill turns that list into submitted applications with as little of the user's time as possible. Their time is the scarce resource: batch questions, never ask the same thing twice, and keep moving.

## Files you rely on (all in the project root, gitignored)
- `application_answers.md`: **the user's standard answers**, personal details, resume paths and preferences (availability, wage, signature, which jobs to skip). Read it at the start, every time. When they answer a new question, add it there right away, worded generally enough to match the same question on other portals. If it still has `<fill in>` placeholders, ask for those once, up front, and save the answers.
- `application_logs/YYYY-MM-DD.md`: the daily log (template below).
- `.claude/skills/apply-to-jobs/references/portals.md`: per-portal quirks (SuccessFactors, Workday, LinkedIn Easy Apply, Ashby, Eightfold…). **Read the relevant section before filling a portal you haven't touched this session.** When you learn a new trick on a portal, add it there.
- `.claude/skills/apply-to-jobs/scripts/tracker.py`: list new jobs, find job IDs, update the tracker (writes to `data/jobs.db`, same as the website).
- `application_logs/descriptions/<tracker id, ':' → '_'>.txt`: the saved posting description for each job (written in triage, used by tailor-resume).
- `resumes/` and the **tailor-resume** skill (`.claude/skills/tailor-resume/SKILL.md`): which resume goes with each job. **Read that skill at the start of every session.**

## Hard limits (explain them once, then just work around them)
- **No passwords, no CAPTCHAs, no account creation.** When a portal needs a login or CAPTCHA, leave the tab open in the Claude tab group, keep working on other jobs, and include it in a single batched ping. Guest-apply flows (some Workday tenants, Ashby, SmartRecruiters) don't need any of this, so try them.
- **Don't delete or replace documents on a portal profile without asking.** If the user OKs a resume swap, make sure a local copy of the old file exists first.
- **Don't edit applications that are already submitted.** Only move forward.
- **Never submit with a resume the user hasn't approved for that job** (see step 2b). An approval covers only the jobs it lists.
- Pronouns, gender, ethnicity, disability and similar identity details come from the answers file only. Never infer them; if one is missing, ask.

## Workflow

### 1. Get the list
- **If a Gmail connector is available and the digest email is set up:** search for today's digest, `subject:"Job Digest" after:YYYY/MM/DD before:YYYY/MM/DD+1`, then read the thread as plain text. The body lists `Title @ Company — URL` in order; number them 1..N in that order, since the user will refer to jobs by number.
- **Otherwise:** `python .claude/skills/apply-to-jobs/scripts/tracker.py new --days 3` lists jobs still marked `new`, numbered, newest first.

Use `tracker.py find --id <posting id>` to map each one to its tracker ID and to spot jobs already `applied` or `hidden`.

### 2. Triage before applying
Open each posting (LinkedIn page text via `get_page_text` / JS on `main`) and check it against `application_answers.md`. Flag, don't silently skip:
- **Start date / term:** compare with the availability in the answers file. Ask once per session about borderline terms.
- **Roles the answers file says to skip** (e.g. full-time / graduate-only).
- **Eligibility mismatches** (year of study, program, citizenship, "must live within 50 miles"): mention them in one line.
- **Duplicates:** the same company and title from Indeed and LinkedIn, or several LinkedIn IDs. Check req/reference numbers; only distinct reqs count. Mark duplicates the same way in the tracker.

### 2a. Save each description
For every job that survives triage, save the posting's description text (duties, requirements, qualifications; drop nav, cookie and "similar jobs" text) to `application_logs/descriptions/<tracker id with ':' replaced by '_'>.txt`. Put the title, company and URL on the first line. Do this while the page is open for triage. If the full description is behind a login or apply wall, save what's visible and note "partial".

### 2b. Pick resumes, then get one approval
Follow the **tailor-resume** skill for each job: use an existing variant, reuse a tailored resume, or build a new one. Then send the user **one** message covering the whole list, in that skill's format. You can add this to the login/question ping from step 3 so they're only pinged once. **Don't submit any application until they approve its resume.** You can still open portals and fill fields while you wait; just upload the resume and submit after they say ok.

### 3. Apply: easiest portals first, sign-ins batched
Order: portals where they're already signed in (or guest apply) → LinkedIn Easy Apply → everything needing a new login. For the login ones, open the apply page so the tab is ready, then send **one** ping listing every tab that needs them, plus any new questions and judgement calls (as a table: tab | job | what's needed). When they say "done", work through those tabs.

For each application:
1. Use the resume **approved for this job in step 2b** (its `… and Transcript.pdf` version when the posting asks for a transcript). Upload or swap it **before** filling fields: some portals reload and wipe answers when documents change.
2. Fill from the answers file (wage, availability date, signature, email, phone, address all live there).
3. **Check before submitting:** read the field values back with JS (sanitize the output, see portals.md) or a zoomed screenshot. Parsers and dropdowns often put in wrong values (ALL-CAPS names, wrong country, project text in job descriptions).
4. Submit, then confirm success from the page title or banner. If it says "already applied", record that and move on.
5. Update the tracker right away:
   `python .claude/skills/apply-to-jobs/scripts/tracker.py mark <id> applied --via "<portal>" --url "<posting>" --note "<req #, resume: <file name or tailored folder>, anything odd>"`
   Skipped jobs → `hidden` with a reason in `--note`.
6. Give a one-line progress update ("✅ #10 (43963) submitted. Next #11…").

### 4. New questions
The first time a question appears, collect it. Fill everything else, then ask all new questions together, each phrased so a one-word answer works and with your suggested default where obvious. Save the answers to `application_answers.md` before continuing.

### 5. Daily log
**Create `application_logs/YYYY-MM-DD.md` as soon as triage is done, and update it after every submit or skip.** Sessions often end early (context runs out, the user stops), so don't leave it for the end. At the start of a session, check for logs missing on days the tracker shows activity, and backfill them. When the list is done (or the user says stop), close the tabs you opened and finalize the log:

```markdown
# Application log: YYYY-MM-DD
Source: <digest subject or "tracker new list">. Done via Claude in Chrome; answers from application_answers.md.

## Summary
- Applied: N · Already applied: N · Skipped: N · Waiting on user: N

## Applied
| # | Job (req) | Company | Location | Portal | Resume | Notes |

## Already applied (before today)
## Skipped
| # | Job | Company | Reason |

## Changes to portal profiles
(resume swaps, profiles created, anything deleted)

## Open items
(unanswered questions, data mismatches to fix)
```
`tracker.py today` lists every job whose status changed today. Make sure `application_logs/` and `application_answers.md` stay in `.gitignore`.

## Browser habits that matter
- Start with `tabs_context_mcp`; work in the Claude tab group, never in the user's own tabs. Batch actions with `browser_batch`.
- Decline non-essential cookies. Leave "follow company" / "top choice" / marketing opt-ins unticked.
- If Chrome says "Permission denied … on this domain", ask the user to click the Claude toolbar icon on that tab and Allow it. Don't retry in a loop.
- If an action errors 2–3 times, stop and report rather than flailing.
