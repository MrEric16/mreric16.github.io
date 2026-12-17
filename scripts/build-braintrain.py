#!/usr/bin/env python3
"""Builds Brain Train: an isolated copy of the Study section (braintrain.html + bt-*.html) with nothing from the main app in it.
- sub-pages are copied from the standalone pages with shared scripts/themes/presence stripped and every link rewritten to bt-*;
- the hub, Word Match games, Irregular Verbs and Mock Timer are assembled from code extracted (by dependency closure) from index.html.
Run: NODE_PATH=<dir with acorn acorn-walk postcss> python3 scripts/build-braintrain.py"""
import re, os, subprocess, sys, json, shutil
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R)
SD = os.path.join(R, 'scripts', 'braintrain')
TMP = os.environ.get('SD_TMP', '/tmp/sd-build'); os.makedirs(TMP, exist_ok=True)
PAGES = ['grammar','telling-time','vocabulary','book','collocations','wordforms','reading','listening','speaking','languages','writing-hub','writing','writing-band9','writing-models','amendments','connections','spellingbee','globe']
GAME_PAGES = ['connections','spellingbee','globe']
OUT = os.environ.get('BT_OUT', '/tmp/bt-build/site'); os.makedirs(OUT, exist_ok=True)
def out_name(n): return 'bt-%s.html' % n

# ---------------------------------------------------------------- helpers
def strip_css(css):
    r = subprocess.run(['node', os.path.join(SD, 'csstrip.js')], input=css, capture_output=True, text=True)
    if r.returncode: sys.exit('csstrip failed: ' + r.stderr[-400:])
    return r.stdout
def neutral(s):
    for a, b in (('LoungeAmend', 'DeskAmend'), ('LoungeXP', 'DeskXP'), ('LoungeSync', 'DeskSync'), ('LoungeUI', 'DeskUI'), ('LoungeCore', 'DeskCore')):
        s = s.replace(a, b)
    return s.replace('Mr Eric\u2019s Lounge', 'Brain Train').replace("Mr Eric's Lounge", 'Brain Train')
# ---------------------------------------------------------------- sub-pages
def rewrite_links(s):
    s = s.replace('index.html#geography-hub/study', 'braintrain.html#study').replace('index.html#geography-hub', 'braintrain.html#play')
    s = re.sub(r'index\.html#', 'braintrain.html#', s)
    s = re.sub(r'(?<![\w.-])index\.html', 'braintrain.html', s)
    for n in PAGES:
        s = re.sub(r'(?<![\w.-])%s\.html' % re.escape(n), out_name(n), s)
    return s

def build_page(n):
    s = open(n + '.html', encoding='utf-8').read()
    # shared scripts / presence / theme block / theme css / icon
    for tag in ['backnav.js', 'lounge-core.js', 'me-theme.js', 'contrast-guard.js']:
        s = re.sub(r'<script[^>]*src="%s"[^>]*></script>\s*' % re.escape(tag), '', s)
    s = re.sub(r'<script[^>]*src="navbar.js"[^>]*></script>', '<script src="bt-core.js"></script>\n<script src="bt-nav.js"></script>', s)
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
    s = s.replace("| Mr Eric's Lounge", '| Brain Train').replace("\\u2014 Mr Eric's Lounge", '\\u2014 Brain Train').replace("Back to the Lounge", "Back to Study")
    if n not in GAME_PAGES: s = s.replace('Back to Train Your Brain', 'Back to Study')
    if n == 'book':
        # the book's own back arrow and any other "home" link
        pass
    open(os.path.join(OUT, out_name(n)), 'w', encoding='utf-8').write(s)

for n in PAGES: build_page(n)
open(os.path.join(OUT, 'bt-core.js'), 'w').write(neutral(open(os.path.join(SD, 'bt-core.js')).read()))
shutil.copy2(os.path.join(SD, 'bt-nav.js'), os.path.join(OUT, 'bt-nav.js'))

# ---------------------------------------------------------------- hub + games + timer
idx_src = open('index.html', encoding='utf-8').read()
rr0 = idx_src.index('function renderRoute'); rr = idx_src[rr0:rr0 + 120000]
rr = rr[:rr.index('navExtras(app, parts);')]
# Games kept (all single-player / pass-the-phone). Multiplayer ones (challenge over presence) are simply not routed here.
GAME_ROUTES = ['flag-game','capital-game','wordle-game','anagram-game','odd-one-out-game','idiom-match-game','antonym-match-game','synonym-match-game',
  'battleship-game','currency-game','language-game','phrase-lang-game','nerdle-game','memory-game','silhouette-game','mastermind-game','lightsout-game',
  'hanoi-game','2048-game','tetris-game','minesweeper-game','sudoku-game','hangman-game','higher-lower-game','true-false-game','xword-game','durak-game',
  'solitaire-game','alias-game']
