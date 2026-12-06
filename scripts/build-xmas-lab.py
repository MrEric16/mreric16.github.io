#!/usr/bin/env python3
"""Builds xmas-lab.html: a copy of the real home page (index.html) with the Christmas theme injected and a
floating time simulator. index.html is never modified. Any live UAE block is stripped from the copy so the two
themes cannot fight in the lab. Artwork comes from scripts/xmas/art.py (Noto Emoji vectors + generated motifs);
standalone assets (bow, wrapping papers, wallpaper, pines) are written to /xmas/ and referenced by the CSS."""
import json, pathlib, re, sys

root = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root / 'scripts' / 'xmas'))
import art, art2, walls

WORDS = json.loads((root / 'scripts' / 'xmas' / 'words.json').read_text(encoding='utf-8'))['words']

# ------------------------------------------------------------------ standalone assets
ASSETS = {'brickwall.svg': art2.wall_tile, 'bow.svg': art.bow, 'forest.svg': art.forest, 'paper.svg': art.paper,
          'wrap1.svg': lambda: art.wrap(1), 'wrap2.svg': lambda: art.wrap(2), 'wrap3.svg': lambda: art.wrap(3), 'wrap4.svg': lambda: art.wrap(4)}


def write_assets():
    d = root / 'xmas'
    d.mkdir(exist_ok=True)
    for f in d.glob('_prev_*.svg'):
        f.unlink()
    import shutil
    [shutil.copy(str(root / 'scripts' / 'xmas' / n), str(d / n)) for n in ('vanfly.webp', 'vanflyL.webp')]
    (d / 'wall-aurora.svg').write_text(walls.aurora(), encoding='utf-8')
    (d / 'wall-garland.svg').write_text(walls.garland(), encoding='utf-8')
    for name, (fn, _, _) in walls.WALLS.items():
        (d / ('wall-%s.svg' % name)).write_text(fn(), encoding='utf-8')
    for name, fn in ASSETS.items():
        (d / name).write_text(fn(), encoding='utf-8')


MORSE = {'A': '.-', 'E': '.', 'I': '..', 'L': '.-..', 'O': '---', 'U': '..-', 'V': '...-', 'Y': '-.--'}


def morse_css(text='I LOVE YOU ALL', unit=0.24, pause=14):
    """Tree-star keyframes: ITU timing (dot 1, dash 3, gap 1, letter gap 3, word gap 7 units), then a long rest."""
    seq = []   # (is_on, units)
    for wi, word in enumerate(text.split(' ')):
        if wi:
            seq.append((False, 7))
        for li, ch in enumerate(word):
            if li:
                seq.append((False, 3))
            for si, sym in enumerate(MORSE[ch]):
                if si:
                    seq.append((False, 1))
                seq.append((True, 1 if sym == '.' else 3))
    seq.append((False, pause))
    total = sum(u for _, u in seq)
    t, kf = 0, []
    for on, u in seq:
        kf.append('%.3f%%{opacity:%s}' % (t / total * 100, '1' if on else '0'))
        t += u
    return total * unit, '@keyframes xmMorse{ ' + ' '.join(kf) + ' }'


# ------------------------------------------------------------------ CSS
T = ['.fac-tile', '.sport-hub-tile', '.random-tile', 'a[class$="-tile"]']


def G(suf=''):
    return ', '.join('body.theme-xmas ' + t + suf for t in T)


def N(n):
    return ', '.join('body.theme-xmas ' + t + ':nth-child(' + n + ')' for t in T)


RED = 'linear-gradient(135deg,#C2001E,#820013)'
GRN = 'linear-gradient(135deg,#0F7A3C,#07502A)'
LID = 'linear-gradient(180deg,rgba(255,255,255,.24) 0,rgba(255,255,255,.07) 13%,rgba(0,0,0,.34) 13.6%,rgba(0,0,0,0) 22%)'
SHEEN = 'linear-gradient(115deg,rgba(255,255,255,.13),rgba(255,255,255,0) 42%)'


def paper(n, base):
    return 'background:' + LID + ',' + SHEEN + ',url(xmas/wrap%d.svg) 0 0/112px 112px,' % n + base + ' !important;'


TILES = ('/* tiles = wrapped presents: lidded box, patterned paper, satin ribbon at the right with a bow, vertically centred */\n'
         + G() + '{ position:relative; overflow:hidden; border:2px solid #D4AF37 !important; border-radius:12px !important; padding-right:62px !important;'
         ' box-shadow:inset 0 1px 0 rgba(255,255,255,.3),inset 0 -16px 22px rgba(0,0,0,.32),0 4px 0 rgba(0,0,0,.5) !important; }\n'
         + N('5n+1') + '{ ' + paper(1, RED) + ' }\n' + N('5n+2') + '{ ' + paper(2, GRN) + ' }\n'
         + N('5n+3') + '{ ' + paper(3, RED) + ' }\n' + N('5n+4') + '{ ' + paper(4, GRN) + ' }\n' + N('5n') + '{ ' + paper(2, GRN) + ' }\n'
         + G('::before') + '{ content:""; position:absolute; top:0; bottom:0; right:26px; left:auto; width:10px; inset-inline-start:auto; pointer-events:none; z-index:0;'
         ' background:linear-gradient(90deg,#8F6410,#E7C458 20%,#FFF3B8 46%,#E7C458 72%,#8F6410); box-shadow:-1px 0 2px rgba(0,0,0,.35),1px 0 2px rgba(0,0,0,.35); }\n'
         + G('::after') + '{ content:""; position:absolute; right:7px; left:auto; top:50%; bottom:auto; width:48px; height:36px; margin:-18px 0 0 0; border:none; transform:none;'
         ' pointer-events:none; z-index:0; background:url(xmas/bow.svg) center/contain no-repeat; filter:drop-shadow(0 2px 2px rgba(0,0,0,.55)); }\n'
         + G(' > *') + '{ position:relative; z-index:1; }\n'
         + ', '.join('body.theme-xmas ' + t + ', body.theme-xmas ' + t + ' *' for t in T)
         + '{ color:#FFD863 !important; font-weight:800; text-shadow:0 0 3px #000,0 1px 2px #000,0 2px 6px rgba(0,0,0,.9); }\n\n')

