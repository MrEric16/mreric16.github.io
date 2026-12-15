#!/usr/bin/env python3
"""Builds telling-time.html (Telling the time test page) from grammar.html's head/theme code plus scripts/time-lab/*."""
import pathlib
root = pathlib.Path(__file__).resolve().parent.parent
src = (root / 'grammar.html').read_text(encoding='utf-8').split('\n')
d = root / 'scripts' / 'time-lab'
hi = next(i for i, l in enumerate(src) if l == '</script>' and i > 150)
head = src[:hi + 1]   # up to and including the theme script's </script>
txt = '\n'.join(head)
assert txt.rstrip().endswith('</script>')
txt = txt.replace('<title>Grammar Practice | Mr Eric\'s Lounge</title>', '<title>Telling the time | Mr Eric\'s Lounge</title>', 1)
txt = txt.replace('</style>', (d / 'lab.css').read_text(encoding='utf-8') + '\n</style>', 1)
js = '\n'.join((d / f).read_text(encoding='utf-8') for f in ('guard.js', 'engine.js', 'gen.js', 'app.js', 'games.js'))
out = txt + '\n<div class="wrap" id="app"><div class="empty-card">Loading…</div></div>\n<noscript><div class="wrap"><div class="empty-card">This page needs JavaScript.</div></div></noscript>\n<script>\n(function(){\n' + js + '\n})();\n</script>\n</body>\n</html>\n'
(root / 'telling-time.html').write_text(out, encoding='utf-8')
print('telling-time.html', len(out))
