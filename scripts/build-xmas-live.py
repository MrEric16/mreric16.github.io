#!/usr/bin/env python3
"""Ships the Christmas theme to the real index.html, built from exactly the same CSS/scene/markup/JS strings as the lab
(scripts/build-xmas-lab.py); only the lab simulator is left out. Default for everyone from 3 Dec 2026 00:00 Tashkent time until
the end of 3 Jan 2027, selectable/deselectable in the theme picker (key xmasChoice); after the end it removes its own elements.
Every insertion is wrapped in <!--XMAS-...--> markers and every picker edit is a reversible string swap, so
`python3 scripts/build-xmas-live.py --remove` restores index.html byte-for-byte (tested). Idempotent: refuses to inject twice."""
import importlib.util, pathlib, re, sys
root = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('xmaslab', root / 'scripts' / 'build-xmas-lab.py')
lab = importlib.util.module_from_spec(spec); spec.loader.exec_module(lab)
sub = lab.sub

# ---- picker edits (reversible): applied on top of the live UAE picker code, tolerant of it being gone
PAIRS = [
    ("const available = (typeof window.__uaeChoose === 'function') ? [{ key:'uae', label:'UAE', c1:'#00732F', c2:'#FF0000' }].concat(THEME_SWATCHES) : THEME_SWATCHES;",
     "let available = (typeof window.__uaeChoose === 'function') ? [{ key:'uae', label:'UAE', c1:'#00732F', c2:'#FF0000' }].concat(THEME_SWATCHES) : THEME_SWATCHES;\n"
     "    /*XMAS*/ if(window.__xmasIn && window.__xmasIn()) available = [{ key:'xmas', label:'Christmas', c1:'#B3001B', c2:'#0B6B2F' }].concat(available);"),
    ("if(k === 'uae'){ if(window.__uaeChoose) window.__uaeChoose(true); }",
     "if(k === 'xmas'){ if(window.__xmasChoose) window.__xmasChoose(true); }\n        else if(k === 'uae'){ if(window.__uaeChoose) window.__uaeChoose(true); }"),
    ("else { if(window.__uaeChoose) window.__uaeChoose(false); applyThemeWithFade(k); }",
     "else { if(window.__xmasChoose) window.__xmasChoose(false); if(window.__uaeChoose) window.__uaeChoose(false); applyThemeWithFade(k); }"),
    ("const currentKey = (window.__uaeOn && window.__uaeOn()) ? 'uae' :",
     "const currentKey = (window.__xmasOn && window.__xmasOn()) ? 'xmas' : (window.__uaeOn && window.__uaeOn()) ? 'uae' :"),
]
MARK = [('CSS', '<!--XMAS-CSS-START-->', '<!--XMAS-CSS-END-->'), ('SCENE', '<!--XMAS-SCENE-START-->', '<!--XMAS-SCENE-END-->'),
        ('HTML', '<!--XMAS-HTML-START-->', '<!--XMAS-HTML-END-->'), ('JS', '<!--XMAS-JS-START-->', '<!--XMAS-JS-END-->')]


def live_parts():
    css, scene, html, js = lab.CSS, lab.SCENE, lab.HTML, lab.JS
    # CSS: drop the lab simulator rules
    i = css.index('/* ===== lab simulator'); j = css.index('</style>')
    css = css[:i] + css[j:]
    # HTML: drop the lab panel (the last element of the lab markup)
    i = html.index('<div id="xmLab">')
    html = html[:i]
    # JS
    js = sub(js, "var KEY='xmasChoiceLab';", "var KEY='xmasChoice';")
    js = sub(js, "var START=tk('2026-12-01T00:00'),END=tk('2027-01-04T00:00');",
             "var START=tk('2026-12-03T00:00'),END=tk('2027-01-04T00:00');\n"
             "if(Date.now()>=END){['xmScene','xmStrip','xmFly','xmBg','xmSnow','xmGlobe'].forEach(function(id){var e=document.getElementById(id);if(e)e.remove();});return;}")
    a = js.index("  var p=document.getElementById('xmPill')"); b = js.index("  kick();\n}", a)
    js = js[:a] + js[b:]
    a = js.index('/* lab controls */'); b = js.index('/* the moment 25 Dec')
    js = js[:a] + js[b:]
    for bad in ('xmPill', 'xmPick', 'xmSim', 'xmBurst', 'xmLab', 'xmasChoiceLab'):
        assert bad not in js + css + html, bad
    return css, scene, html, js


def inject(src):
    if 'XMAS-JS-START' in src:
        sys.exit('already injected')
    css, scene, html, js = live_parts()
    m = {k: (a, b) for k, a, b in MARK}
    out = src
    for old, new in PAIRS:
        assert out.count(old) == 1, old[:70]
        out = out.replace(old, new, 1)
    out = sub(out, '</head>', m['CSS'][0] + css + m['CSS'][1] + '</head>')
    out = sub(out, '<header>\n  <div class="aurora-layer"', '<header>\n' + m['SCENE'][0] + scene + m['SCENE'][1] + '\n  <div class="aurora-layer"')
    assert out.count('</header>') == 1
    out = sub(out, '</header>', '</header>\n' + m['HTML'][0] + html + m['HTML'][1])
    out = sub(out, '</body>', m['JS'][0] + js + m['JS'][1] + '</body>')
    return out


def remove(src):
    out = src
    for k, a, b in MARK:
        i = out.index(a); j = out.index(b) + len(b)
        pre = {'CSS': '', 'SCENE': '', 'HTML': '\n', 'JS': ''}[k]
        if pre:
            assert out[i - 1] == pre
            i -= 1
        out = out[:i] + out[j:]
        if k == 'SCENE':
            out = sub(out, '<header>\n\n  <div class="aurora-layer"', '<header>\n  <div class="aurora-layer"')
    for old, new in PAIRS:
        assert out.count(new) == 1, new[:70]
        out = out.replace(new, old, 1)
    return out


if __name__ == '__main__':
    f = root / 'index.html'
    src = f.read_text(encoding='utf-8')
    if '--remove' in sys.argv:
        f.write_text(remove(src), encoding='utf-8'); print('removed')
    else:
        out = inject(src)
        assert remove(out) == src, 'round-trip failed'
        f.write_text(out, encoding='utf-8'); print('index.html', len(src), '->', len(out))