CSS = r'''
<style id="xmas-css">
/* ===== Christmas theme: classic red, green and gold ===== */
body.theme-xmas{ background:linear-gradient(180deg,#0A2216,#0D3321 55%,#0A2216) fixed #0B2A1A !important; --xm-band:clamp(190px,min(38vh,58vw),380px); }
body.theme-xmas .aurora-layer, body.theme-xmas .flag-emblem{ display:none !important; }
body.theme-xmas header{ position:relative !important; overflow:hidden; background:linear-gradient(180deg,#6A0D1B,#450813) !important;
  border-bottom:4px solid #D4AF37 !important; box-shadow:none !important; }
body.theme-xmas header::before, body.theme-xmas header::after{ content:none !important; }
body.theme-xmas header > *:not(.xm-scene){ position:relative; z-index:1; }
body.theme-xmas h1.title, body.theme-xmas h1.title *{ background:none !important; letter-spacing:.02em; text-shadow:0 0 5px #000,0 0 10px rgba(0,0,0,.8),0 2px 3px #000; }
body.theme-xmas .subtitle{ color:#FFE9B8 !important; }
body.theme-xmas .board{ background:linear-gradient(180deg,#0F3A22,#082013) !important; border:2px solid #D4AF37 !important; box-shadow:0 0 0 3px #082013,0 0 0 5px rgba(241,215,122,.55) !important; }
body.theme-xmas .board *{ color:#FFF6DF !important; }

/* ===== background: five quiet layers, all static, all fluid (nothing is pinned to one spot) ===== */
#xmBg{ position:fixed; inset:0; z-index:-1; pointer-events:none; display:none; overflow:hidden; }
body.theme-xmas #xmBg{ display:block; }
#xmBg > div{ position:absolute; left:0; right:0; }
.xb-aurora{ top:0; height:70%; background:radial-gradient(70% 45% at 50% 0%,rgba(30,140,95,.20),transparent 75%),radial-gradient(55% 38% at 18% 6%,rgba(40,170,110,.18),transparent 72%),radial-gradient(50% 34% at 84% 4%,rgba(212,175,55,.11),transparent 72%); }
.xb-stars{ top:0; height:42%; background:__STARS__; -webkit-mask-image:linear-gradient(#000,transparent); mask-image:linear-gradient(#000,transparent); }
.xb-paper{ top:0; bottom:0; background:url(xmas/paper.svg) 0 0/420px 420px; }
.xb-bokeh{ top:0; bottom:0; background:__BOKEH__; }
.xb-hills{ bottom:40px; height:26vh; }
.xb-hills svg{ position:absolute; inset:0; width:100%; height:100%; display:block; }
.xb-forest{ bottom:76px; height:clamp(96px,17vh,190px); background:url(xmas/forest.svg) repeat-x left bottom/auto 100%; opacity:.95; }

/* ===== header scene: full-height fireplace and tree, big window, string lights ===== */
.xm-scene{ display:none; position:static; height:var(--xm-band); }
body.theme-xmas .xm-scene{ display:block; }
.xm-wall{ position:absolute; left:0; right:0; top:0; bottom:0; z-index:0; background:url(xmas/wall-night.svg) 0 0/auto calc(var(--xm-band) * .9) #0A1838; }  /* starry night wall, one static tile */
body.theme-xmas .subtitle{ text-shadow:0 0 4px #000,0 1px 3px #000,0 0 9px rgba(0,0,0,.8); }
.xm-floor{ position:absolute; left:0; right:0; z-index:0; top:calc(var(--xm-band) - 8px); height:8px; background:linear-gradient(#3A200F,#24120A); border-top:2px solid rgba(212,175,55,.65); }
.xm-scene svg{ position:absolute; z-index:0; display:block; }
.xm-fire{ left:1%; top:0; height:var(--xm-band); width:auto; max-width:30%; }
.xm-tree{ right:1%; top:0; height:var(--xm-band); width:auto; max-width:30%; }
.xm-win{ left:50%; transform:translateX(-50%); top:4px; height:calc(var(--xm-band) + 22px); width:auto; max-width:46%; cursor:pointer; -webkit-tap-highlight-color:transparent;
  -webkit-mask-image:linear-gradient(90deg,transparent,#000 8%,#000 92%,transparent); mask-image:linear-gradient(90deg,transparent,#000 8%,#000 92%,transparent); }
/* roomy screens (landscape tablets, laptops, boards): fireplace and tree run the full height of the header, leaving a clear centre column for window + title */
@media (min-width:1000px){
  .xm-fire, .xm-tree{ height:100%; max-width:min(25%,calc((100vw - 640px) / 2)); }
  .xm-floor{ top:auto; bottom:0; }
}
/* flames step on a shared 1/12 s beat (6, 9 and 10 steps) so the fire repaints 12 times a second at most, not every frame */
.xm-fire-live{ will-change:transform; }
.xm-flame path{ transform-box:fill-box; transform-origin:50% 100%; animation:xmFlame .75s steps(9) infinite alternate; }
.xm-flame path:nth-child(3n){animation-duration:.5s;animation-timing-function:steps(6)}
.xm-flame path:nth-child(3n+1){animation-duration:.833s;animation-timing-function:steps(10);animation-name:xmFlame2}
.xm-scene.xm-still, .xm-scene.xm-still *{ animation-play-state:paused !important; }
.xm-em{ animation:xmEm 2.4s steps(1) infinite; } .xm-em.e1{ animation-delay:-.6s; } .xm-em.e2{ animation-delay:-1.2s; } .xm-em.e3{ animation-delay:-1.8s; }
.xm-crk{ animation:xmEm 3.2s steps(1) infinite; } .xm-crk.c1{ animation-delay:-1s; } .xm-crk.c2{ animation-delay:-2s; }
@keyframes xmEm{ 0%{opacity:1} 30%{opacity:.55} 55%{opacity:.85} 80%{opacity:.5} }
.xm-boots{ transform:translateY(-60px); }
.xm-boots.go{ animation:xmBootsIn 4.2s ease-in-out 1 both; }
.xm-leg{ transform-box:fill-box; transform-origin:50% 0; }
.xm-boots.go .lg1{ animation:xmKick .5s steps(1) 7 both; } .xm-boots.go .lg2{ animation:xmKick .5s steps(1) 7 .25s both; }
@keyframes xmBootsIn{ 0%{transform:translateY(-60px)} 14%{transform:translateY(0)} 84%{transform:translateY(0)} 100%{transform:translateY(-60px)} }
@keyframes xmKick{ 0%{transform:rotate(-15deg)} 50%{transform:rotate(15deg)} }
@keyframes xmFlame{ 0%{transform:scale(.96,.88) skewX(3deg)} 100%{transform:scale(1.04,1.12) skewX(-3deg)} }
@keyframes xmFlame2{ 0%{transform:scale(1.03,1.1) skewX(-2deg)} 100%{transform:scale(.95,.86) skewX(2deg)} }
.xm-glow{ animation:xmGlow 1.6s steps(1) infinite; }
@keyframes xmGlow{ 0%{opacity:.8} 30%{opacity:1} 60%{opacity:.65} 80%{opacity:.95} }
.xm-stars circle{ animation:xmTw 3s steps(1) infinite; } .xm-stars circle:nth-child(2n){ animation-delay:-1s; } .xm-stars circle:nth-child(3n){ animation-delay:-2s; }
.xm-star{ animation:xmMorse __MORSET__s steps(1) infinite; }
__MORSEKF__
.xm-tree .l0{ animation:xmTw 2.4s steps(1) infinite; } .xm-tree .l1{ animation:xmTw 2.4s steps(1) -.8s infinite; } .xm-tree .l2{ animation:xmTw 2.4s steps(1) -1.6s infinite; }
.xm-fire .l0{ animation:xmTw 2.4s steps(1) infinite; } .xm-fire .l1{ animation:xmTw 2.4s steps(1) -.8s infinite; } .xm-fire .l2{ animation:xmTw 2.4s steps(1) -1.6s infinite; }
@keyframes xmTw{ 0%{opacity:1} 50%{opacity:.3} }
.xm-win .lw{ animation:xmTw 5s steps(1) infinite; } .xm-win .lw:nth-child(2n){ animation-delay:-2s; }

/* Santa's sleigh: crosses the whole page (fixed layer above content), then rests ~30 s. The layer is composited: only transforms animate. */
.xm-fly{ display:none; position:fixed; left:0; top:12vh; width:clamp(250px,36vw,440px); z-index:99991; pointer-events:none; will-change:transform; }
.xm-fly.go{ animation:xmFly 18s linear 0s 1 both; }
.xm-wfly{ display:none; }
.xm-wfly.go{ display:inline; animation:xmWf 9s linear 0s 1 both; }
.xm-wfly.go.l{ animation-name:xmWfL; }
@keyframes xmWf{ 0%{transform:translate(0,var(--wy,6px))} 100%{transform:translate(340px,calc(var(--wy,6px) - 20px))} }
@keyframes xmWfL{ 0%{transform:translate(330px,var(--wy,6px))} 100%{transform:translate(-10px,calc(var(--wy,6px) - 20px))} }
.xm-fly.go.l{ animation-name:xmFlyL; }
@keyframes xmFlyL{ 0%{transform:translateX(calc(100vw + 480px))} 100%{transform:translateX(-480px)} }
.xm-wfly svg.xv{ display:none; } .xm-flyb svg.xv{ display:none; }
.xm-fly[data-v=sr] .xv-sr, .xm-wfly[data-v=sr] .xv-sr{ display:block; }
.xm-fly[data-v=sl] .xv-sl, .xm-wfly[data-v=sl] .xv-sl{ display:block; }
.xm-fly[data-v=vr] .xv-vr, .xm-wfly[data-v=vr] .xv-vr{ display:block; }
.xm-fly[data-v=vl] .xv-vl, .xm-wfly[data-v=vl] .xv-vl{ display:block; }
body.theme-xmas .xm-fly.go{ display:block; }
.xm-flyb{ will-change:transform; animation:xmBob 2.4s ease-in-out infinite; }
.xm-flyb svg{ position:static; width:100%; height:auto; overflow:visible; }
@keyframes xmFly{ 0%{transform:translateX(-480px)} 100%{transform:translateX(calc(100vw + 480px))} }
@keyframes xmBob{ 0%,100%{transform:translateY(0) rotate(-1.5deg)} 50%{transform:translateY(-16px) rotate(1.5deg)} }

/* string lights along the top of the header */
.xm-lights{ position:absolute; left:0; right:0; top:0; height:30px; z-index:2; pointer-events:none; }
.xm-lights svg{ position:absolute; left:0; top:0; width:100%; height:100%; }
.xm-lights svg path{ stroke:#0C3B1D; stroke-width:1.4; fill:none; vector-effect:non-scaling-stroke; }
.xm-lights i{ position:absolute; width:8px; height:11px; margin-left:-4px; border-radius:50% 50% 50% 50%/45% 45% 55% 55%; background:currentColor; box-shadow:0 0 7px 1px currentColor; animation:xmTw 2.4s steps(1) infinite; }
.xm-lights i.c0{ color:#FF3B3B; } .xm-lights i.c1{ color:#FFD84A; } .xm-lights i.c2{ color:#3DDC6E; } .xm-lights i.c3{ color:#FFFFFF; }
.xm-lights i:nth-child(3n){ animation-delay:-.8s; } .xm-lights i:nth-child(3n+1){ animation-delay:-1.6s; }
/* only every other bulb and star twinkles: half the animations, still alive */
.xm-lights i:nth-child(2n+1){ animation:none; } .xm-stars circle:nth-child(2n+1){ animation:none; }
.xm-bub{ position:absolute; left:50%; top:calc(var(--xm-band) - 46px); transform:translate(-50%,6px); max-width:70%; padding:7px 12px; border-radius:12px; background:#FFF4D6; color:#3A1A0E;
  font:700 13px/1.3 system-ui,sans-serif; box-shadow:0 2px 0 rgba(0,0,0,.4); opacity:0; transition:opacity .25s,transform .25s; z-index:3; pointer-events:none; text-align:center; }
.xm-bub.show{ opacity:1; transform:translate(-50%,0); }

/* ribbon + word of the day + candy cane */
.xm-strip{ display:none; position:relative; z-index:2; padding:10px 12px 0; }
body.theme-xmas .xm-strip{ display:block; }
.xm-ribbon{ text-align:center; }
.xm-ribbon span{ display:inline-block; padding:6px 30px; color:#FFF6DF; font-weight:800; letter-spacing:.05em; font-size:15px;
  background:linear-gradient(180deg,#D4122E,#8F0A1F); box-shadow:0 2px 0 rgba(0,0,0,.4); border-top:2px solid #E8C25C; border-bottom:2px solid #E8C25C;
  clip-path:polygon(0 0,100% 0,calc(100% - 14px) 50%,100% 100%,0 100%,14px 50%); }
.xm-word{ max-width:720px; margin:10px auto 0; padding:9px 14px; border:2px solid #D4AF37; border-radius:12px; background:linear-gradient(135deg,#0F4A2A,#0A3320);
  color:#FFF6DF; box-shadow:0 3px 0 rgba(0,0,0,.4); font:14px/1.4 system-ui,sans-serif; }
.xm-word small{ display:block; font-size:10.5px; letter-spacing:.12em; text-transform:uppercase; color:#E8C25C; margin-bottom:2px; }
.xm-word b{ color:#F6D77A; font-size:17px; margin-right:6px; } .xm-word i{ opacity:.75; margin-right:6px; }
.xm-cane{ height:8px; margin:12px -12px 0; background:repeating-linear-gradient(135deg,#C8102E 0 9px,#fff 9px 18px); border-top:2px solid #D4AF37; border-bottom:2px solid #D4AF37; }

__TILES__
/* headings: gold with a candy-cane rule; lists: tree / star bullets */
body.theme-xmas .section-head h2{ color:#F6D77A !important; letter-spacing:.03em; }
body.theme-xmas .section-head{ position:relative; padding-bottom:16px; }
body.theme-xmas .section-head::after{ content:""; position:absolute; left:0; right:0; bottom:2px; height:6px; border-radius:3px; pointer-events:none;
  background:repeating-linear-gradient(135deg,#C8102E 0 8px,#fff 8px 16px); box-shadow:0 0 0 1px #D4AF37; }
body.theme-xmas #app ul:not([class]){ list-style:none; padding-left:4px; }
body.theme-xmas #app ul:not([class]) > li{ position:relative; padding-left:28px; }
body.theme-xmas #app ul:not([class]) > li::before{ content:"\1F384"; position:absolute; left:0; }
body.theme-xmas #app ul:not([class]) > li:nth-child(2n)::before{ content:"\2B50"; }

/* snow + snow globe */
#xmSnow{ position:fixed; left:0; top:0; width:100vw; height:100vh; z-index:99990; pointer-events:none; display:none; }
body.theme-xmas #xmSnow{ display:block; }
#xmGlobe{ touch-action:none; user-select:none; -webkit-user-select:none; position:fixed; left:8px; bottom:68px; z-index:99992; display:none; width:66px; height:78px; padding:0; border:0; background:none; cursor:grab; -webkit-tap-highlight-color:transparent; filter:drop-shadow(0 3px 4px rgba(0,0,0,.5)); }
#xmGlobe svg{ position:static; width:100%; height:100%; display:block; }
body.theme-xmas #xmGlobe{ display:block; }
#xmGlobe.drag{ cursor:grabbing; }
#xmGlobe.shake{ animation:xmShake .8s ease-in-out 1; }
#xmGlobe.shake .gfl{ transform-box:fill-box; transform-origin:50% 50%; animation:xmSwirl 1.6s ease-out 1; }
@keyframes xmShake{ 0%,100%{transform:rotate(0) translateY(0)} 12%{transform:rotate(-18deg) translateY(-6px)} 30%{transform:rotate(16deg) translateY(-3px)} 50%{transform:rotate(-11deg)} 70%{transform:rotate(7deg)} 85%{transform:rotate(-3deg)} }
@keyframes xmSwirl{ 0%{transform:rotate(0) scale(1.35);opacity:1} 100%{transform:rotate(260deg) scale(1);opacity:.85} }

/* ===== lab simulator (hidden in the live build) ===== */
#xmLab{ position:fixed; left:8px; bottom:156px; z-index:99999; font:13px/1.35 system-ui,sans-serif; color:#eee; }
#xmLab .pill{ padding:7px 12px; border-radius:99px; background:#111; border:2px solid #555; cursor:pointer; font-weight:700; color:#fff; }
#xmLab .pill.on{ background:#0E6B36; border-color:#F6D77A; }
#xmLab .panel{ display:none; margin-bottom:8px; width:min(300px,86vw); padding:10px; border-radius:12px; background:#111; border:2px solid #555; box-shadow:0 8px 24px rgba(0,0,0,.6); }
#xmLab.open .panel{ display:block; }
#xmLab select, #xmLab button.b{ width:100%; margin:4px 0; padding:8px; border-radius:8px; border:1px solid #666; background:#222; color:#fff; font:inherit; }
#xmLab .n{ color:#aaa; font-size:11.5px; margin-top:4px; }
</style>
'''


