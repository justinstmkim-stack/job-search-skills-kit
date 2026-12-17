#!/usr/bin/env python3
"""Build a one-page .docx resume from a resume JSON file. Python 3.9+, standard library only, any OS.

Usage: python3 build_resume.py <resume.json> <out.docx> [--annotate] [--base profile/base-resume.json]

  --annotate  adds the red notes (summary_notes, each job's notes, skills_notes, annotation_key) for review.
              The annotated copy may run past one page; it's for review only, never for sending.

The header (name, phone, email, location, portfolio, linkedin) and education come from base-resume.json,
overridden by "header" / "education" in the resume JSON. The base file is found with --base, or by looking
for profile/base-resume.json in the folders above the resume JSON.

Optional resume JSON fields: headline, volunteer {org, dates, bullets}, font (default "Times New Roman"),
font_size (body points, 10-12, default 11), spacing (0-1: a little extra air when the page ends short).
"""
import argparse
import json
import os
import sys
import zipfile

W_NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"')
HYPERLINK = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink"


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;"))


def find_base(resume_path, explicit):
    if explicit:
        return explicit
    d = os.path.dirname(os.path.abspath(resume_path))
    for _ in range(6):
        for name in ("base-resume.json", "base_resume.json"):
            p = os.path.join(d, "profile", name)
            if os.path.exists(p):
                return p
        d = os.path.dirname(d)
    return None


