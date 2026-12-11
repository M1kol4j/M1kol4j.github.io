#!/usr/bin/env python3
"""One dev-log entry (markdown + media) -> a printable HTML page -> PDF with headless Chrome.

  python3 entry_pdf.py <index.md> <heading prefix> <media dir> <out.pdf> <title> [subtitle]

The long version of an entry goes into a PDF linked from a short entry, e.g.
  python3 entry_pdf.py content/dev-updates/ltrac_smr_2026-11-15.full.md "## 15 November 2026" \
      content/dev-updates/media content/dev-updates/media/ltrac_smr_2026-11-15.pdf "LTRAC and the adviser"

Commit hashes link to `commits:` in the front matter of the file, or else of the index.md
next to it. Needs Chrome or Chromium: the first of CHROME (an environment variable),
google-chrome, chromium, chromium-browser, and Google Chrome.app on a Mac.
"""
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile

import yaml
from markdown_it import MarkdownIt

src, head, media, out, title = sys.argv[1:6]
sub = sys.argv[6] if len(sys.argv) > 6 else ''
text = open(src, encoding='utf-8').read()
i = text.index(head)
j = text.find('\n## ', i + len(head))
body = text[i:j if j > 0 else len(text)]
body = re.sub(r'^## [^\n]*\n', '', body)                     # the title replaces the date heading


def front(path):
    m = re.match(r'---\n(.*?)\n---\n', open(path, encoding='utf-8').read(), re.S) if os.path.isfile(path) else None
    return (yaml.safe_load(m.group(1)) or {}) if m else {}


COMMIT = front(src).get('commits') or front(os.path.join(os.path.dirname(src), 'index.md')).get('commits')
MAC = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
CHROME = next((c for c in (os.environ.get('CHROME'), *map(shutil.which, ('google-chrome', 'chromium', 'chromium-browser')),
                           MAC if os.path.exists(MAC) else None) if c), None)
if not CHROME:
    sys.exit('entry_pdf: no Chrome or Chromium found; set CHROME to its path')
md = MarkdownIt('commonmark', {'html': True}).enable('table')
fig = [0]


def figure(src_, cap, wide):
    fig[0] += 1
    return (f'<figure class="{"wide" if wide else ""}"><img src="file://{os.path.join(media, os.path.basename(src_))}">'
            f'<figcaption><b>Figure {fig[0]}.</b> {md.renderInline(cap)}</figcaption></figure>')


def compare(block):
    f = {}
    for line in block.splitlines():
        m = re.match(r'(\w+):\s*(.*)$', line)
        if m:
            f[m.group(1)] = m.group(2)
    a, la = [x.strip() for x in f['a'].split('|')]
    b, lb = [x.strip() for x in f['b'].split('|')]
    fig[0] += 1
    return ('<figure class="wide pair">'
            f'<div><img src="file://{os.path.join(media, os.path.basename(a))}"><span>{html.escape(la)}</span></div>'
            f'<div><img src="file://{os.path.join(media, os.path.basename(b))}"><span>{html.escape(lb)}</span></div>'
            f'<figcaption><b>Figure {fig[0]}.</b> {md.renderInline(f.get("caption", ""))}</figcaption></figure>')


parts = []
for k, chunk in enumerate(re.split(r'```compare\n(.*?)```', body, flags=re.S)):
    if k % 2:
        parts.append(compare(chunk))
        continue
    chunk = re.sub(r'^!\[(.*?)\]\((\S+?)(?: "(wide)")?\)\s*$',
                   lambda m: '\n' + figure(m.group(2), m.group(1), m.group(3) == 'wide') + '\n',
                   chunk, flags=re.M | re.S)
    parts.append(md.render(chunk))
doc = ''.join(parts)
doc = re.sub(r'(<a\b[^>]*>)?<code>([0-9a-f]{7,40})</code>',
             lambda m: m.group(0) if m.group(1) or not COMMIT else f'<a href="{COMMIT}{m.group(2)}"><code>{m.group(2)}</code></a>',
             doc)
page = f"""<!doctype html><html><head><meta charset="utf-8"><title>{html.escape(title)}</title><style>
@page {{ size: A4; margin: 18mm 17mm 20mm 17mm; }}
body {{ font-family: 'DejaVu Serif', Georgia, serif; font-size: 10.5pt; line-height: 1.45; color: #1f1f1e; }}
h1 {{ font-size: 18pt; margin: 0 0 2pt; }} .sub {{ color: #6b6a63; margin-bottom: 14pt; }}
h3 {{ font-size: 13pt; margin: 16pt 0 6pt; break-after: avoid; }}
code {{ font-family: 'DejaVu Sans Mono', monospace; font-size: 9pt; }}
pre {{ background: #f4f3ef; padding: 6pt 8pt; font-size: 8.5pt; white-space: pre-wrap; break-inside: avoid; }}
a {{ color: #1c5cab; text-decoration: none; }}
figure {{ margin: 10pt auto; text-align: center; break-inside: avoid; width: 78%; }}
figure.wide {{ width: 100%; }}
figure img {{ max-width: 100%; }}
figure.pair {{ display: flex; flex-wrap: wrap; gap: 6pt; }}
figure.pair div {{ flex: 1 1 45%; font-size: 9pt; color: #6b6a63; }}
figcaption {{ flex-basis: 100%; text-align: left; font-size: 9pt; color: #3a3a37; margin-top: 4pt; }}
table {{ border-collapse: collapse; font-size: 9pt; margin: 8pt 0; break-inside: avoid; }}
th, td {{ border-bottom: 1px solid #ddd; padding: 3pt 6pt; text-align: left; vertical-align: top; }}
</style></head><body><h1>{html.escape(title)}</h1>
<div class="sub">{html.escape(sub)}</div>
{doc}</body></html>"""
with tempfile.TemporaryDirectory() as tmp:
    h = os.path.join(tmp, 'entry.html')
    open(h, 'w', encoding='utf-8').write(page)
    subprocess.run([CHROME, '--headless', '--disable-gpu', '--no-sandbox', '--allow-file-access-from-files',
                    '--no-pdf-header-footer', f'--print-to-pdf={out}', f'file://{h}'],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print('wrote', out, f'({fig[0]} figures)')
