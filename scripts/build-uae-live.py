#!/usr/bin/env python3
"""Injects the UAE National Day theme into the real index.html, forced for everyone from
1 Dec 2026 00:01 until 3 Dec 2026 00:00 (Tashkent time, i.e. through the end of 2 Dec).
Reuses the verified theme code from build-uae-lab.py; the lab simulator panel stays in the DOM but hidden.
After the window ends the injected elements remove themselves on next load. Idempotent: refuses to run twice."""
import pathlib, re, sys
root = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root / 'scripts'))
lab = (root / 'scripts' / 'build-uae-lab.py').read_text(encoding='utf-8')
ns = {'__file__': str(root / 'scripts' / 'build-uae-lab.py')}
exec(compile(lab.split('out = src')[0], 'build-uae-lab', 'exec'), ns)
CSS, HTML, FLAG, JS = ns['CSS'], ns['HTML'], ns['FLAG'], ns['JS']
uae_sky = ns['uae_sky']
src = (root / 'index.html').read_text(encoding='utf-8')
if 'id="uae-live-js"' in src:
    sys.exit('already injected')

def sub(s, old, new):
    assert old in s, old[:60]
    return s.replace(old, new, 1)

CSS = sub(CSS, '<style id="uae-lab-css">', '<style id="uae-live-css">')
CSS = sub(CSS, '</style>', '#uaeLab{ display:none !important; }\n</style>')
JS = sub(JS, '<script id="uae-lab-js">', '<script id="uae-live-js">')
JS = sub(JS, "var START=tk('2026-11-30T00:00'),F_START=tk('2026-12-02T00:00'),END=tk('2026-12-03T00:00');",
 "var START=tk('2026-12-01T00:01'),F_START=START,END=tk('2026-12-03T00:00');\n"
 "if(Date.now()>=END){['uaeBg','uaeSky','uaeSadu','uaeEm','uaeDunes','uaeRibbon','uaeFx','uaeSplash','uaeLab','uaeCamel','uaeDallah','uaeFlagTpl'].forEach(function(id){var e=document.getElementById(id);if(e)e.remove();});[].slice.call(document.querySelectorAll('.uae-smoke')).forEach(function(e){e.remove();});return;}")
JS = sub(JS, "var b=document.body,want=on();",
 "var b=document.body,want=on();\n  if(!want&&window.__uaeWas){location.reload();return;}\n  if(want)window.__uaeWas=1;")
HTML = HTML.replace('__SKY__', '<div id="uaeSky" aria-hidden="true">' + uae_sky.SVG + '</div>')
out = src.replace('</head>', CSS + '</head>', 1)
out = out.replace('</body>', '<template id="uaeFlagTpl">' + FLAG + '</template>' + HTML + JS + '</body>', 1)
(root / 'index.html').write_text(out, encoding='utf-8')
print('index.html', len(src), '->', len(out))
