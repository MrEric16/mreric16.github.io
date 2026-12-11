#!/usr/bin/env python3
"""Builds greet-lab.html: a copy of the real app (index.html) with the greeting-video splash and the permanent
in-app player injected, plus a small lab panel (replay splash, simulate before/in/after the window, swap video id).
index.html is never modified. The Sindarov tile is stripped from the copy so the two do not fight."""
import pathlib, re
root = pathlib.Path(__file__).resolve().parent.parent
VIDEO_ID = '3Uo0JAUWijM'   # placeholder until the real video is uploaded
s = (root / 'index.html').read_text(encoding='utf-8')
s = re.sub(r'<script>\n/\* Sindarov tribute card.*?</script>\n', '', s, flags=re.S)
block = (root / 'scripts' / 'greet' / 'block.html').read_text(encoding='utf-8').replace('__VIDEO_ID__', VIDEO_ID)
mk = '<!--XMAS-JS-START-->'
assert s.count(mk) == 1
s = s.replace(mk, '<script>window.GREET_LAB = true;</script>\n' + block + mk, 1)
s = re.sub(r'<title>.*?</title>', '<title>Greeting lab</title>', s, 1, flags=re.S)
s = s.replace('<head>', '<head>\n<meta name="robots" content="noindex">', 1)
(root / 'greet-lab.html').write_text(s, encoding='utf-8')
print('greet-lab.html written', len(s))