# route -> view call, copied from the main router
VIEWS = {}
for r in GAME_ROUTES:
    m = re.search(r"parts\[0\] === '%s'\)\{\s*html = (view\w+\([^;]*\));" % re.escape(r), rr)
    assert m, r
    VIEWS[r] = m.group(1)
# one-line save / wire / leave statements for those routes, copied verbatim
def balanced(l): return l.count('{') == l.count('}')
post = []
names = set(GAME_ROUTES) | {'arcade'}
for l in rr.split('\n'):
    t = l.strip()
    if not t.startswith('if(parts[0] ') or not balanced(t) or not t.endswith('}'): continue
    q = set(re.findall(r"'([\w-]+)'", t.split('{')[0]))
    if q & names and not re.search(r'mind-temple|premium|photo', t): post.append(t)
# tetris leave block (multi-line) and the bt-* two-player boards
i = rr.index("if(parts[0] !== 'tetris-game' && tetrisState){"); j = rr.index('\n  }\n', i) + 4
post.append(rr[i:j].strip())
POST_JS = '\n'.join(post)
open(os.path.join(TMP, 'post.js'), 'w').write(POST_JS)
VIEWS_JS = 'var GAME_VIEWS = {\n' + ',\n'.join("  '%s': function(parts){ return %s; }" % (k, v) for k, v in VIEWS.items()) + '\n};'
VIEWS_JS = VIEWS_JS.replace("viewArcade(parts[1])", "viewArcade(parts[1])")

ROOTS = ['viewSynMatchGame','viewAntMatchGame','viewIdiomMatchGame','viewIrregularVerbsHub','viewIrregularVerbsTable','viewIrregularVerbsPractice',
         'wireIrregularVerbsPractice','wireIrregularVerbsSearch','TOOL_MOUNT:mock-timer','btLeave','btSaveState','btLoadState','btClearState','icon','escapeHtml',
         'sportsTileHtml','GEO_CAT_FAC','viewArcade','wireArcade','viewBtGame','wireBtGame','viewBtModeChoice','viewBtCheckersVariantChoice','btGameQuit','chessQuit',
         'mtActiveEmbeddedCleanup','toolCleanup','btGameMode','btCheckersKamikaze']
for g in ('idiomMatch','antMatch','synMatch'):
    ROOTS += [g + x for x in ('Quit','Start','Answer','FinishGame','Exit')]
ROOTS += re.findall(r'[A-Za-z_]\w*', ' '.join(VIEWS.values()) + ' ' + POST_JS)
# keyboard / visibility listeners that belong to the kept games
ROOTS += ['@:if(!hangmanState || hangmanState.won','@:if(!nerdleState || nerdleState.gameOver','@:if(!wordleState || wordleState.gameOver',
          "@:document.addEventListener('keydown', tetrisKeyDown)","@:document.addEventListener('keyup', tetrisKeyUp)",
          "@:tetrisState && !tetrisState.over && !tetrisState.paused && document.qu",'@:if(!solitaireState || solitaireState.over)',
          "@:window.addEventListener('pagehide', () => { if(solitaireState"]
# no analytics, no XP, no leaderboards, no embedded game other than the four board games
OVR = {'logEvent': 'function logEvent(){}',
       'MT_EMBEDDED_GAMES': "const MT_EMBEDDED_GAMES = { checkers: { title: 'Checkers (vs computer)', mount: mtMountCheckersGame }, chess: { title: 'Chess (vs computer)', mount: mtMountChessGame }, connect4: { title: 'Connect Four (vs computer)', mount: mtMountConnectFourGame }, corners: { title: 'Corners (vs computer)', mount: mtMountCornersGame } };"}
json.dump(OVR, open(os.path.join(TMP, 'ovr.json'), 'w'))
# delegated click branches: keep only the ones the kept views use (fixed point), never the multiplayer / challenge ones
subprocess.run(['node', os.path.join(SD, 'handlers.js'), 'index.html', os.path.join(TMP, 'handlers.json')], check=True)
H = json.load(open(os.path.join(TMP, 'handlers.json')))
DENY = {'accept-challenge','accept-rematch','cancel-sent-challenge','close-challenge-overlay','close-game-chat-picker','close-game-popup','close-game-popup-dismiss-toast',
        'close-solo-video','open-ask-question','open-game-chat','reject-challenge','request-rematch','send-challenge','send-game-chat','ttt-exit','ttt-move','tug-exit','tug-pull',
        'battleship-exit','battleship-fire','chess-exit','chess-tap','ck-exit','ck-tap','c4-exit','c4-drop','corners-exit','corners-tap','cancel-exit-game','confirm-exit-game','clear-saved'}
