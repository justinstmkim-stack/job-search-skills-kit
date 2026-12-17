#!/bin/bash
# Convert a .docx to PDF with Pages, then report the page count and save a PNG preview of page 1.
# Usage: bash scripts/export_pdf.sh <in.docx> <out.pdf>
# Prints: PAGES=<n> and PREVIEW=<path>. A resume must be PAGES=1.
set -euo pipefail
in="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
out_dir="$(cd "$(dirname "$2")" && pwd)"; out="$out_dir/$(basename "$2")"
rm -f "$out"

osascript <<EOF >/dev/null
tell application "Pages"
  set d to open (POSIX file "$in")
  delay 1
  export d to (POSIX file "$out") as PDF
  close d saving no
end tell
EOF

pages=$(osascript -l JavaScript -e "ObjC.import('PDFKit'); \$.PDFDocument.alloc.initWithURL(\$.NSURL.fileURLWithPath('$out')).pageCount")
preview="${out%.pdf}_preview.png"
sips -s format png "$out" --out "$preview" >/dev/null 2>&1 || true
echo "PAGES=$pages"
echo "PREVIEW=$preview"

# Real-text check: application systems need selectable text, not an image of text.
chars=$(osascript -l JavaScript -e "ObjC.import('PDFKit'); var s=\$.PDFDocument.alloc.initWithURL(\$.NSURL.fileURLWithPath('$out')).string; s.isNil() ? 0 : s.js.replace(/\\s/g,'').length")
if [ "${chars:-0}" -gt 500 ]; then echo "TEXT=ok ($chars characters)"; else echo "TEXT=MISSING (only ${chars:-0} characters): the PDF may be an image"; fi
