"""Build a one-page resume .docx + .pdf from a JSON spec, using the base resume's formatting.

    python build_resume.py <spec.json> <out_dir> [--name "Your Name - Resume"]
    python build_resume.py --dump      # print the base resume's paragraphs with their indices

The base resume is the first .docx in resumes/base/ whose name contains "Resume" (or set
"base" in resumes/base/layout.json). Its paragraph indices, used as formatting templates,
come from resumes/base/layout.json; run --dump once and fill that file in (see SKILL.md).

The header and EDUCATION block are copied unchanged from the base resume (never tailored).
Everything after EDUCATION is rebuilt from the spec:

{
  "id": "manufacturing-process",            # metadata, ignored by the builder
  "sections": [
    {"heading": "WORK EXPERIENCE", "entries": [
      {"name": "ACME ROBOTICS", "name_note": "(Industrial Automation)",
       "right": "Toronto, ON", "role": "Engineering Intern", "dates": "May 2025 – Aug 2025",
       "bullets": ["**Bold lead-in** rest of the line"]}]},
    {"heading": "SKILLS", "lines": ["**CAD & Design:** SolidWorks ..."]}
  ]
}

Then Word (COM) exports the PDF and reports: page count, any paragraph that wraps past one
line, and how far down the page the text ends. Exit code 1 if the result is not one page.
If resumes/transcript/ holds a PDF, also writes "<name> and Transcript.pdf" (resume + transcript).
"""
import argparse
import copy
import json
import re
import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]  # project root
BASE_DIR = ROOT / "resumes" / "base"
TRANSCRIPT_DIR = ROOT / "resumes" / "transcript"

# Paragraph indices in the base resume used as formatting templates. These defaults fit
# the original author's resume only; override them in resumes/base/layout.json.
DEFAULT_LAYOUT = {
    "base": None,          # file name in resumes/base/; None = first *Resume*.docx
    "heading": 13,         # first section heading after EDUCATION (e.g. "WORK EXPERIENCE")
    "heading_gap1": 14,    # blank/rule paragraphs right after a heading
    "heading_gap2": 15,
    "entry": 16,           # an organization line ("COMPANY<tab>City, ON")
    "role": 17,            # a role line ("Job Title<tab>Dates")
    "bullet": 18,          # a bullet whose first run is bold and second plain
    "spacer": 22,          # blank line between entries
    "skill": 57,           # a skills line ("**Label:** items")
    "section_gap": 27,     # blank line before a section heading
    "edu_unindent": [],    # paragraphs to set left indent 0 (optional)
    "condense": [],        # paragraphs to tighten letter spacing slightly (optional)
}


def load_layout():
    layout = dict(DEFAULT_LAYOUT)
    f = BASE_DIR / "layout.json"
    if f.exists():
        layout.update(json.loads(f.read_text(encoding="utf-8")))
    return layout


def base_path(layout):
    if layout.get("base"):
        return BASE_DIR / layout["base"]
    found = [p for p in sorted(BASE_DIR.glob("*.docx"))
             if "resume" in p.name.lower() and not p.name.startswith("~$")]
    if not found:
        sys.exit(f"No base resume: put your resume .docx (name containing 'Resume') in {BASE_DIR}")
    return found[0]


def dump():
    layout = load_layout()
    doc = Document(base_path(layout))
    for i, p in enumerate(doc.paragraphs):
        runs = "|".join(("B:" if r.bold else "") + r.text[:20] for r in p.runs[:3])
        print(f"{i:3d}  {p.text[:70]!r}   runs[{runs}]")


def _rpr(run, bold):
    rpr = copy.deepcopy(run._r.rPr) if run._r.rPr is not None else OxmlElement("w:rPr")
    for tag in ("w:b", "w:bCs"):
        for el in rpr.findall(qn(tag)):
            rpr.remove(el)
    if bold:
        rpr.insert(0, OxmlElement("w:b"))
    return rpr


def _blank(p_el):
    """Copy of a paragraph with its pPr only (no runs)."""
    new = copy.deepcopy(p_el)
    for child in list(new):
        if child.tag != qn("w:pPr"):
            new.remove(child)
    return new


def _drop_left_tab(p_el):
    """Header/role lines: drop the 1134 left tab so a single \\t reaches the right tab."""
    for tab in p_el.iter(qn("w:tab")):
        if tab.get(qn("w:val")) == "left" and tab.get(qn("w:pos")) == "1134":
            tab.getparent().remove(tab)


def _add(p_el, text, rpr):
    r = OxmlElement("w:r")
    r.append(copy.deepcopy(rpr))
    for i, part in enumerate(text.split("\t")):
        if i:
            r.append(OxmlElement("w:tab"))
        if part:
            t = OxmlElement("w:t")
            t.set(qn("xml:space"), "preserve")
            t.text = part
            r.append(t)
    p_el.append(r)


