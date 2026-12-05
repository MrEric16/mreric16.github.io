#!/usr/bin/env python3
"""Adds (or with --remove, takes out) the Christmas theme tag on the themed sub-pages. The files xmas-pages.css / xmas-pages.js
come from build-xmas-lab.py. Round trip is byte-exact; idempotent."""
import sys, re, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
TAG = '<!--XMAS-PG--><script src="xmas-pages.js"></script><!--/XMAS-PG-->'
pages = sorted(p for p in root.glob('*.html') if 'USER_THEME_KEYS' in p.read_text(encoding='utf-8') and p.name not in ('index.html', 'xmas-lab.html', 'uae-lab.html'))
for p in pages:
    s = p.read_text(encoding='utf-8')
    if '--remove' in sys.argv:
        t = s.replace(TAG, '')
    elif 'XMAS-PG' in s:
        continue
    else:
        assert s.count('<head>') == 1, p.name
        t = s.replace('<head>', '<head>' + TAG, 1)
    if t != s: p.write_text(t, encoding='utf-8')
print(('removed from ' if '--remove' in sys.argv else 'tagged ') + str(len(pages)) + ' pages')
