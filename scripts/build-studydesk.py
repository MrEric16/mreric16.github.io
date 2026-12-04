#!/usr/bin/env python3
"""Builds StudyDesk: an isolated copy of the Study section (studydesk.html + sd-*.html) with nothing from the main app in it.
- sub-pages are copied from the standalone pages with shared scripts/themes/presence stripped and every link rewritten to sd-*;
- the hub, Word Match games, Irregular Verbs and Mock Timer are assembled from code extracted (by dependency closure) from index.html.
Run: NODE_PATH=<dir with acorn acorn-walk postcss> python3 scripts/build-studydesk.py"""
import re, os, subprocess, sys, json
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R)
SD = os.path.join(R, 'scripts', 'studydesk')
TMP = os.environ.get('SD_TMP', '/tmp/sd-build'); os.makedirs(TMP, exist_ok=True)
PAGES = ['grammar','vocabulary','book','collocations','wordforms','reading','listening','speaking','languages','writing-hub','writing','writing-band9','writing-models','amendments']
def out_name(n): return 'sd-%s.html' % n

# ---------------------------------------------------------------- helpers
def strip_css(css):
    return subprocess.run(['node', os.path.join(SD, 'csstrip.js')], input=css, capture_output=True, text=True, check=True).stdout
def neutral(s):
    for a, b in (('LoungeAmend', 'DeskAmend'), ('LoungeXP', 'DeskXP'), ('LoungeSync', 'DeskSync'), ('LoungeUI', 'DeskUI'), ('LoungeCore', 'DeskCore')):
        s = s.replace(a, b)
    return s.replace('Mr Eric\u2019s Lounge', 'StudyDesk').replace("Mr Eric's Lounge", 'StudyDesk')
# ---------------------------------------------------------------- sub-pages
def rewrite_links(s):
    s = s.replace('index.html#geography-hub/study', 'studydesk.html#study')
    s = re.sub(r'index\.html#', 'studydesk.html#', s)
    s = re.sub(r'(?<![\w.-])index\.html', 'studydesk.html', s)
    for n in PAGES:
        s = re.sub(r'(?<![\w.-])%s\.html' % re.escape(n), out_name(n), s)
    return s

def build_page(n):
    s = open(n + '.html', encoding='utf-8').read()
    # shared scripts / presence / theme block / theme css / icon
    for tag in ['backnav.js', 'lounge-core.js', 'me-theme.js', 'contrast-guard.js']:
        s = re.sub(r'<script[^>]*src="%s"[^>]*></script>\s*' % re.escape(tag), '', s)
    s = re.sub(r'<script[^>]*src="navbar.js"[^>]*></script>', '<script src="sd-core.js"></script>\n<script src="sd-nav.js"></script>', s)
    s = re.sub(r'<script[^>]*src="presence.js"[^>]*></script>\s*', '', s)
    i = s.find('// Applies whatever theme/dark-mode')
    if i >= 0:
        a = s.rfind('<script>', 0, i); b = s.find('</script>', i) + len('</script>')
        s = s[:a] + s[b:]
    s = re.sub(r'<link[^>]*href="theme-pages.css"[^>]*>\s*', '', s)
    s = re.sub(r'<link[^>]*rel="apple-touch-icon"[^>]*>\s*', '', s)
    # book.html loaded neither core nor lounge-core; harmless either way
    if n == 'languages':
        old = " + (L.id === 'fr' ? tile('safina.html', 'Safina', 'C1') : '')"
        assert old in s, 'safina tile not found'
        s = s.replace(old, '')
    s = re.sub(r'(<style[^>]*>)(.*?)(</style>)', lambda m: m.group(1) + strip_css(m.group(2)) + m.group(3), s, flags=re.S)
    s = neutral(rewrite_links(s))
    s = s.replace("| Mr Eric's Lounge", '| StudyDesk').replace("\\u2014 Mr Eric's Lounge", '\\u2014 StudyDesk').replace("Back to the Lounge", "Back to Study")
    s = s.replace('Back to Train Your Brain', 'Back to Study')
    if n == 'book':
        # the book's own back arrow and any other "home" link
        pass
    open(out_name(n), 'w', encoding='utf-8').write(s)

for n in PAGES: build_page(n)
c = neutral(open('sd-core.js').read()); open('sd-core.js', 'w').write(c)

# ---------------------------------------------------------------- hub + games + timer
ROOTS = ['viewSynMatchGame','viewAntMatchGame','viewIdiomMatchGame','viewIrregularVerbsHub','viewIrregularVerbsTable','viewIrregularVerbsPractice',
         'wireIrregularVerbsPractice','wireIrregularVerbsSearch','TOOL_MOUNT:mock-timer','btLeave','btSaveState','btLoadState','btClearState','icon','escapeHtml']
