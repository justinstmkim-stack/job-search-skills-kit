// Build a one-page .docx resume from resume JSON. No template file needed; runs on stock macOS (JavaScript for Automation).
// Usage: osascript -l JavaScript scripts/build_resume.js <resume.json> <out.docx> [--annotate]
//   --annotate adds the red notes (summary_notes, each job's notes, skills_notes, annotation_key) for review.
//   The annotated copy may run past one page; it's for review only, never for sending.
// The header (name, phone, email, location, portfolio, linkedin) comes from profile/base_resume.json, overridden by
// any "header" in the resume JSON. Optional resume JSON fields: headline, volunteer {org, dates, bullets},
// font (default "Times New Roman"), font_size (body points, default 11), spacing (0–1: extra air when a page ends short).
ObjC.import('Foundation');

function run(argv) {
  if (argv.length < 2) return 'usage: build_resume.js <resume.json> <out.docx> [--annotate]';
  const jsonPath = abs(argv[0]), outPath = abs(argv[1]);
  const annotate = argv[2] === '--annotate';
  const kitRoot = abs(scriptDir() + '/..');
  const r = JSON.parse(read(jsonPath));
  const basePath = kitRoot + '/profile/base_resume.json';
  const base = exists(basePath) ? JSON.parse(read(basePath)) : {};
  const H = Object.assign({}, base.header || {}, r.header || {});
  const education = r.education || base.education || {};

  const FONT = esc(r.font || base.font || 'Times New Roman');
  const SZ = Math.round(2 * Math.max(10, Math.min(12, Number(r.font_size) || 11)));   // half-points
  const SP = Math.max(0, Math.min(1, Number(r.spacing) || 0));
  const LINE = 264;                         // 1.1 line spacing
  const TEXT_W = 12240 - 2 * 1008;          // letter width minus 0.7in margins, in twips
  const RF = `<w:rFonts w:ascii="${FONT}" w:hAnsi="${FONT}" w:cs="${FONT}" w:eastAsia="${FONT}"/>`;
  const B = '<w:b/><w:bCs/>', I = '<w:i/><w:iCs/>';
  const RED = '<w:color w:val="C00000"/><w:sz w:val="17"/><w:szCs w:val="17"/>';
  const rels = [];
  const run_ = (t, rpr = '') => `<w:r><w:rPr>${RF}${rpr}</w:rPr><w:t xml:space="preserve">${esc(t)}</w:t></w:r>`;
  const link = (url, label) => {
    const id = 'rIdL' + (rels.length + 1);
    rels.push(`<Relationship Id="${id}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink" Target="${esc(url)}" TargetMode="External"/>`);
    return `<w:hyperlink r:id="${id}"><w:r><w:rPr>${RF}<w:color w:val="1155CC"/><w:u w:val="single"/></w:rPr><w:t xml:space="preserve">${esc(label)}</w:t></w:r></w:hyperlink>`;
  };
  const para = (inner, ppr = '') => `<w:p><w:pPr>${ppr}<w:rPr>${RF}</w:rPr></w:pPr>${inner}</w:p>`;
  const spacing = (before, after, line = LINE) => `<w:spacing w:before="${before}" w:after="${after}" w:line="${line}" w:lineRule="auto"/>`;
  const note = n => (annotate && n) ? run_(' (' + n + ')', RED) : '';
  const RTAB = `<w:tabs><w:tab w:val="right" w:leader="none" w:pos="${TEXT_W}"/></w:tabs>`;

  let body = '';
  // Name, optional headline, contact line
  body += para(run_(H.name || 'Your Name', `${B}<w:sz w:val="30"/><w:szCs w:val="30"/>`), `<w:jc w:val="center"/>${spacing(0, 40, 240)}`);
  if (r.headline) body += para(run_(r.headline, '<w:color w:val="404040"/>'), `<w:jc w:val="center"/>${spacing(0, 20)}`);
  const bits = [];
  if (H.phone) bits.push(run_(H.phone));
  if (H.email) bits.push(link('mailto:' + H.email, H.email));
  if (H.location) bits.push(run_(H.location));
  if (H.portfolio) bits.push(link(H.portfolio, 'Portfolio'));
  if (H.linkedin) bits.push(link(H.linkedin, 'LinkedIn'));
  body += para(bits.join(run_(' | ')), `<w:jc w:val="center"/>${spacing(0, 0)}`);

  if (annotate && r.annotation_key) [].concat(r.annotation_key).forEach(t => body += para(run_(t, RED), spacing(60, 60, 252)));

  const heading = (text, first) => para(run_(text, B),
    `<w:pBdr><w:bottom w:val="single" w:sz="4" w:space="1" w:color="000000"/></w:pBdr>${spacing(first ? 160 : 240 + Math.round(60 * SP), 100 + Math.round(20 * SP))}`);
  const bullet = (text, n, last) => para(run_(text) + note(n),
    `<w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr>${spacing(0, (last || (annotate && n) ? 80 : 30) + Math.round(10 * SP))}<w:ind w:left="720" w:hanging="320"/>`);
  const lineLR = (left, right, lr, rr, before) => para(run_(left, lr) + `<w:r><w:rPr>${RF}</w:rPr><w:tab/></w:r>` + run_(right || '', rr),
    `${RTAB}${spacing(before, 0)}`);

  body += heading('Summary', true);
  (r.summary || []).forEach((s, i, a) => body += bullet(s, (r.summary_notes || [])[i], i === a.length - 1));
  body += heading('Experience');
  (r.experience || []).forEach((job, i) => {
    body += lineLR(job.company, String(job.dates || '').replace(/\s+-\s+/g, ' – '), B, '', i === 0 ? 0 : 200 + Math.round(60 * SP));
    body += lineLR(job.title, job.location, I, I, 0);
    (job.bullets || []).forEach((b, k, a) => body += bullet(b, (job.notes || [])[k], k === a.length - 1));
  });
  if (r.volunteer && r.volunteer.org) {
    body += heading('Volunteer');
    body += lineLR(r.volunteer.org, r.volunteer.dates || '', B, '', 0);
    (r.volunteer.bullets || []).forEach((b, k, a) => body += bullet(b, null, k === a.length - 1));
  }
  if ((r.skills || []).length) {
    body += heading('Skills');
    r.skills.forEach((s, i) => body += para(run_(s.label + ': ', B) + run_((s.items || []).join(' · ')) + note((r.skills_notes || [])[i]), spacing(0, 50)));
  }
  if (education.degree) {
    body += heading('Education');
    body += para(run_(education.degree, B) + run_(education.rest ? ' ' + education.rest : ''), spacing(0, 0));
  }

  const W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"';
  const files = {
    '[Content_Types].xml': `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/><Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/></Types>`,
    '_rels/.rels': `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>`,
    'word/_rels/document.xml.rels': `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rIdS" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/><Relationship Id="rIdN" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" Target="numbering.xml"/>${rels.join('')}</Relationships>`,
    'word/styles.xml': `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles ${W}><w:docDefaults><w:rPrDefault><w:rPr>${RF}<w:sz w:val="${SZ}"/><w:szCs w:val="${SZ}"/><w:lang w:val="en-US"/></w:rPr></w:rPrDefault><w:pPrDefault><w:pPr>${spacing(0, 0)}</w:pPr></w:pPrDefault></w:docDefaults><w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style></w:styles>`,
    'word/numbering.xml': `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:numbering ${W}><w:abstractNum w:abstractNumId="0"><w:multiLevelType w:val="singleLevel"/><w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="•"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="720" w:hanging="320"/></w:pPr><w:rPr>${RF}</w:rPr></w:lvl></w:abstractNum><w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num></w:numbering>`,
    'word/document.xml': `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document ${W}><w:body>${body}<w:sectPr><w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="720" w:right="1008" w:bottom="720" w:left="1008" w:header="0" w:footer="0" w:gutter="0"/></w:sectPr></w:body></w:document>`,
  };

  const tmp = $.NSTemporaryDirectory().js + 'resume_build_' + Date.now();
  for (const [name, text] of Object.entries(files)) {
    const p = tmp + '/' + name;
    sh(`mkdir -p '${p.replace(/\/[^\/]+$/, '')}'`);
    write(p, text);
  }
  sh(`rm -f '${q(outPath)}' && cd '${tmp}' && zip -q -X -r '${q(outPath)}' '[Content_Types].xml' _rels word && rm -rf '${tmp}'`);

  // A bullet over ~2 lines of text is too long. Rough limit at 11pt with these margins.
  const lim = Math.round(200 * 22 / SZ);
  const long = [...(r.summary || []), ...(r.experience || []).flatMap(j => j.bullets || [])].filter(b => b.length > lim);
  return 'Built ' + outPath + (long.length ? `\nWARNING: over ${lim} characters (may wrap to 3 lines; check the preview):\n` +
    long.map(b => `  [${b.length}] ${b.slice(0, 70)}…`).join('\n') : `\nAll lines within ${lim} characters.`);
}