def uri(svg):
    return 'url("data:image/svg+xml;utf8,' + svg + '")'


STARS = uri("<svg xmlns='http://www.w3.org/2000/svg' width='160' height='160'><g fill='%23fff'><circle cx='14' cy='22' r='1' fill-opacity='.6'/><circle cx='70' cy='9' r='.8' fill-opacity='.5'/><circle cx='120' cy='40' r='1.1' fill-opacity='.6'/><circle cx='40' cy='88' r='.8' fill-opacity='.4'/><circle cx='98' cy='110' r='1' fill-opacity='.5'/><circle cx='148' cy='132' r='.8' fill-opacity='.4'/><circle cx='20' cy='140' r='.9' fill-opacity='.4'/></g></svg>")
BOK = [(12, 18, '255,70,70', .16, 7), (34, 10, '246,215,122', .14, 9), (58, 24, '60,200,120', .13, 8), (82, 12, '255,255,255', .10, 6), (92, 34, '255,70,70', .13, 9), (8, 46, '246,215,122', .12, 8),
       (28, 58, '60,200,120', .11, 10), (52, 50, '255,70,70', .10, 7), (74, 62, '246,215,122', .11, 9), (94, 70, '60,200,120', .11, 8), (16, 78, '255,70,70', .10, 9), (44, 74, '255,255,255', .08, 6),
       (68, 84, '60,200,120', .10, 8), (88, 88, '246,215,122', .10, 7)]
