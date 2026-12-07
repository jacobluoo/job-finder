# Portal notes

What each applicant-tracking system does and the tricks that worked. Read the section for the portal you land on. **Add to this file** whenever you learn something new about a portal (date it), so the next session doesn't relearn it.

## Contents
- SuccessFactors
- Workday
- LinkedIn Easy Apply
- Ashby
- Eightfold
- SmartRecruiters
- Dayforce / BambooHR / Oracle Cloud / PrevueAPS
- Taleo / UltiPro / iCIMS
- General browser gotchas

---

## SuccessFactors (`career*.successfactors.*`, `*.sapsf.com`, `*.ns2cloud.com`)
- **Usually needs a login.** The user signs in once per session and stays signed in for every req on that portal.
- **Jump straight to a req:** `https://<host>/careers?company=<companyId>&career_ns=job_application&career_job_req_id=<REQ>`. Find the req number in the LinkedIn description ("Reference #43986") or in the `career_job_req_id=` link on the company's job page.
- A page saying **"You already applied for this position"** means skip it and note it as already applied.
- Sections can start collapsed: click **"Expand all sections"** using a `find` ref (a JS `.click()` doesn't work).
- **Dropdowns** are SAP comboboxes. Match on the label text, click the input, then click the `[role=option]` whose text equals the answer, and retry up to 3×. Old option lists stay in the DOM, so pick from the listbox named in the input's `aria-owns` (or `aria-controls`). Skip the `.click()` if `aria-expanded` is already true, or it closes. Read every value back before Apply.
  ```js
  const lab=e=>((e.labels&&e.labels[0]?.innerText)||e.getAttribute('aria-label')||'').replace(/\s+/g,' ').trim();
  // for each [regex, value]: find input[role=combobox] whose lab matches, c.click(), wait 600ms,
  // click [role=option] in its listbox with innerText===value, verify c.value===value
  ```
- **Text fields:** `triple_click` the field, then `type`. Don't use `ctrl+a`, which can type a literal "a". Prefilled fields double up if you don't select first.
- **Radios** are `[role=radio]` elements; check the order (Yes/No) on a new form first.
- **Deleting the resume reloads the form and wipes every answer.** Swap the resume first, then fill the form. Upload: click the grey + / "Edit document" under Resume, then `find` the (hidden) file input and use `file_upload`. Never click "Upload from Device", which opens the OS picker.
- Uploading can re-parse and add empty education rows; delete extras bottom-up.
- `navigate` can be blocked by a "Leave site?" dialog if the form has unsaved changes.
- Forms vary per req. Read the tail of the form text after "Signature" each time.
- Wage fields are often numeric-only. Dates are `MM/DD/YYYY`, then Tab.
- Success shows up in `document.title`: "Successfully Applied to …".

## Workday (`*.myworkdayjobs.com`, `*.myworkdaysite.com`)
- Some tenants let you **apply as a guest**: Apply → **Autofill with Resume** → upload → walk the steps → Submit. At the end it may offer "Create Account"; skip that, the application is already in.
- `<job-url>/apply/useMyLastApplication` reuses the previous application on that tenant (including its resume, so check it).
- The resume parser is sloppy. After upload, check: **name in ALL CAPS**, phone with a duplicated +1, **job titles/companies blank**, and **project text stuffed into Company / Role Description**. Rewrite the work experience from the resume.
- "Sign in with LinkedIn" imports the LinkedIn profile, often with junk entries and a wrong degree level/end year. Fix them.
- **Workday is React:** setting `.value` with JS does *not* stick in textareas. To replace a textarea: click it, `ctrl+Home`, `ctrl+shift+End`, `Delete`, then `type`. Month/year spinbuttons accept typed `MMYYYY`.
- Dropdowns: click `button[aria-haspopup=listbox]`, wait ~800ms, click the `[role=option]` with exact text, retry up to 3×. Typeahead fields (How did you hear, Field of Study): click the search box, type, Enter, then pick via `find`. Pressing Escape inside one can select its highlighted first item, so verify. If search doesn't filter, scroll the listbox in small steps until the option renders.
- Some "How did you hear" lists are nested: open the row via its ">" arrow.
- Check the **Review** page text before submitting, and go Back to fix anything wrong.
- **"Page doesn't exist"** on one req while others load means the posting is gone, even if LinkedIn still lists it.
- Sessions expire after idling; don't leave a half-filled form overnight.

## LinkedIn Easy Apply
- Steps: contact → resume → (top choice) → experience → education → questions → review.
- **Resume upload can't be automated:** the button opens the OS file picker. If the right resume isn't in the list, ask the user to click "Upload resume" and pick it.
- Leave **"Mark as top choice"** unchecked, and **untick "Follow company"** before submitting.
- Compensation fields are numeric-only.
- The email dropdown may default to the wrong address; set it with `form_input` on the select.
- The dialog lives in a closed shadow root, so `document.querySelector` can't see it. Use `find`, screenshots, and coordinates.
- **"Apply with LinkedIn" on company sites** opens a popup Claude can't see.
- "Apply on company website" opens a **new tab**. Don't close the LinkedIn tab before using the new one, or it drops out of the tab group.

## Ashby (`jobs.ashbyhq.com`)
- No login. Go to `<job-url>/application`. Upload the resume to the **Resume** file input (not the "Autofill" one). Location is an autocomplete: type the city and pick the suggestion.
- Watch for required free-text fields like **Pronouns**. Yes/No questions are buttons.
- Success banner: "Thanks for … submitting your application".

## Eightfold (e.g. `careers.qualcomm.com`, Boston Scientific)
- May need a sign-in (the user does it). Builds a profile from an uploaded resume.
- **It mis-sets dropdowns:** Country and phone country often come up wrong (Andorra / United States). Clear with ✕, type the country, pick the option, and re-check visually. Phone country can reset on **every** application.
- Typed fields can stay `aria-invalid` until retyped: triple_click + type + Tab. Click dropdown options rather than pressing Enter.
- Tick the consent box (re-read `input[type=checkbox].checked`), then "Submit application".

## SmartRecruiters (`jobs.smartrecruiters.com`)
- Guest apply: posting page → "I'm interested" → one-page form → "Preliminary questions" → Submit. Success URL ends `/success`.
- The form is web components (shadow DOM): `read_page`/`find` can't see its inputs. Fill text fields by clicking coordinates and typing. City is an autocomplete.
- **Resume upload trick:** inject a light-DOM `<input type=file id=claude-proxy-file aria-label="Claude proxy resume file">` into `document.body`, `find` it, `file_upload` the PDF to it, then in JS: `const dt=new DataTransfer(); dt.items.add(proxy.files[0]); target.files=dt.files; target.dispatchEvent(new Event('change',{bubbles:true,composed:true})); proxy.remove()` where `target` is the Resume dropzone's `input[type=file]` (not the "Easy Apply" parser one). Confirm from the file row under the dropzone.

## Dayforce / BambooHR / Oracle Cloud / PrevueAPS
- **Dayforce (`jobs.dayforcehcm.com`):** "Apply without an account" works. Import Resume, then fix the email (can get a leading "|") and ALL-CAPS name. Each section has its own **Update** button. Save the confirmation number.
- **BambooHR (`<company>.bamboohr.com/careers`):** guest form. `/careers/list` returns JSON with job ids; open `/careers/<id>`. Resume via `file_upload` on the hidden file input. Often ends in a reCAPTCHA, so the user ticks it and submits.
- **Oracle Cloud (`*.oraclecloud.com/hcmUI/CandidateExperience`):** email + emailed one-time code (the user reads it out). Check the address lookup's postal code and read First Name back.
- **PrevueAPS:** email code, then the user must set a password. Native selects; set by JS and dispatch `change`.

## Taleo / UltiPro / iCIMS
- All need a login, and Chrome may block page reads on these domains until the user allows them via the Claude toolbar icon. Ask before spending time on them. Taleo native selects: set Country first, wait for Province to reload.

## General browser gotchas
- **Closing tabs can drop tabs out of the Claude group.** Close tabs that aren't openers, one at a time, and re-check `tabs_context_mcp`.
- **Long pauses expire sessions.** Re-check tabs before asking the user for anything.
- **Indeed (`ca.indeed.com`)** sometimes shows a Cloudflare check Claude can't pass; then open the tab for the user to apply themselves and mark it `applied --via "Indeed (applied manually)"` when they confirm. "Apply on company site" is an `/applystart?jk=` link that redirects to the employer portal.
- Some JS outputs get **"[BLOCKED: Cookie/query string data]"**. Strip `=`, `@`, URLs and odd characters from what you return, or return less.
- Coordinates shift when validation errors appear or disappear. When filling by coordinates, work **bottom-to-top**, or use refs.
- Some pages freeze for 30–90 s after an upload. Wait it out rather than retrying in a loop.
- Cookie banners: click Reject / Decline / "Reject non-essential". Never "Accept all".
