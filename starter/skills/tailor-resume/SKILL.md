---
name: tailor-resume
description: Pick or build the right resume for one of the user's job applications. Reads the posting's description, checks whether one of their existing resume variants already fits, and only if it's worth it builds a tailored one-page resume from their Master Experience list, then shows it to them for approval before anything is submitted. Use whenever a job is about to be applied to (apply-to-jobs calls this during triage), or when the user says "tailor my resume for X", "which resume for this job", "make a resume for this posting", "add a resume variant", "set up my resumes", or asks about their resume variants.
---

# Tailor resume

This skill decides which resume goes with which application. **Nothing is submitted with a resume the user hasn't approved.**

## Files (all under `resumes/`, gitignored, never commit them)
- `resumes/base/<Name> - Resume.docx`: the user's real resume and the **formatting template**. Its header and EDUCATION block are copied unchanged into every built resume. (The builder takes the first `.docx` in `resumes/base/` whose name contains "Resume", or the `"base"` file named in `layout.json`.)
- `resumes/base/layout.json`: which paragraphs of the base resume to copy formatting from (see **First-time setup**).
- `resumes/base/Master_Experience.docx`, `.md` or `.txt`: **the only source of content.** Every job, project, bullet and skill the user has, including ones that don't fit on one page. Every bullet you use must come from here or from the base resume.
- `resumes/variants/<id>.json` + `resumes/variants/<id>/<Name> - Resume (<Label>).pdf`: the standing variants, one per kind of role. See `resumes/variants/example.json` for the format; entries may carry an optional `"subheader"` line under the organization name.
- `resumes/tailored/<YYYY-MM-DD>-<company>-<short-title>/`: one folder per tailored resume, holding `job.txt` (description), `spec.json` and the built `.docx`/`.pdf`.
- `resumes/transcript/`: the user's transcript PDF. When present, every build also writes `… and Transcript.pdf`.
- Scripts in `.claude/skills/tailor-resume/scripts/`:
  - `variants.py list | rank "<title>" [job.txt] | tailored`
  - `build_resume.py <spec.json> <out_dir> --name "<file name>"` builds the .docx, exports the PDF through Word, and prints `PAGES=`, any `WRAP(...)` lines and `FILL=`. It exits 1 if the result isn't one page.
  - `build_resume.py --dump` prints the base resume's paragraphs with their indices.
  - Needs `pip install python-docx pypdf` and **Microsoft Word on Windows** (PDF export uses Word via PowerShell). Without Word, the .docx still builds; export the PDF by hand.

Read the Master Experience list once per session (`.md`: just read it; `.docx`:
`python -c "import docx,sys;[print(p.text) for p in docx.Document(sys.argv[1]).paragraphs if p.text.strip()]" "resumes/base/Master_Experience.docx"`).