BOKEH = ', '.join('radial-gradient(circle %dvmin at %d%% %d%%,rgba(%s,%s),transparent 100%%)' % (r, x, y, c, a) for x, y, c, a, r in BOK)
_mt, _mk = morse_css()
CSS = CSS.replace('__MORSET__', '%.2f' % _mt).replace('__MORSEKF__', _mk).replace('__STARS__', STARS).replace('__BOKEH__', BOKEH).replace('__TILES__', TILES)

# ------------------------------------------------------------------ markup
SCENE = ('<div class="xm-scene" id="xmScene" aria-hidden="true"><div class="xm-wall"></div><div class="xm-floor"></div>'
         + art2.fireplace() + art.window() + art2.tree() + '<div class="xm-bub" id="xmBub"></div></div>')

BGHTML = ('<div id="xmBg" aria-hidden="true"><div class="xb-aurora"></div><div class="xb-stars"></div><div class="xb-paper"></div><div class="xb-bokeh"></div>'
          '<div class="xb-hills"><svg viewBox="0 0 100 30" preserveAspectRatio="none"><path d="M0 14C14 6 28 8 42 13S72 20 100 8V30H0Z" fill="#DCEBFF" fill-opacity=".07"/>'
          '<path d="M0 22C18 14 34 18 52 21S84 24 100 16V30H0Z" fill="#DCEBFF" fill-opacity=".10"/></svg></div><div class="xb-forest"></div></div>\n')

HTML = ('\n<div class="xm-strip" id="xmStrip"><div class="xm-ribbon"><span id="xmRib">…</span></div><div class="xm-word" id="xmWord"></div><div class="xm-cane"></div></div>\n'
        '<div class="xm-fly" id="xmFly" aria-hidden="true"><div class="xm-flyb">' + ''.join(art.sleigh('p%s_' % k, 'class="xv xv-%s"' % k, k[0] == 'v', k[1] == 'l') for k in ('sr', 'sl', 'vr', 'vl')) + '</div></div>\n'
        + BGHTML +
        '<canvas id="xmSnow"></canvas>\n'
        '<button id="xmGlobe" aria-label="Snow globe">' + art.globe() + '</button>\n'
        r'''<div id="xmLab">
  <div class="panel">
    <b>Christmas theme lab</b>
    <select id="xmSim">
      <option value="">Real time</option>
      <option value="2026-11-30T12:00">30 Nov (before window)</option>
      <option value="2026-12-01T00:00">1 Dec 00:00 (opens)</option>
      <option value="2026-12-12T12:00">12 Dec</option>
      <option value="2026-12-24T12:00">24 Dec (Christmas Eve)</option>
      <option value="2026-12-25T00:00">25 Dec 00:00</option>
      <option value="2026-12-28T12:00">28 Dec</option>
      <option value="2026-12-31T23:00">31 Dec 23:00</option>
      <option value="2027-01-01T09:00">1 Jan</option>
      <option value="2027-01-03T23:59">3 Jan 23:59 (last minute)</option>
      <option value="2027-01-04T00:00">4 Jan 00:00 (ended, theme gone)</option>
    </select>
    <button class="b" id="xmPick">Turn Christmas theme off</button>
    <button class="b" id="xmBurst">Snow burst</button>
    <div class="n">Lab copy of the home page. Default for everyone 1 Dec to the end of 3 Jan (Tashkent time); students can switch to another theme from the theme picker. Your normal theme is never changed.</div>
  </div>
  <div class="pill" id="xmPill">Xmas lab</div>
</div>
''')