function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
function q(s) { return String(s).replace(/'/g, "'\\''"); }
function scriptDir() {
  const args = $.NSProcessInfo.processInfo.arguments; const n = args.count;
  for (let i = 0; i < n; i++) { const a = args.objectAtIndex(i).js; if (/build_resume\.js$/.test(a)) return abs(a).replace(/\/[^\/]+$/, ''); }
  return abs('scripts');
}
function abs(p) {
  const s = $.NSString.alloc.initWithUTF8String(p);
  const full = s.isAbsolutePath ? s : $.NSString.alloc.initWithUTF8String($.NSFileManager.defaultManager.currentDirectoryPath.js + '/' + p);
  return full.stringByStandardizingPath.js;
}
function exists(p) { return $.NSFileManager.defaultManager.fileExistsAtPath(p); }
function read(p) {
  const s = $.NSString.stringWithContentsOfFileEncodingError(p, $.NSUTF8StringEncoding, null);
  if (s.isNil()) throw new Error('Cannot read ' + p);
  return s.js;
}
function write(p, text) { $.NSString.alloc.initWithUTF8String(text).writeToFileAtomicallyEncodingError(p, true, $.NSUTF8StringEncoding, null); }
function sh(cmd) { const app = Application.currentApplication(); app.includeStandardAdditions = true; return app.doShellScript(cmd); }