## First-time setup (do this with the user if `resumes/variants/` has no variants yet)
1. Their resume `.docx` goes in `resumes/base/` and their master experience doc in `resumes/base/Master_Experience.<ext>` (the README's setup does this). If they don't have a master doc, write `resumes/base/Master_Experience.md` with them from their resume, LinkedIn or old resumes: one heading per job/project with every bullet they can stand behind. Ask them to confirm numbers and tools; mark anything unconfirmed with `[brackets]`. For a `.txt` master doc, just read it.
2. Run `build_resume.py --dump` and write `resumes/base/layout.json` with the indices of: the first section heading after EDUCATION (`heading`), the one or two blank paragraphs after a heading (`heading_gap1`, `heading_gap2`; reuse the same index if there's only one), an organization line (`entry`), a role/dates line (`role`), a bullet with a bold lead-in (`bullet`), a blank line between entries (`spacer`), a skills line (`skill`) and the blank line before a heading (`section_gap`). The builder keeps everything before `heading` unchanged.
3. Agree on 3–5 variants with the user based on the roles they're applying to (e.g. Mechanical design, Manufacturing, Electrical/Embedded, Automation/Test). For each, write `resumes/variants/<id>.json` from `example.json` (`id`, `name`, `label`, `use_for`, `title_keywords`, `emphasis`, `sections`) and build it into `resumes/variants/<id>/` with `--name "<Name> - Resume (<Label>)"`. Fix `WRAP`/`FILL` until each builds clean, show them all, and get an ok.
4. Record the content rules the user agrees to (below) and any data issues in the **Known data issues** section of this file.

## Content rules
**May:** choose and reorder bullets from the master list or base resume; choose which projects and activities appear; reorder and regroup skills lines (only skills already listed in either file); swap a word for the posting's term when the bullet already says that thing (e.g. "fabricated" ↔ "built", "BOM" ↔ "bill of materials").
**Never:** invent numbers, tools, results or experience; change dates, job titles, the header, or anything in EDUCATION; use a bullet that still has `[brackets]`; use a bullet the master list marks as unconfirmed unless the user has confirmed it.
**Always:** one page, the base resume's formatting (the builder does this), every bullet on one line (fix any `WRAP` by choosing a shorter master-list wording, not by cutting facts), and `FILL` near the bottom margin the builder reports (top up from the master list if it's short).

## Known data issues
(Record conflicts between the master list and the base resume here once the user settles them, with the date, so they aren't "fixed" silently later.)

## Workflow for one job
1. **Get the description.** apply-to-jobs saves it to `application_logs/descriptions/<tracker id with : replaced by _>.txt`. If you're called on your own, get the posting text (`get_page_text`) and save it there. Without a description, fall back to the title and say so.
2. **Shortlist.** Run `variants.py rank "<title>" <desc.txt>`, then read the description yourself. List the posting's 5–8 real requirements (duties and must-have skills, not boilerplate).
3. **Check the best variant against them.** For each requirement, note whether that variant shows it, and whether the master list has a bullet or skill that shows it better and isn't on the variant.
4. **Decide.** Is a new resume worth making?
   - **Use the variant as-is** when it covers the requirements, or the only possible gains are 1–2 bullet swaps or a skills reorder. That's most jobs. Don't make near-duplicates.
   - **Reuse a tailored resume** (`variants.py tailored`) if one was approved for the same company and a very similar role.
   - **Tailor** when the posting asks for something specific that the master list can show but the variant doesn't, when a different project is clearly more relevant, or when the role sits between two variants.
5. **If tailoring:** copy the closest variant's JSON to `resumes/tailored/<folder>/spec.json`. Add `"based_on": "<variant id>"`, `"job": "<title> @ <company> (<tracker id>)"`, `"approved": false` and `"changes": [ ...one line per change... ]`. Edit the sections, build with `--name "<Name> - Resume"`, and fix any `WRAP` or `FILL` problems until it builds clean.
6. **Show the user before anything is submitted.** Open the PDF for them (`Start-Process "<pdf>"`) and post a short summary:
   ```
   #7 Manufacturing Engineering Co-op @ <Company> → TAILORED from manufacturing
   Covers: DFM ✓ · fabrication ✓ · BOM ✓ · lean ✗ (nothing in master list)
   Changes: + welding study (moved to top) · − microcontroller study · skills: "Manufacturing & Quality" first
   PDF: <full path>
   ```
   For a variant used as-is, one line is enough: `#3 … → Manufacturing (as-is): covers DFM, process improvement, safety`. Batch every job in the session into **one** message and wait for "ok", or for edits (apply them, rebuild, show again).
7. **After approval:** set `"approved": true` in the tailored spec and note the resume used in the tracker note (`resume: <file name>`). Use `… and Transcript.pdf` when the posting asks for a transcript; if there's no transcript PDF yet, tell the user.

## Growing the variant set
When 3 or more approved tailored resumes share a theme that no variant covers, suggest promoting one to a variant. On a yes, save it as `resumes/variants/<id>.json` with `id`, `name`, `label`, `use_for`, `title_keywords`, `emphasis`, `created` and `source`, then build it into `resumes/variants/<id>/`. To retire or merge variants, ask the user first.

When the user updates the master list or the base resume, rebuild all variants (loop over `resumes/variants/*.json`) and show them any that changed.