JS = r'''
<script id="xmas-js">
(function(){
'use strict';
var KEY='xmasChoiceLab';
var OFF=5*3600e3;
function tk(s){var m=s.match(/(\d+)-(\d+)-(\d+)T(\d+):(\d+)/);return Date.UTC(+m[1],+m[2]-1,+m[3],+m[4],+m[5])-OFF;}
var START=tk('2026-12-01T00:00'),END=tk('2027-01-04T00:00');
var WORDS=__WORDS__;
var sim=null;
function now(){return sim!==null?sim:Date.now();}
function inWin(){var t=now();return t>=START&&t<END;}
function choice(){try{return localStorage.getItem(KEY);}catch(e){return null;}}
function on(){return inWin()&&choice()!=='other';}

var KILL=/(^|\s)(usertheme-[\w-]+|theme-nationalday)(?=\s|$)/g;
var guard=false,saved=new Map();
function enforce(){
  if(guard)return;guard=true;
  var b=document.body,want=on();
  if(!want&&window.__xmasWas){location.reload();return;}
  var was=!!window.__xmasLive;window.__xmasLive=!!want;
  if(want)window.__xmasWas=1;
  if(want&&!was){try{window.dispatchEvent(new Event('themechange'));}catch(e){}}
  b.classList.toggle('theme-xmas',want);
  if(want){
    var c=b.className.replace(KILL,' ').replace(/\s+/g,' ').trim();
    if(c!==b.className)b.className=c;
    b.classList.add('theme-xmas','dark-mode');
  }
  var t=document.querySelector('h1.title');
  if(t){
    var els=[t].concat([].slice.call(t.querySelectorAll('*')));
    els.forEach(function(e){
      if(e.classList.contains('tittle-cycle'))return;
      if(want){ if(!saved.has(e))saved.set(e,e.getAttribute('style')); e.style.setProperty('color','#FFE9B8','important'); e.style.setProperty('-webkit-text-fill-color','#FFE9B8','important'); }
      else if(saved.has(e)){ var v=saved.get(e); if(v===null)e.removeAttribute('style');else e.setAttribute('style',v); saved.delete(e); }
    });
  }
  guard=false;
}
setInterval(enforce,1500);

/* string lights: bulbs along 6 swags, positions in % so it needs no resize handling */
(function(){
  var sc=document.getElementById('xmScene');if(!sc)return;
  var box=document.createElement('div');box.id='xmLights';box.className='xm-lights';sc.appendChild(box);
  var S=6,d='M0 2',h='';
  for(var k=0;k<S;k++){var x0=100*k/S,xm=x0+100/S/2,x1=100*(k+1)/S;d+=' Q'+xm+' 13 '+x1+' 2';}
  h='<svg viewBox="0 0 100 14" preserveAspectRatio="none"><path d="'+d+'"/></svg>';
  var c=0,T=[.125,.375,.625,.875];
  for(var k2=0;k2<S;k2++)T.forEach(function(t){var x=100*(k2+t)/S,y=(2+22*t*(1-t))*2-3;h+='<i class="c'+(c++%4)+'" style="left:'+x.toFixed(2)+'%;top:'+y.toFixed(1)+'px"></i>';});
  box.innerHTML=h;
})();

/* day helpers (Tashkent) */
function ld(){var d=new Date(now()+OFF);return {y:d.getUTCFullYear(),m:d.getUTCMonth(),d:d.getUTCDate()};}
function daysTo(y,m,d){var a=ld();return Math.round((Date.UTC(y,m,d)-Date.UTC(a.y,a.m,a.d))/864e5);}
function ribbon(){
  var r=document.getElementById('xmRib');if(!r)return;var a=ld(),txt;
  if(a.m===11&&a.d<24){var n=daysTo(a.y,11,25);txt=n+' days to Christmas';}
  else if(a.m===11&&a.d===24)txt='Christmas Eve';
  else if(a.m===11&&a.d===25)txt='Merry Christmas!';
  else if(a.m===11&&a.d<31){var n2=daysTo(a.y+1,0,1);txt=n2+' days to New Year';}
  else if(a.m===11)txt="New Year's Eve";
  else txt='Happy New Year!';
  if(a.m===10)txt=daysTo(a.y,11,25)+' days to Christmas';
  r.textContent=txt;
}
var origSub=null;
function subtitle(){
  var el=document.getElementById('subtitleText');if(!el)return;
  var a=ld(),msg=!on()?null:(a.m===11&&a.d===25)?'Merry Christmas from Mr Eric':(a.m===0&&a.d===1)?'Happy New Year from Mr Eric':null;
  if(msg){if(origSub===null)origSub=el.textContent;el.textContent=msg;}
  else if(origSub!==null){el.textContent=origSub;origSub=null;}
}
function word(){
  var w=document.getElementById('xmWord');if(!w)return;
  var a=ld(),i=Math.round((Date.UTC(a.y,a.m,a.d)-Date.UTC(a.m===0?a.y-1:a.y,11,1))/864e5);
  i=((i%WORDS.length)+WORDS.length)%WORDS.length;var x=WORDS[i];
  var key=x[0]+i;if(w.getAttribute('data-k')===key)return;w.setAttribute('data-k',key);
  w.innerHTML='<small>Word of the day</small><b></b><i></i><span></span>';
  w.children[1].textContent=x[0];w.children[2].textContent=x[1];w.children[3].textContent=x[2];
}
function apply(){
  enforce();ribbon();subtitle();word();
  var p=document.getElementById('xmPill'),pk=document.getElementById('xmPick');
  p.className='pill'+(on()?' on':'');p.textContent=on()?'Xmas · on':(inWin()?'Xmas · off':'Xmas lab');
  pk.style.display=inWin()?'block':'none';pk.textContent=on()?'Turn Christmas theme off':'Turn Christmas theme on';
  kick();
}

/* snow: soft sprite flakes, 40 falling at 30 fps; sleeps after 60 s without a touch, wakes on any input.
   The snow globe adds fountains of flakes plus a short snowstorm; taps stack. */
var cv=document.getElementById('xmSnow'),cx=cv.getContext('2d'),W=0,H=0,fl=[],bs=[],raf=0,lastF=0,idleT=Date.now(),asleep=false,storm=0;
var reduce=false;try{reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;}catch(e){}
var spr=document.createElement('canvas');spr.width=spr.height=32;
(function(){var g=spr.getContext('2d'),r=g.createRadialGradient(16,16,0,16,16,16);r.addColorStop(0,'rgba(255,255,255,1)');r.addColorStop(.45,'rgba(255,255,255,.85)');r.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=r;g.fillRect(0,0,32,32);})();
function size(){W=cv.width=innerWidth;H=cv.height=innerHeight;}
function mk(top){return {x:Math.random()*W,y:top?-8:Math.random()*H,r:2.2+Math.random()*4.2,v:.35+Math.random()*.7,p:Math.random()*6.28,s:.4+Math.random()*.8};}
function seed(){fl=[];for(var i=0;i<40;i++)fl.push(mk(false));}
addEventListener('resize',function(){size();seed();});size();seed();
function frame(ts){
  raf=0;
  if(!on()||document.hidden||asleep)return;
  if(ts-lastF<33){raf=requestAnimationFrame(frame);return;}
  lastF=ts;cx.clearRect(0,0,W,H);cx.globalAlpha=.9;
  for(var i=0;i<fl.length;i++){var f=fl[i];f.y+=f.v;f.p+=.02*f.s;f.x+=Math.sin(f.p)*.5;if(f.y>H+6){f.y=-6;f.x=Math.random()*W;}
    cx.drawImage(spr,f.x-f.r,f.y-f.r,f.r*2,f.r*2);}
  if(Date.now()<storm&&bs.length<460){for(var k=0;k<4;k++)bs.push({x:Math.random()*W,y:-8,vx:(Math.random()-.5)*.8,vy:1.4+Math.random()*2.2,r:2+Math.random()*4,l:1,g:.0,d:.0032});}
  var live=[];
  for(var j=0;j<bs.length;j++){var p=bs[j];p.x+=p.vx;p.y+=p.vy;p.vy+=p.g;p.vx*=.992;p.l-=p.d;
    if(p.l>0&&p.y<H+10){live.push(p);cx.globalAlpha=Math.min(1,p.l*1.6)*.95;cx.drawImage(spr,p.x-p.r,p.y-p.r,p.r*2,p.r*2);}}
  bs=live;cx.globalAlpha=1;raf=requestAnimationFrame(frame);
}
function kick(){
  if(!on()){if(cx)cx.clearRect(0,0,W,H);return;}
  if(!raf&&!document.hidden&&!asleep&&!reduce)raf=requestAnimationFrame(frame);
}
function wake(){idleT=Date.now();if(asleep){asleep=false;}kick();}
['pointerdown','keydown','touchstart'].forEach(function(n){addEventListener(n,wake,true);});
addEventListener('scroll',wake,{capture:true,passive:true});
document.addEventListener('visibilitychange',kick);
setInterval(function(){if(!asleep&&Date.now()-idleT>60000)asleep=true;},5000);
/* a fountain of flakes from (x,y): up and out, then they drift down and fade */
function fountain(x,y,n,pw){
  size();
  for(var i=0;i<n&&bs.length<460;i++){var a=-Math.PI/2+(Math.random()-.5)*2.5,v=(.35+Math.random()*.65)*pw;
    bs.push({x:x+(Math.random()-.5)*14,y:y,vx:Math.cos(a)*v,vy:Math.sin(a)*v,r:1.8+Math.random()*4.6,l:1,g:.09,d:.0042+Math.random()*.003});}
  wake();
}
function burst(x,y,n){fountain(x,y,n,9);}

/* speech bubble + globe + window */
var BUB=document.getElementById('xmBub'),bt=0,li=0;
var LINES=['Ho ho ho!','Merry Christmas!','Have you done your homework?','Keep warm and keep learning.','Happy holidays!'];
function say(t){if(!BUB)return;BUB.textContent=t||LINES[(li=(li+1)%LINES.length)];BUB.classList.add('show');clearTimeout(bt);bt=setTimeout(function(){BUB.classList.remove('show');},2600);}
/* nothing animates while the scene is scrolled out of view */
var scn=document.getElementById('xmScene');
if(scn&&window.IntersectionObserver)new IntersectionObserver(function(en){scn.classList.toggle('xm-still',!en[en.length-1].isIntersecting);},{threshold:0}).observe(scn);
var wn=document.getElementById('xmWin');if(wn)wn.addEventListener('click',function(){say();});
/* mantle painting: a shuffled deck of cards - every superstar photo plus the Damas as ONE card - a new card every 15 s, random order, no repeats until the whole deck has been shown, never the same card twice in a row across a reshuffle. New superstars join automatically. */
(function(){var im=document.querySelector('#xmScene image[href="xmas/van.jpg"]');if(!im)return;
var VAN='xmas/van.jpg',deck=[],last='';
function list(){var L=[VAN];try{STUDENTS_OF_WEEK.forEach(function(x){if(x&&x.photoUrl)L.push(x.photoUrl);});}catch(e){}return L;}
function next(){var L=list();
 deck=deck.filter(function(u){return L.indexOf(u)>-1;});
 if(!deck.length){deck=L.slice();for(var i=deck.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1)),t=deck[i];deck[i]=deck[j];deck[j]=t;}
  if(deck.length>1&&deck[deck.length-1]===last){deck.unshift(deck.pop());}}
 last=deck.pop();return last;}
function show(src,fit){var pre=new Image();pre.onload=function(){im.style.transition='opacity .5s';im.style.opacity='0';setTimeout(function(){im.setAttribute('href',src);im.setAttribute('preserveAspectRatio',fit);im.style.opacity='1';},520);};pre.onerror=function(){};pre.src=src;}
setInterval(function(){if(document.hidden||(scn&&scn.classList.contains('xm-still')))return;
 var u=next();show(u,u===VAN?'xMidYMid slice':'xMidYMid meet');},15000);})();

var gl_de=0;
/* snow globe: drag it anywhere, fling it, it glides, bounces off the screen edges and stays where it lands */
(function(){
  var g=document.getElementById('xmGlobe'),d=null,hist=[],vx=0,vy=0,raf=0,moved=false;
  function put(x,y){var w=g.offsetWidth,h=g.offsetHeight,W=document.documentElement.clientWidth,H=window.innerHeight,hit=0;
    if(x<0){x=0;hit=1;}else if(x>W-w){x=W-w;hit=1;}
    if(y<0){y=0;hit=2;}else if(y>H-h){y=H-h;hit=2;}
    g.style.left=x+'px';g.style.top=y+'px';g.style.bottom='auto';g._x=x;g._y=y;return hit;}
  function glide(){var last=performance.now();
    (function step(t){var dt=Math.min(32,t-last);last=t;
      var hx=0,nx=g._x+vx*dt,ny=g._y+vy*dt,W=document.documentElement.clientWidth,H=window.innerHeight,w=g.offsetWidth,h=g.offsetHeight;
      if((nx<0&&vx<0)||(nx>W-w&&vx>0)){vx=-vx*.6;hx=1;}
      if((ny<0&&vy<0)||(ny>H-h&&vy>0)){vy=-vy*.6;hx=1;}
      put(nx,ny);
      if(hx&&Math.hypot(vx,vy)>.5){var r=g.getBoundingClientRect();fountain(r.left+r.width/2,r.top+r.height*.28,30,6);}
      var k=Math.exp(-dt/520);vx*=k;vy*=k;
      if(Math.hypot(vx,vy)<.02){raf=0;return;}
      raf=requestAnimationFrame(step);})(last);}
  g.style.touchAction='none';
  g.addEventListener('pointerdown',function(e){if(e.button)return;cancelAnimationFrame(raf);raf=0;
    var r=g.getBoundingClientRect();g._x=r.left;g._y=r.top;
    d={id:e.pointerId,ox:e.clientX-r.left,oy:e.clientY-r.top,sx:e.clientX,sy:e.clientY};hist=[];moved=false;
    try{g.setPointerCapture(e.pointerId);}catch(_){}});
  g.addEventListener('pointermove',function(e){if(!d||e.pointerId!==d.id)return;
    if(!moved){if(Math.hypot(e.clientX-d.sx,e.clientY-d.sy)<6)return;moved=true;g.classList.add('drag');g.classList.remove('shake');}
    put(e.clientX-d.ox,e.clientY-d.oy);var t=performance.now();hist.push({x:e.clientX,y:e.clientY,t:t});
    while(hist.length>2&&t-hist[0].t>100)hist.shift();});
  function up(e){if(!d||e.pointerId!==d.id)return;d=null;g.classList.remove('drag');
    if(!moved)return;gl_de=Date.now();
    var n=performance.now(),a=hist[0],b=hist[hist.length-1];vx=vy=0;
    if(a&&b&&b!==a&&n-b.t<80){var dt=Math.max(16,b.t-a.t);vx=(b.x-a.x)/dt;vy=(b.y-a.y)/dt;
      var s=Math.hypot(vx,vy);if(s>4){vx*=4/s;vy*=4/s;}}
    if(Math.hypot(vx,vy)>.05)glide();}
  g.addEventListener('pointerup',up);g.addEventListener('pointercancel',up);
  window.addEventListener('resize',function(){if(g._x!=null)put(g._x,g._y);});
  g.addEventListener('click',function(ev){if(Date.now()-gl_de<300){ev.stopImmediatePropagation();ev.preventDefault();}},true);
})();
var gl=document.getElementById('xmGlobe');
gl.addEventListener('click',function(){
  gl.classList.remove('shake');void gl.offsetWidth;gl.classList.add('shake');
  var r=gl.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height*.28;
  fountain(x,y,150,10);
  setTimeout(function(){fountain(x,y,110,12);},260);
  setTimeout(function(){fountain(x,y,110,8);},560);
  storm=Math.max(storm,Date.now())+7000;
  say('Ho ho ho!');
  flyPage(true);
});

/* sleigh: window flight and page flight, strictly one at a time */
var fBusy=null,fNext=Date.now()+6000,fTurn='win',fT=0;
function fEl(k){return document.getElementById(k==='win'?'xmWFly':'xmFly');}
function fStop(){var a=fEl('win'),b=fEl('page');if(a)a.classList.remove('go');if(b)b.classList.remove('go');clearTimeout(fT);fBusy=null;}
function fPick(){return (Math.random()<.5?'s':'v')+(Math.random()<.5?'r':'l');}
function fGo(k,ms){var e=fEl(k);if(!e)return;fStop();var v=fPick();e.setAttribute('data-v',v);e.classList.toggle('l',v.charAt(1)==='l');
  if(k==='page'){e.style.top=(8+Math.random()*68).toFixed(1)+'vh';}else{e.style.setProperty('--wy',(Math.round(-8+Math.random()*80))+'px');}
  void e.getBoundingClientRect();e.classList.add('go');fBusy=k;fT=setTimeout(function(){e.classList.remove('go');fBusy=null;fNext=Date.now()+12000+Math.random()*8000;ckBump();},ms);}
function flyPage(force){if(fBusy==='page')return;if(fBusy==='win')fStop();fGo('page',18200);fTurn='win';}
setInterval(function(){
  if(!on()){if(fBusy)fStop();return;}
  if(document.hidden||reduce||fBusy||Date.now()<fNext)return;
  if(fTurn==='win'){fTurn='page';fGo('win',9200);}else{fTurn='win';fGo('page',18200);}
},1000);

/* Santa's snack: cookies and milk on the sill shrink every other flight; resets each day */
var ckKey='xmCk',ckN=0,ckHalf=0,ckDay=function(){var d=ld();return d.y+'-'+d.m+'-'+d.d;},ckD=ckDay();
try{var ckQ=(localStorage.getItem(ckKey)||'').split(':');if(ckQ[0]===ckD)ckN=+ckQ[1]||0;}catch(e){}
function ckPaint(){var n=Math.min(ckN,6),i,e,m=document.getElementById('ckMilk');
  for(i=1;i<=3;i++){e=document.getElementById('ckA'+i);if(e)e.style.opacity=n>=i?1:0;e=document.getElementById('ckB'+i);if(e)e.style.opacity=n>=i+3?1:0;}
  if(m){var lv=Math.max(.1,1-n*.15);m.setAttribute('y',(249-16*lv).toFixed(1));m.setAttribute('height',(16*lv+1).toFixed(1));}}
function ckBump(){var d=ckDay();if(d!==ckD){ckD=d;ckN=0;}ckHalf++;if(ckHalf%2)return;ckN++;try{localStorage.setItem(ckKey,ckD+':'+ckN);}catch(e){}ckPaint();}
ckPaint();
/* Santa's legs kicking out of the flue every few minutes */
function bootsGo(){var b=document.querySelector('.xm-boots');if(b&&on()&&!document.hidden&&!reduce){b.classList.remove('go');void b.getBoundingClientRect();b.classList.add('go');setTimeout(function(){b.classList.remove('go');},4400);}setTimeout(bootsGo,90000+Math.random()*150000);}
setTimeout(bootsGo,25000);

/* lab controls */
document.getElementById('xmPill').onclick=function(){document.getElementById('xmLab').classList.toggle('open');};
document.getElementById('xmSim').onchange=function(e){sim=e.target.value?tk(e.target.value):null;apply();};
document.getElementById('xmPick').onclick=function(){try{localStorage.setItem(KEY,on()?'other':'xmas');}catch(e){}if(!on())window.__xmasWas=0;apply();};
document.getElementById('xmBurst').onclick=function(){fountain(innerWidth/2,innerHeight*.6,200,11);storm=Date.now()+6000;};

/* the moment 25 Dec 00:00 (Tashkent) arrives while the app is open */
var prevT=Date.now(),XM=tk('2026-12-25T00:00');
setInterval(function(){var t=Date.now();if(sim===null&&prevT<XM&&t>=XM&&on()){apply();fountain(innerWidth/2,innerHeight*.7,220,11);storm=Date.now()+8000;say('Merry Christmas!');}prevT=t;},1000);

window.__xmasOn=on;
window.__xmasIn=inWin;
setInterval(kick,3000);
window.__xmasChoose=function(v){try{localStorage.setItem(KEY,v?'xmas':'other');}catch(e){} if(!v)window.__xmasWas=0; apply();};
apply();
setInterval(function(){subtitle();ribbon();word();},30000);
})();
</script>
'''
JS = JS.replace('__WORDS__', json.dumps(WORDS, ensure_ascii=False))


