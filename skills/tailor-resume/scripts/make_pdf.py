#!/usr/bin/env python3
"""Turn a .docx resume into a PDF with whatever this computer has, then check it.

Usage: python3 make_pdf.py <in.docx> <out.pdf> [--app auto|pages|word|libreoffice]
       python3 make_pdf.py --check <file.pdf>      (only count pages / check text of an existing PDF)

Tries, in order (auto): on a Mac, Pages then Microsoft Word then LibreOffice; on Windows, Microsoft Word then
LibreOffice; on Linux, LibreOffice. Prints:
  APP=<app used>   PAGES=<n>   TEXT=ok|MISSING   PREVIEW=<png path>|none
A resume must be PAGES=1. If no app can do it, prints NO_PDF_APP with what to do by hand and exits 3.
"""
import argparse
import glob
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import zlib

SYSTEM = platform.system()  # Darwin, Windows, Linux


def run(cmd, timeout=120, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, **kw)


def osa_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


# ------------------------------------------------------------------ converters

def with_pages(src, out):
    if not os.path.isdir("/Applications/Pages.app"):
        return False
    script = """tell application "Pages"
  set d to open (POSIX file %s)
  delay 1
  export d to (POSIX file %s) as PDF
  close d saving no
end tell""" % (osa_str(src), osa_str(out))
    r = run(["osascript", "-e", script], timeout=180)
    return r.returncode == 0 and os.path.exists(out)


def with_word_mac(src, out):
    if not os.path.isdir("/Applications/Microsoft Word.app"):
        return False
    script = """tell application "Microsoft Word"
  open (POSIX file %s)
  set d to active document
  save as d file name %s file format format PDF
  close d saving no
end tell""" % (osa_str(src), osa_str(out))
    r = run(["osascript", "-e", script], timeout=180)
    return r.returncode == 0 and os.path.exists(out)


def with_word_windows(src, out):
    ps = shutil.which("powershell") or shutil.which("pwsh")
    if not ps:
        return False
    script = (
        "$ErrorActionPreference='Stop';"
        "$w=New-Object -ComObject Word.Application;$w.Visible=$false;$w.DisplayAlerts=0;"
        "try{$d=$w.Documents.Open('%s',$false,$true);$d.ExportAsFixedFormat('%s',17);$d.Close(0)}finally{$w.Quit()}"
        % (src.replace("'", "''"), out.replace("'", "''")))
    try:
        r = run([ps, "-NoProfile", "-NonInteractive", "-Command", script], timeout=180)
    except Exception:
        return False
    return r.returncode == 0 and os.path.exists(out)


def soffice_path():
    for c in ("soffice", "libreoffice"):
        p = shutil.which(c)
        if p:
            return p
    cands = ["/Applications/LibreOffice.app/Contents/MacOS/soffice"]
    for base in (os.environ.get("ProgramFiles", ""), os.environ.get("ProgramFiles(x86)", "")):
        if base:
            cands.append(os.path.join(base, "LibreOffice", "program", "soffice.exe"))
    for c in cands:
        if os.path.exists(c):
            return c
    return None


def with_libreoffice(src, out):
    exe = soffice_path()
    if not exe:
        return False
    tmpdir = tempfile.mkdtemp(prefix="resume_pdf_")
    try:
        r = run([exe, "--headless", "--convert-to", "pdf", "--outdir", tmpdir, src], timeout=180)
        made = glob.glob(os.path.join(tmpdir, "*.pdf"))
        if r.returncode != 0 or not made:
            return False
        shutil.move(made[0], out)
        return True
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


ORDER = {
    "Darwin": [("pages", with_pages), ("word", with_word_mac), ("libreoffice", with_libreoffice)],
    "Windows": [("word", with_word_windows), ("libreoffice", with_libreoffice)],
}


# ------------------------------------------------------------------ checks

def pdf_streams(data):
    for m in re.finditer(rb"stream\r?\n", data):
        start = m.end()
        end = data.find(b"endstream", start)
        if end < 0:
            continue
        chunk = data[start:end]
        try:
            yield zlib.decompress(chunk)
        except zlib.error:
            try:
                yield zlib.decompressobj().decompress(chunk)
            except zlib.error:
                continue