ext = os.path.join(TMP, 'extracted.js')
def extract(roots):
    env = dict(os.environ, OVERRIDES=os.path.join(TMP, 'ovr.json'))
    subprocess.run(['node', os.path.join(SD, 'extract.js'), 'index.html', ext] + roots, check=True, env=env)
    return open(ext, encoding='utf-8').read()
used = set(); code = ''
for _ in range(8):
    blocks = [H[a] for a in sorted(used)]
    handler_js = "document.addEventListener('click', (e) => {\n" + '\n'.join(blocks) + '\n});' if blocks else ''
    code = extract(ROOTS + re.findall(r'[A-Za-z_]\w*', handler_js))
    # inline handlers named in the extracted views must exist too
    names = set(re.findall(r'on(?:click|input|change|keydown|keyup|submit)=\\?["\']([A-Za-z_]\w*)\(', code))
    ROOTS += [x for x in names if x not in ROOTS]
    acts = {a for a in re.findall(r'data-action="([\w-]+)"', code + handler_js) if a in H and a not in DENY}
    if acts <= used and not [x for x in names if not re.search(r'(function\s+%s\b|(?:var|let|const)\s+%s\b)' % (x, x), code)]: break
    used |= acts
print('actions:', len(used))
code = code + '\n' + subprocess.run(['node', os.path.join(SD, 'stripcomments.js')], input=handler_js, capture_output=True, text=True, check=True).stdout
code = neutral(code).replace('href="#" data-mt-exit>\u2190 Back to Brain Train', 'href="#play">\u2190 Back to Train Your Brain').replace('#geography-hub/study', '#study').replace('#geography-hub', '#play')
open(os.path.join(TMP, 'extracted2.js'), 'w').write(code)


# Play tiles: same entries, categories and order as the main app's Train Your Brain (Play side), minus OpenGuessr (external site) and Whiteboard (teacher tool, not a game)
ts = idx_src[idx_src.index('const GEOGRAPHY_HUB_TILES = ['):]; ts = ts[:ts.index('].filter(Boolean)')]
ent = {}
for m in re.finditer(r'\{\s*name:\s*"([^"]+)",[^}]*?emoji:\s*icon\(\'(\w+)\'\),\s*url:\s*"([^"]+)"([^}]*)\}', ts):
    ent[m.group(3)] = dict(name=m.group(1), icon=m.group(2), url=m.group(3), hide='hide: true' in m.group(4))
cats_src = idx_src[idx_src.index('const GEO_HUB_CATS = {'):]; cats_src = cats_src[:cats_src.index('\n};')]
PLAY = []
for cat in ('word', 'geo', 'puzzle', 'board', 'card'):
    arr = re.search(r'\b%s:\s*\[(.*?)\]' % cat, cats_src, re.S).group(1)
    for key in re.findall(r"'([^']+)'", arr):
        if key == 'OpenGuessr' or key not in ent or ent[key]['hide']: continue
        PLAY.append(dict(n=ent[key]['name'], i=ent[key]['icon'], u=key, c=cat))
print('play tiles:', len(PLAY), [t['n'] for t in PLAY])

HUB_JS = open(os.path.join(SD, 'hub.js'), encoding='utf-8').read()
HUB_JS = HUB_JS.replace('/*PLAY_TILES*/[]', json.dumps(PLAY)).replace('/*POST_JS*/', POST_JS)
HUB_JS = neutral(rewrite_links(HUB_JS))
body_js = code + '\n' + VIEWS_JS + '\n' + HUB_JS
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
        '<meta name="robots" content="noindex, nofollow">\n<title>Brain Train</title>\n<meta name="theme-color" content="#3D2A22">\n'
        '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Baloo+2:wght@700&family=Nunito:wght@400;600;700;800&display=swap" media="print" onload="this.media=\'all\'">\n'
        '<noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Baloo+2:wght@700&family=Nunito:wght@400;600;700;800&display=swap"></noscript>\n')
page = (head + '<style>\n' + filtered + '\n</style>\n<style>\n' + chassis + '\n</style>\n</head>\n<body>\n'
        '<script src="bt-core.js"></script>\n<div class="wrap" id="app"><div class="empty-card">Loading…</div></div>\n<script>\n' + body_js + '\n</script>\n</body>\n</html>\n')
open(os.path.join(OUT, 'braintrain.html'), 'w', encoding='utf-8').write(page)
print('built', OUT, len(page), 'bytes;', len(PAGES), 'sub-pages')