def sub(s, old, new):
    assert old in s, old[:70]
    return s.replace(old, new, 1)


def strip_uae(src):
    """Remove a live UAE injection (CSS block + template + html + script) so the lab copy is clean."""
    src = re.sub(r'<style id="uae-live-css">.*?</style>', '', src, count=1, flags=re.S)
    a = src.find('<template id="uaeFlagTpl">')
    if a >= 0:
        j = src.find('id="uae-live-js"')
        b = src.find('</script>', j) + len('</script>')
        src = src[:a] + src[b:]
    return src


def patch_picker(src):
    i = src.index('const available = (typeof window.__uaeChoose')
    j = src.index('THEME_SWATCHES;', i) + len('THEME_SWATCHES;')
    src = src[:i] + ("const available = (typeof window.__xmasChoose === 'function') ? "
                     "[{ key:'xmas', label:'Christmas', c1:'#B3001B', c2:'#0B6B2F' }].concat(THEME_SWATCHES) : THEME_SWATCHES;") + src[j:]
    src = sub(src, "if(k === 'uae'){ if(window.__uaeChoose) window.__uaeChoose(true); }\n        else { if(window.__uaeChoose) window.__uaeChoose(false); applyThemeWithFade(k); }",
              "if(k === 'xmas'){ if(window.__xmasChoose) window.__xmasChoose(true); }\n        else { if(window.__xmasChoose) window.__xmasChoose(false); applyThemeWithFade(k); }")
    src = sub(src, "(window.__uaeOn && window.__uaeOn()) ? 'uae' :", "(window.__xmasOn && window.__xmasOn()) ? 'xmas' :")
    return src