def page_count(path):
    """Page count: PDFKit on a Mac; elsewhere read the PDF's page tree (including compressed object streams)."""
    if SYSTEM == "Darwin":
        js = ("ObjC.import('PDFKit'); var d = $.PDFDocument.alloc.initWithURL($.NSURL.fileURLWithPath(%s));"
              " d.isNil() ? -1 : d.pageCount" % osa_str(os.path.abspath(path)))
        try:
            n = int(run(["osascript", "-l", "JavaScript", "-e", js], timeout=30).stdout.strip())
            if n >= 0:
                return n
        except Exception:
            pass
    data = open(path, "rb").read()
    blobs = [data] + list(pdf_streams(data))
    counts = []
    for b in blobs:
        for m in re.finditer(rb"/Type\s*/Pages\b(.*?)>>", b, re.S):
            c = re.search(rb"/Count\s+(\d+)", m.group(1))
            if c:
                counts.append(int(c.group(1)))
        for m in re.finditer(rb"<<((?:(?!>>).)*?)/Type\s*/Pages\b", b, re.S):
            c = re.search(rb"/Count\s+(\d+)", m.group(1))
            if c:
                counts.append(int(c.group(1)))
    if counts:
        return max(counts)
    pages = sum(len(re.findall(rb"/Type\s*/Page\b", b)) for b in blobs)
    return pages or -1


def text_check(path):
    """('ok'|'MISSING', detail). Application systems need real text, not a picture of text."""
    if SYSTEM == "Darwin":
        js = ("ObjC.import('PDFKit'); var s = $.PDFDocument.alloc.initWithURL($.NSURL.fileURLWithPath(%s)).string;"
              " s.isNil() ? 0 : s.js.replace(/\\s/g, '').length" % osa_str(os.path.abspath(path)))
        try:
            n = int(run(["osascript", "-l", "JavaScript", "-e", js], timeout=30).stdout.strip())
            return ("ok" if n > 500 else "MISSING"), "%d characters" % n
        except Exception:
            pass
    data = open(path, "rb").read()
    ops = sum(len(re.findall(rb"\)\s*Tj|\]\s*TJ|>\s*Tj", b)) for b in [data] + list(pdf_streams(data)))
    return ("ok" if ops > 20 else "MISSING"), "%d text runs" % ops


def preview(path):
    if SYSTEM == "Darwin" and shutil.which("sips"):
        png = re.sub(r"\.pdf$", "", path) + "_preview.png"
        r = run(["sips", "-s", "format", "png", path, "--out", png], timeout=60)
        if r.returncode == 0 and os.path.exists(png):
            return png
    return "none"


def report(pdf, app):
    n = page_count(pdf)
    t, detail = text_check(pdf)
    print("APP=%s" % app)
    print("PAGES=%s" % n)
    print("TEXT=%s (%s)" % (t, detail))
    print("PREVIEW=%s" % preview(pdf))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("docx", nargs="?")
    ap.add_argument("pdf", nargs="?")
    ap.add_argument("--app", default=os.environ.get("RESUME_PDF_APP", "auto"))
    ap.add_argument("--check", metavar="PDF", help="only check an existing PDF")
    a = ap.parse_args()
    if a.check:
        report(os.path.abspath(a.check), "none (check only)")
        return
    if not (a.docx and a.pdf):
        ap.error("give <in.docx> <out.pdf>, or --check <file.pdf>")
    src, out = os.path.abspath(a.docx), os.path.abspath(a.pdf)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(out):
        os.remove(out)
    order = ORDER.get(SYSTEM, [("libreoffice", with_libreoffice)])
    if a.app != "auto":
        order = [x for x in order if x[0] == a.app]
    for name, fn in order:
        try:
            if fn(src, out):
                report(out, name)
                return
        except Exception as e:  # an app that's installed but fails: try the next one
            print("(%s failed: %s)" % (name, e), file=sys.stderr)
    print("NO_PDF_APP: couldn't make a PDF here (tried %s)." % ", ".join(n for n, _ in order))
    print("Open %s in Word, Pages, LibreOffice or Google Docs, save or download it as PDF to %s, "
          "then run: python3 make_pdf.py --check %s" % (src, out, out))
    sys.exit(3)


if __name__ == "__main__":
    main()