def build(r, base, annotate):
    H = dict(base.get("header") or {})
    H.update(r.get("header") or {})
    education = r.get("education") or base.get("education") or {}
    font = esc(r.get("font") or base.get("font") or "Times New Roman")
    try:
        size = float(r.get("font_size") or 11)
    except (TypeError, ValueError):
        size = 11
    SZ = int(round(2 * max(10, min(12, size))))  # half-points
    try:
        SP = max(0.0, min(1.0, float(r.get("spacing") or 0)))
    except (TypeError, ValueError):
        SP = 0.0
    LINE = 264                    # 1.1 line spacing
    TEXT_W = 12240 - 2 * 1008     # letter width minus 0.7in margins, in twips
    RF = '<w:rFonts w:ascii="%s" w:hAnsi="%s" w:cs="%s" w:eastAsia="%s"/>' % (font, font, font, font)
    B, I = "<w:b/><w:bCs/>", "<w:i/><w:iCs/>"
    RED = '<w:color w:val="C00000"/><w:sz w:val="17"/><w:szCs w:val="17"/>'
    rels = []

    def run(t, rpr=""):
        return '<w:r><w:rPr>%s%s</w:rPr><w:t xml:space="preserve">%s</w:t></w:r>' % (RF, rpr, esc(t))

    def link(url, label):
        rid = "rIdL%d" % (len(rels) + 1)
        rels.append('<Relationship Id="%s" Type="%s" Target="%s" TargetMode="External"/>' % (rid, HYPERLINK, esc(url)))
        return ('<w:hyperlink r:id="%s"><w:r><w:rPr>%s<w:color w:val="1155CC"/><w:u w:val="single"/></w:rPr>'
                '<w:t xml:space="preserve">%s</w:t></w:r></w:hyperlink>' % (rid, RF, esc(label)))

    def para(inner, ppr=""):
        return "<w:p><w:pPr>%s<w:rPr>%s</w:rPr></w:pPr>%s</w:p>" % (ppr, RF, inner)

    def spacing(before, after, line=LINE):
        return '<w:spacing w:before="%d" w:after="%d" w:line="%d" w:lineRule="auto"/>' % (before, after, line)

    def note(n):
        return run(" (%s)" % n, RED) if annotate and n else ""

    RTAB = '<w:tabs><w:tab w:val="right" w:leader="none" w:pos="%d"/></w:tabs>' % TEXT_W
    body = []
    body.append(para(run(H.get("name") or "Your Name", B + '<w:sz w:val="30"/><w:szCs w:val="30"/>'),
                     '<w:jc w:val="center"/>' + spacing(0, 40, 240)))
    if r.get("headline"):
        body.append(para(run(r["headline"], '<w:color w:val="404040"/>'), '<w:jc w:val="center"/>' + spacing(0, 20)))
    bits = []
    if H.get("phone"):
        bits.append(run(H["phone"]))
    if H.get("email"):
        bits.append(link("mailto:" + H["email"], H["email"]))
    if H.get("location"):
        bits.append(run(H["location"]))
    if H.get("portfolio"):
        bits.append(link(H["portfolio"], "Portfolio"))
    if H.get("linkedin"):
        bits.append(link(H["linkedin"], "LinkedIn"))
    body.append(para(run(" | ").join(bits), '<w:jc w:val="center"/>' + spacing(0, 0)))
    if annotate and r.get("annotation_key"):
        keys = r["annotation_key"] if isinstance(r["annotation_key"], list) else [r["annotation_key"]]
        for t in keys:
            body.append(para(run(t, RED), spacing(60, 60, 252)))

    def heading(text, first=False):
        return para(run(text, B), '<w:pBdr><w:bottom w:val="single" w:sz="4" w:space="1" w:color="000000"/></w:pBdr>' +
                    spacing(160 if first else 240 + round(60 * SP), 100 + round(20 * SP)))

    def bullet(text, n, last):
        after = (80 if (last or (annotate and n)) else 30) + round(10 * SP)
        return para(run(text) + note(n), '<w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr>' +
                    spacing(0, after) + '<w:ind w:left="720" w:hanging="320"/>')

    def line_lr(left, right, lr, rr, before):
        return para(run(left, lr) + "<w:r><w:rPr>%s</w:rPr><w:tab/></w:r>" % RF + run(right or "", rr), RTAB + spacing(before, 0))

    def nth(lst, i):
        return lst[i] if lst and i < len(lst) else None

    body.append(heading("Summary", True))
    summary = r.get("summary") or []
    for i, s in enumerate(summary):
        body.append(bullet(s, nth(r.get("summary_notes"), i), i == len(summary) - 1))
    body.append(heading("Experience"))
    for i, job in enumerate(r.get("experience") or []):
        dates = " – ".join(p.strip() for p in str(job.get("dates") or "").split(" - "))
        body.append(line_lr(job.get("company", ""), dates, B, "", 0 if i == 0 else 200 + round(60 * SP)))
        body.append(line_lr(job.get("title", ""), job.get("location", ""), I, I, 0))
        bl = job.get("bullets") or []
        for k, b in enumerate(bl):
            body.append(bullet(b, nth(job.get("notes"), k), k == len(bl) - 1))
    vol = r.get("volunteer") or {}
    if vol.get("org"):
        body.append(heading("Volunteer"))
        body.append(line_lr(vol["org"], vol.get("dates", ""), B, "", 0))
        vb = vol.get("bullets") or []
        for k, b in enumerate(vb):
            body.append(bullet(b, None, k == len(vb) - 1))
    if r.get("skills"):
        body.append(heading("Skills"))
        for i, s in enumerate(r["skills"]):
            body.append(para(run(s.get("label", "") + ": ", B) + run(" · ".join(s.get("items") or [])) +
                             note(nth(r.get("skills_notes"), i)), spacing(0, 50)))
    if education.get("degree"):
        body.append(heading("Education"))
        body.append(para(run(education["degree"], B) + run(" " + education["rest"] if education.get("rest") else ""), spacing(0, 0)))

    files = {
        "[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" '
        'ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
        '<Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/></Types>',
        "_rels/.rels": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>',
        "word/_rels/document.xml.rels": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rIdS" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/><Relationship Id="rIdN" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" Target="numbering.xml"/>%s</Relationships>' % "".join(rels),
        "word/styles.xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<w:styles %s><w:docDefaults><w:rPrDefault><w:rPr>%s<w:sz w:val="%d"/><w:szCs w:val="%d"/><w:lang w:val="en-US"/></w:rPr>'
        '</w:rPrDefault><w:pPrDefault><w:pPr>%s</w:pPr></w:pPrDefault></w:docDefaults><w:style w:type="paragraph" w:default="1" '
        'w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style></w:styles>' % (W_NS, RF, SZ, SZ, spacing(0, 0)),
        "word/numbering.xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<w:numbering %s><w:abstractNum w:abstractNumId="0"><w:multiLevelType w:val="singleLevel"/><w:lvl w:ilvl="0"><w:start w:val="1"/>'
        '<w:numFmt w:val="bullet"/><w:lvlText w:val="•"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="720" w:hanging="320"/></w:pPr>'
        '<w:rPr>%s</w:rPr></w:lvl></w:abstractNum><w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num></w:numbering>' % (W_NS, RF),
        "word/document.xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<w:document %s><w:body>%s<w:sectPr><w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="720" w:right="1008" '
        'w:bottom="720" w:left="1008" w:header="0" w:footer="0" w:gutter="0"/></w:sectPr></w:body></w:document>' % (W_NS, "".join(body)),
    }
    return files, SZ


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("resume_json")
    ap.add_argument("out_docx")
    ap.add_argument("--annotate", action="store_true")
    ap.add_argument("--base")
    a = ap.parse_args()
    with open(a.resume_json, encoding="utf-8") as f:
        r = json.load(f)
    base_path = find_base(a.resume_json, a.base)
    base = {}
    if base_path:
        with open(base_path, encoding="utf-8") as f:
            base = json.load(f)
    else:
        print("NOTE: no profile/base-resume.json found; the header comes only from the resume JSON.", file=sys.stderr)
    files, SZ = build(r, base, a.annotate)
    out = os.path.abspath(a.out_docx)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = out + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for name in ("[Content_Types].xml", "_rels/.rels", "word/_rels/document.xml.rels", "word/styles.xml",
                     "word/numbering.xml", "word/document.xml"):
            z.writestr(name, files[name])
    os.replace(tmp, out)
    lim = round(200 * 22 / SZ)  # a bullet over ~2 lines at 11pt with these margins
    lines = list(r.get("summary") or []) + [b for j in (r.get("experience") or []) for b in (j.get("bullets") or [])]
    long = [b for b in lines if len(b) > lim]
    print("Built " + out)
    if long:
        print("WARNING: over %d characters (may wrap to 3 lines; check the preview):" % lim)
        for b in long:
            print("  [%d] %s…" % (len(b), b[:70]))
    else:
        print("All lines within %d characters." % lim)


if __name__ == "__main__":
    main()