PAGES_EXTRA = r"""
/* sub-pages: same room, no scene. Static only (smart boards). */
body.theme-xmas .section-head{ position:relative; padding-bottom:16px; }
body.theme-xmas .section-head h2, body.theme-xmas h1, body.theme-xmas h2{ color:#F6D77A !important; letter-spacing:.02em; }
body.theme-xmas .section-head::after{ content:""; position:absolute; left:0; right:0; bottom:2px; height:6px; border-radius:3px; pointer-events:none;
  background:repeating-linear-gradient(135deg,#C8102E 0 8px,#fff 8px 16px); box-shadow:0 0 0 1px #D4AF37; }
body.theme-xmas .back-link{ color:#F6D77A !important; font-weight:800; }
body.theme-xmas .wrap{ position:relative; z-index:1; }
body.theme-xmas .xb-paper{ opacity:.55; }
#xmPgLights{ position:absolute; left:0; right:0; top:0; height:34px; z-index:0; pointer-events:none; overflow:hidden; }
#xmPgLights svg{ position:absolute; inset:0; width:100%; height:100%; }
#xmPgLights path{ stroke:#0C3B1D; stroke-width:1.4; fill:none; vector-effect:non-scaling-stroke; }
#xmPgLights i{ position:absolute; width:8px; height:11px; margin-left:-4px; border-radius:50% 50% 50% 50%/45% 45% 55% 55%; background:currentColor; box-shadow:0 0 7px 1px currentColor; }
#xmPgLights i.c0{ color:#FF3B3B; } #xmPgLights i.c1{ color:#FFD84A; } #xmPgLights i.c2{ color:#3DDC6E; } #xmPgLights i.c3{ color:#FFFFFF; }
"""