def _rich(p_el, text, bold_rpr, plain_rpr):
    """'**bold** plain' markup → runs."""
    for i, chunk in enumerate(re.split(r"\*\*", text)):
        if chunk:
            _add(p_el, chunk, bold_rpr if i % 2 else plain_rpr)


def build_docx(spec, out_docx):
    L = load_layout()
    doc = Document(base_path(L))
    P = doc.paragraphs
    tpl = {k: P[L[name]]._p for k, name in dict(
        heading="heading", gap1="heading_gap1", gap2="heading_gap2", entry="entry", role="role",
        bullet="bullet", spacer="spacer", skill="skill", gap="section_gap").items()}
    r = {
        "heading": _rpr(P[L["heading"]].runs[0], True),
        "bold": _rpr(P[L["bullet"]].runs[0], True),
        "plain": _rpr(P[L["bullet"]].runs[1 if len(P[L["bullet"]].runs) > 1 else 0], False),
    }
    for i in L["edu_unindent"]:
        P[i].paragraph_format.left_indent = 0
    # Optional: tighten a line that wraps by a word or two in Word's rendering.
    for run in [run for i in L["condense"] for run in P[i].runs]:
        rpr = run._r.get_or_add_rPr()
        sp = OxmlElement("w:spacing")
        sp.set(qn("w:val"), "-3")  # twentieths of a point
        rpr.append(sp)
    body = doc.element.body
    sect = body[-1]
    assert sect.tag == qn("w:sectPr")
    # keep header + EDUCATION (everything before the first heading), drop the rest
    for el in [P[i]._p for i in range(L["heading"], len(P))]:
        body.remove(el)
    out = []

    def spacer():
        out.append(_blank(tpl["spacer"]))

    for si, sec in enumerate(spec["sections"]):
        if si:
            out.append(_blank(tpl["gap"]))
        h = _blank(tpl["heading"])
        _add(h, sec["heading"].upper(), r["heading"])
        out += [h, _blank(tpl["gap1"]), _blank(tpl["gap2"])]
        for ei, e in enumerate(sec.get("entries", [])):
            if ei:
                spacer()
            p = _blank(tpl["entry"])
            _drop_left_tab(p)
            _add(p, e["name"].upper(), r["bold"])
            if e.get("name_note"):
                _add(p, "  " + e["name_note"], r["plain"])
            if e.get("right"):
                _add(p, "\t" + e["right"], r["plain"])
            out.append(p)
            if e.get("subheader"):  # e.g. a lab/department under the organization name
                p = _blank(tpl["role"])
                _drop_left_tab(p)
                _add(p, e["subheader"], r["plain"])
                out.append(p)
            if e.get("role"):
                p = _blank(tpl["role"])
                _drop_left_tab(p)
                _add(p, e["role"] + ("\t" + e["dates"] if e.get("dates") else ""), r["plain"])
                out.append(p)
            for b in e.get("bullets", []):
                p = _blank(tpl["bullet"])
                _rich(p, b, r["bold"], r["plain"])
                out.append(p)
        for line in sec.get("lines", []):
            p = _blank(tpl["skill"])
            _rich(p, line, r["bold"], r["plain"])
            out.append(p)
    for el in out:
        sect.addprevious(el)
    doc.save(out_docx)


def word_export(docx_path, pdf_path):
    ps = HERE / "word_export.ps1"
    res = subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps),
         str(docx_path), str(pdf_path)],
        capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode:
        sys.exit(f"Word export failed:\n{res.stdout}\n{res.stderr}")
    return res.stdout


def merge_transcript(resume_pdf, out_pdf):
    pdfs = sorted(TRANSCRIPT_DIR.glob("*.pdf"))
    if not pdfs:
        return None
    from pypdf import PdfWriter
    w = PdfWriter()
    w.append(str(resume_pdf))
    w.append(str(pdfs[0]))
    w.write(str(out_pdf))
    return pdfs[0].name


def main():
    if "--dump" in sys.argv:
        return dump()
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("out_dir")
    ap.add_argument("--name", default="Resume")
    a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
    out = Path(a.out_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    docx_path, pdf_path = out / f"{a.name}.docx", out / f"{a.name}.pdf"
    build_docx(spec, docx_path)
    report = word_export(docx_path, pdf_path)
    print(report.strip())
    m = re.search(r"PAGES=(\d+)", report)
    pages = int(m.group(1)) if m else 0
    if pages == 1:
        t = merge_transcript(pdf_path, out / f"{a.name} and Transcript.pdf")
        print(f"TRANSCRIPT={'merged ' + t if t else 'none (no PDF in resumes/transcript/)'}")
    print(f"DOCX={docx_path}\nPDF={pdf_path}")
    sys.exit(0 if pages == 1 else 1)


if __name__ == "__main__":
    main()