for g in ('idiomMatch','antMatch','synMatch'):
    ROOTS += [g + x for x in ('Quit','Start','Answer','FinishGame','Exit')]
ext = os.path.join(TMP, 'extracted.js')
def extract(roots):
    subprocess.run(['node', os.path.join(SD, 'extract.js'), 'index.html', ext] + roots, check=True)
    return open(ext, encoding='utf-8').read()
code = extract(ROOTS)
# inline handlers named in the extracted views must exist too
for _ in range(3):
    names = set(re.findall(r'on(?:click|input|change|keydown|keyup|submit)=\\?["\']([A-Za-z_]\w*)\(', code))
    missing = [x for x in names if not re.search(r'(function\s+%s\b|(?:var|let|const)\s+%s\b)' % (x, x), code)]
    if not missing: break
    ROOTS += missing; code = extract(ROOTS)
code = neutral(code).replace('#geography-hub/study', '#study').replace('Back to Train Your Brain', 'Back to Study')
open(os.path.join(TMP, 'extracted2.js'), 'w').write(code)

HUB_JS = open(os.path.join(SD, 'hub.js'), encoding='utf-8').read()
HUB_JS = neutral(rewrite_links(HUB_JS))
body_js = code + '\n' + HUB_JS
tok = os.path.join(TMP, 'tokens.txt'); open(tok, 'w').write(body_js + ' tool')

# CSS: base chassis of a standalone page + the game/tool rules from the main stylesheet (filtered to what this page uses)
wh = open('writing-hub.html', encoding='utf-8').read()
chassis = strip_css('\n'.join(re.findall(r'<style>(.*?)</style>', wh, re.S)))
idx = open('index.html', encoding='utf-8').read()
blocks = re.findall(r'<style[^>]*>(.*?)</style>', idx, re.S)
main_css = blocks[0] + '\n' + blocks[1]          # base + tools; theme blocks (UAE, Christmas) never read
open(os.path.join(TMP, 'main.css'), 'w').write(main_css)
subprocess.run(['node', os.path.join(SD, 'cssfilter.js'), os.path.join(TMP, 'main.css'), tok, os.path.join(TMP, 'filtered.css')], check=True)
filtered = open(os.path.join(TMP, 'filtered.css'), encoding='utf-8').read()

# CSS variables the kept rules/JS use but the chassis does not define: copied from the main stylesheet's plain :root block
def root_vars(css):
    d = {}
    for m in re.finditer(r'(?m)^\s*:root\s*\{(.*?)\}', css, re.S):
        for k, v in re.findall(r'(--[\w-]+)\s*:\s*([^;]+);', m.group(1)): d.setdefault(k, v.strip())
    return d
have = set(re.findall(r'(--[\w-]+)\s*:', chassis))
mainv = root_vars(blocks[0])
need, todo = {}, set(re.findall(r'var\((--[\w-]+)', filtered + body_js))
while todo:
    k = todo.pop()
    if k in have or k in need or k not in mainv: continue
    need[k] = mainv[k]; todo |= set(re.findall(r'var\((--[\w-]+)', mainv[k]))
extra_vars = ':root{' + ';'.join('%s:%s' % kv for kv in sorted(need.items())) + '}\n'
print('extra css vars:', len(need))
filtered = extra_vars + filtered

head = ('<!DOCTYPE html>\n<html lang="en-GB">\n<head>\n<meta charset="UTF-8">\n<meta name="viewport" content="width=device-width, initial-scale=1.0">\n'
        '<meta name="robots" content="noindex, nofollow">\n<title>StudyDesk</title>\n<meta name="theme-color" content="#3D2A22">\n'
        '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Baloo+2:wght@700&family=Nunito:wght@400;600;700;800&display=swap" media="print" onload="this.media=\'all\'">\n'
        '<noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Baloo+2:wght@700&family=Nunito:wght@400;600;700;800&display=swap"></noscript>\n')
page = (head + '<style>\n' + filtered + '\n</style>\n<style>\n' + chassis + '\n</style>\n</head>\n<body>\n'
        '<script src="sd-core.js"></script>\n<div class="wrap" id="app"><div class="empty-card">Loading…</div></div>\n<script>\n' + body_js + '\n</script>\n</body>\n</html>\n')
open('studydesk.html', 'w', encoding='utf-8').write(page)
print('studydesk.html', len(page), 'bytes;', len(PAGES), 'sub-pages')