def write_pages():
    a = CSS.index('/* ===== background:'); b = CSS.index('/* ===== header scene')
    bg = CSS[a:b]
    base = "body.theme-xmas{ background:linear-gradient(180deg,#0A2216,#0D3321 55%,#0A2216) fixed #0B2A1A !important; }\n"
    (root / 'xmas-pages.css').write_text('/* Christmas theme on sub-pages (generated by scripts/build-xmas-lab.py) */\n' + base + bg + PAGES_EXTRA, encoding='utf-8')
    S = 6; d = 'M0 2'
    for k in range(S): d += ' Q%s 13 %s 2' % (100*k/S + 100/S/2, 100*(k+1)/S)
    h = '<svg viewBox="0 0 100 14" preserveAspectRatio="none"><path d="%s"/></svg>' % d
    c = 0
    for k in range(S):
        for t in (.125, .375, .625, .875):
            h += '<i class="c%d" style="left:%.2f%%;top:%.1fpx"></i>' % (c % 4, 100*(k+t)/S, (2+22*t*(1-t))*2-3); c += 1
    js = ("/* Christmas theme on sub-pages (generated by scripts/build-xmas-lab.py). Same window and switch as the home page. */\n"
          "(function(){'use strict';\n"
          "var n=Date.now();if(n<Date.UTC(2026,11,2,19)||n>=Date.UTC(2027,0,3,19))return;\n"
          "try{if(localStorage.getItem('xmasChoice')==='other')return;}catch(e){}\n"
          "window.__xmasLive=true;\n"
          "var l=document.createElement('link');l.rel='stylesheet';l.href='xmas-pages.css';(document.head||document.documentElement).appendChild(l);\n"
          "var KILL=/(^|\\s)(usertheme-[\\w-]+|theme-nationalday)(?=\\s|$)/g,busy=false;\n"
          "function fix(b){if(busy)return;busy=true;var c=b.className.replace(KILL,' ').replace(/\\s+/g,' ').trim();if(c!==b.className)b.className=c;"
          "if(!b.classList.contains('theme-xmas'))b.classList.add('theme-xmas');if(!b.classList.contains('dark-mode'))b.classList.add('dark-mode');busy=false;}\n"
          "function init(){var b=document.body;fix(b);new MutationObserver(function(){fix(b);}).observe(b,{attributes:true,attributeFilter:['class']});\n"
          "var bg=document.createElement('div');bg.innerHTML=" + repr(BGHTML.strip()) + ";b.insertBefore(bg.firstChild,b.firstChild);\n"
          "var li=document.createElement('div');li.id='xmPgLights';li.setAttribute('aria-hidden','true');li.innerHTML=" + repr(h) + ";b.insertBefore(li,b.firstChild);}\n"
          "if(document.body)init();else new MutationObserver(function(m,o){if(document.body){o.disconnect();init();}}).observe(document.documentElement,{childList:true});\n"
          "})();\n")
    (root / 'xmas-pages.js').write_text(js, encoding='utf-8')


LABEXTRA = ('<style>.xm-wall::before,.xm-wall::after{content:"";position:absolute;left:0;right:0;top:0;pointer-events:none}\n'
            '.xm-wall::before{height:48%;opacity:.7;background:url(xmas/wall-aurora.svg) 0 0/100% 100% no-repeat}\n'
            '.xm-wall::after{height:100%;background:url(xmas/wall-garland.svg) 0 0/auto calc(var(--xm-band) * .5) repeat-x}</style>')


def WALLPICK():
    spec = {k: [v[1], v[2]] for k, v in walls.WALLS.items()}
    labels = [('brick', 'Bricks'), ('fir', '1 Fir'), ('damask', '2 Damask'), ('wood', '3 Wood'), ('tartan', '4 Tartan'), ('night', '5 Night'), ('plaster', '6 Plaster')]
    btn = ''.join('<button data-w="%s">%s</button>' % l for l in labels)
    return ('<style>#xmWallPick{position:fixed;left:8px;top:8px;z-index:99999;display:flex;gap:4px;flex-wrap:wrap;max-width:94vw;padding:6px;border-radius:10px;background:rgba(0,0,0,.72)}'
            '#xmWallPick button{font:600 13px system-ui;padding:8px 10px;border:0;border-radius:7px;background:#F1D77A;color:#222}#xmWallPick button.on{background:#fff;outline:2px solid #B3262E}</style>'
            '<div id="xmWallPick">' + btn + '</div><script>(function(){var S=' + json.dumps(spec) + ';var bar=document.getElementById("xmWallPick");'
            'function go(k){var w=document.querySelector(".xm-wall");if(!w)return;if(k==="brick"){w.style.cssText="";}else{var a=S[k];'
            'w.style.cssText="background:url(xmas/wall-"+k+".svg) 0 0/"+a[0]+" "+a[1]+" !important;";}'
            'if(k==="plaster")w.style.cssText+="box-shadow:inset 0 0 90px rgba(60,35,10,.55);";'
            '[].forEach.call(bar.children,function(b){b.className=b.dataset.w===k?"on":"";});}'
            'bar.onclick=function(e){if(e.target.dataset.w)go(e.target.dataset.w);};go("brick");})();</script>')


if __name__ == '__main__':
    write_assets()
    write_pages()
    src = (root / 'index.html').read_text(encoding='utf-8')
    if 'XMAS-JS-START' in src:      # the real page already carries the live theme: start from the clean page
        import importlib.util
        sp = importlib.util.spec_from_file_location('xmaslive', root / 'scripts' / 'build-xmas-live.py')
        lv = importlib.util.module_from_spec(sp); sp.loader.exec_module(lv)
        src = lv.remove(src)
    out = strip_uae(src)
    out = patch_picker(out)
    out = sub(out, '<head>', '<head>\n<meta name="robots" content="noindex,nofollow">')
    out = sub(out, '</head>', CSS + LABEXTRA + '</head>')
    out = sub(out, '<header>\n  <div class="aurora-layer"', '<header>\n' + SCENE + '\n  <div class="aurora-layer"')
    out = sub(out, '</header>', '</header>\n' + HTML)
    out = sub(out, '</body>', JS + '</body>')
    (root / 'xmas-lab.html').write_text(out, encoding='utf-8')
    print('xmas-lab.html', len(src), '->', len(out))
