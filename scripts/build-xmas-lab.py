#!/usr/bin/env python3
"""Builds xmas-lab.html: a copy of the real home page (index.html) with the Christmas theme injected and a
floating time simulator. index.html is never modified. Any live UAE block is stripped from the copy so the two
themes cannot fight in the lab. Pieces (CSS/SCENE/STRIP/HTML/JS) are reused by the live injector later."""
import json, pathlib, re

root = pathlib.Path(__file__).resolve().parent.parent
WORDS = json.loads((root / 'scripts' / 'xmas' / 'words.json').read_text(encoding='utf-8'))['words']

CSS = r'''
<style id="xmas-css">
/* ===== Christmas theme: classic red, green and gold ===== */
body.theme-xmas{ background:linear-gradient(180deg,#0A2216,#0D3321 55%,#0A2216) fixed #0B2A1A !important; }
body.theme-xmas .aurora-layer, body.theme-xmas .flag-emblem{ display:none !important; }
body.theme-xmas header{ position:relative !important; overflow:hidden; background:linear-gradient(180deg,#7A0E1C,#4A0A13) !important;
  border-bottom:4px solid #D4AF37 !important; box-shadow:none !important; }
body.theme-xmas header::before, body.theme-xmas header::after{ content:none !important; }
body.theme-xmas header > *:not(.xm-scene){ position:relative; z-index:1; }
body.theme-xmas h1.title, body.theme-xmas h1.title *{ background:none !important; letter-spacing:.02em; }
body.theme-xmas .subtitle{ color:#FFE9B8 !important; }
body.theme-xmas .board{ background:linear-gradient(180deg,#0F3A22,#082013) !important; border:2px solid #D4AF37 !important; box-shadow:0 0 0 3px #082013,0 0 0 5px rgba(241,215,122,.55) !important; }
body.theme-xmas .board *{ color:#FFF6DF !important; }


/* ===== background: five quiet layers, all static, all fluid (nothing is pinned to one spot) ===== */
#xmBg{ position:fixed; inset:0; z-index:-1; pointer-events:none; display:none; overflow:hidden; }
body.theme-xmas #xmBg{ display:block; }
#xmBg > div{ position:absolute; left:0; right:0; }
.xb-aurora{ top:0; height:70%; background:radial-gradient(70% 45% at 50% 0%,rgba(30,140,95,.20),transparent 75%),radial-gradient(55% 38% at 18% 6%,rgba(40,170,110,.18),transparent 72%),radial-gradient(50% 34% at 84% 4%,rgba(212,175,55,.11),transparent 72%); }
.xb-stars{ top:0; height:42%; background:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='160' height='160'><g fill='%23fff'><circle cx='14' cy='22' r='1' fill-opacity='.6'/><circle cx='70' cy='9' r='.8' fill-opacity='.5'/><circle cx='120' cy='40' r='1.1' fill-opacity='.6'/><circle cx='40' cy='88' r='.8' fill-opacity='.4'/><circle cx='98' cy='110' r='1' fill-opacity='.5'/><circle cx='148' cy='132' r='.8' fill-opacity='.4'/><circle cx='20' cy='140' r='.9' fill-opacity='.4'/></g></svg>"); -webkit-mask-image:linear-gradient(#000,transparent); mask-image:linear-gradient(#000,transparent); }
.xb-paper{ top:0; bottom:0; background:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='140' height='140'><g fill='none' stroke-linecap='round' stroke-linejoin='round' stroke-width='1.4'><g stroke='%23F6D77A' stroke-opacity='.10'><path d='M30 20l2.4 6.2h6.6l-5.3 4 2 6.5-5.7-3.9-5.7 3.9 2-6.5-5.3-4h6.6Z'/><path d='M104 92l2.4 6.2h6.6l-5.3 4 2 6.5-5.7-3.9-5.7 3.9 2-6.5-5.3-4h6.6Z'/></g><g stroke='%23fff' stroke-opacity='.09'><path d='M100 28v18M91 37h18M94 31l12 12M106 31l-12 12'/><path d='M34 100v14M27 107h14M29 102l10 10M39 102l-10 10'/></g><g stroke='%2354C783' stroke-opacity='.12'><path d='M62 60c8-10 20-8 22 2-10 6-18 4-22-2Z'/><path d='M66 70c-2 10 6 18 16 14-2-10-10-16-16-14Z'/></g><g fill='%23E4002B' fill-opacity='.14' stroke='none'><circle cx='72' cy='68' r='2.2'/><circle cx='77' cy='72' r='2.2'/></g></g></svg>"); }
.xb-bokeh{ top:0; bottom:0; background:radial-gradient(circle 7vmin at 12% 18%,rgba(255,70,70,0.16),transparent 100%), radial-gradient(circle 9vmin at 34% 10%,rgba(246,215,122,0.14),transparent 100%), radial-gradient(circle 8vmin at 58% 24%,rgba(60,200,120,0.13),transparent 100%), radial-gradient(circle 6vmin at 82% 12%,rgba(255,255,255,0.1),transparent 100%), radial-gradient(circle 9vmin at 92% 34%,rgba(255,70,70,0.13),transparent 100%), radial-gradient(circle 8vmin at 8% 46%,rgba(246,215,122,0.12),transparent 100%), radial-gradient(circle 10vmin at 28% 58%,rgba(60,200,120,0.11),transparent 100%), radial-gradient(circle 7vmin at 52% 50%,rgba(255,70,70,0.1),transparent 100%), radial-gradient(circle 9vmin at 74% 62%,rgba(246,215,122,0.11),transparent 100%), radial-gradient(circle 8vmin at 94% 70%,rgba(60,200,120,0.11),transparent 100%), radial-gradient(circle 9vmin at 16% 78%,rgba(255,70,70,0.1),transparent 100%), radial-gradient(circle 6vmin at 44% 74%,rgba(255,255,255,0.08),transparent 100%), radial-gradient(circle 8vmin at 68% 84%,rgba(60,200,120,0.1),transparent 100%), radial-gradient(circle 7vmin at 88% 88%,rgba(246,215,122,0.1),transparent 100%); }
.xb-hills{ bottom:0; height:24vh; }
.xb-hills svg{ position:absolute; inset:0; width:100%; height:100%; display:block; }
.xb-forest{ bottom:52px; height:clamp(44px,9vh,96px); background:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='240' height='80' viewBox='0 0 240 80' preserveAspectRatio='none'><g fill='%23061D12'><path d='M14 80L30 34L22 38L36 8L50 38L42 34L58 80Z'/><path d='M70 80L82 44L76 47L88 22L100 47L94 44L106 80Z'/><path d='M120 80L140 30L131 35L148 2L165 35L156 30L176 80Z'/><path d='M186 80L198 50L192 52L202 30L212 52L206 50L218 80Z'/><path d='M226 80L234 56L238 80Z'/></g><g fill='%23fff' fill-opacity='.30'><path d='M36 8L30 22L42 22Z'/><path d='M88 22L83 33L93 33Z'/><path d='M148 2L140 18L156 18Z'/><path d='M202 30L197 40L207 40Z'/></g></svg>") repeat-x left bottom/auto 100%; opacity:.9; }

/* header scene: cosy room, window with sleigh, fireplace, tree. Everything stepped or tiny, contain:paint. */
.xm-scene{ display:none; position:relative; height:clamp(150px,22vw,176px); contain:paint; z-index:0; }
body.theme-xmas .xm-scene{ display:block; }
.xm-wall{ position:absolute; inset:0; background:
  repeating-linear-gradient(90deg,rgba(212,175,55,.10) 0 2px,transparent 2px 24px),
  linear-gradient(180deg,#6A0D1B,#480915); }
.xm-floor{ position:absolute; left:0; right:0; bottom:0; height:7%; background:linear-gradient(180deg,#3A200F,#24120A); border-top:2px solid rgba(212,175,55,.6); }
.xm-scene svg{ position:absolute; display:block; }
.xm-fire{ left:2%; bottom:5%; height:84%; width:auto; max-width:31%; }
.xm-win{ left:50%; transform:translateX(-50%); bottom:5%; height:92%; width:auto; max-width:34%; cursor:pointer; -webkit-tap-highlight-color:transparent; }
.xm-tree{ right:2%; bottom:5%; height:88%; width:auto; max-width:31%; }
.xm-flame path{ transform-box:fill-box; transform-origin:50% 100%; animation:xmFlame .8s steps(1) infinite; }
.xm-flame path:nth-child(2){ animation-delay:-.3s; } .xm-flame path:nth-child(3){ animation-delay:-.55s; }
@keyframes xmFlame{ 0%{transform:scale(1,1)} 25%{transform:scale(1.07,.9)} 50%{transform:scale(.94,1.1)} 75%{transform:scale(1.04,.96)} }
.xm-glow{ animation:xmGlow 1.6s steps(1) infinite; }
@keyframes xmGlow{ 0%{opacity:.8} 30%{opacity:1} 60%{opacity:.65} 80%{opacity:.95} }
.xm-stars circle{ animation:xmTw 3s steps(1) infinite; } .xm-stars circle:nth-child(2n){ animation-delay:-1s; } .xm-stars circle:nth-child(3n){ animation-delay:-2s; }
.xm-star{ animation:xmTw 1.6s steps(1) infinite; }
.xm-tree .l0{ animation:xmTw 2.4s steps(1) infinite; } .xm-tree .l1{ animation:xmTw 2.4s steps(1) -.8s infinite; } .xm-tree .l2{ animation:xmTw 2.4s steps(1) -1.6s infinite; }
@keyframes xmTw{ 0%{opacity:1} 50%{opacity:.3} }
.xm-win .lw{ animation:xmTw 5s steps(1) infinite; } .xm-win .lw:nth-child(2n){ animation-delay:-2s; }

/* Santa's sleigh: crosses the whole page (fixed layer above content), then rests ~35 s */
.xm-fly{ display:none; position:fixed; left:0; top:15vh; width:clamp(120px,19vw,190px); z-index:99991; pointer-events:none; will-change:transform; animation:xmFly 50s linear 3s infinite both; }
body.theme-xmas .xm-fly{ display:block; }
.xm-fly svg{ display:block; width:100%; height:auto; overflow:visible; animation:xmBob 2.2s ease-in-out infinite; filter:drop-shadow(0 4px 5px rgba(0,0,0,.45)); }
@keyframes xmFly{ 0%{transform:translateX(-220px)} 34%{transform:translateX(calc(100vw + 220px))} 100%{transform:translateX(calc(100vw + 220px))} }
@keyframes xmBob{ 0%,100%{transform:translateY(0) rotate(-2deg)} 50%{transform:translateY(-14px) rotate(2deg)} }
/* string lights along the top of the header */
.xm-lights{ position:absolute; left:0; right:0; top:0; height:30px; z-index:2; pointer-events:none; }
.xm-lights svg{ position:absolute; left:0; top:0; width:100%; height:100%; }
.xm-lights svg path{ stroke:#0C3B1D; stroke-width:1.4; fill:none; vector-effect:non-scaling-stroke; }
.xm-lights i{ position:absolute; width:8px; height:11px; margin-left:-4px; border-radius:50% 50% 50% 50%/45% 45% 55% 55%; background:currentColor; box-shadow:0 0 7px 1px currentColor; animation:xmTw 2.4s steps(1) infinite; }
.xm-lights i.c0{ color:#FF3B3B; } .xm-lights i.c1{ color:#FFD84A; } .xm-lights i.c2{ color:#3DDC6E; } .xm-lights i.c3{ color:#FFFFFF; }
.xm-lights i:nth-child(3n){ animation-delay:-.8s; } .xm-lights i:nth-child(3n+1){ animation-delay:-1.6s; }
.xm-bub{ position:absolute; left:50%; bottom:10px; transform:translate(-50%,6px); max-width:78%; padding:7px 12px; border-radius:12px; background:#FFF4D6; color:#3A1A0E;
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

/* tiles = wrapped presents: patterned paper, satin ribbon cross, bow dead centre */
body.theme-xmas .fac-tile, body.theme-xmas .sport-hub-tile, body.theme-xmas .random-tile, body.theme-xmas a[class$="-tile"]{ position:relative; overflow:hidden; border:2px solid #D4AF37 !important; border-radius:12px !important; box-shadow:inset 0 1px 0 rgba(255,255,255,.28),inset 0 -14px 20px rgba(0,0,0,.30),0 4px 0 rgba(0,0,0,.5) !important; }
body.theme-xmas .fac-tile:nth-child(4n+1), body.theme-xmas .sport-hub-tile:nth-child(4n+1), body.theme-xmas .random-tile:nth-child(4n+1), body.theme-xmas a[class$="-tile"]:nth-child(4n+1){ background:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='34' height='34'><g fill='%23fff' fill-opacity='.30'><circle cx='8' cy='8' r='3'/><circle cx='25' cy='25' r='3'/></g><g fill='%23F6D77A' fill-opacity='.5'><circle cx='25' cy='8' r='1.6'/><circle cx='8' cy='25' r='1.6'/></g></svg>"),linear-gradient(135deg,#C2001E,#820013) !important; }
body.theme-xmas .fac-tile:nth-child(4n+2), body.theme-xmas .sport-hub-tile:nth-child(4n+2), body.theme-xmas .random-tile:nth-child(4n+2), body.theme-xmas a[class$="-tile"]:nth-child(4n+2){ background:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='34' height='34'><g stroke='%23fff' stroke-opacity='.34' stroke-width='1.6' stroke-linecap='round'><path d='M9 4V14M4 9H14'/><path d='M26 21V31M21 26H31'/></g><g fill='%23F6D77A' fill-opacity='.5'><circle cx='26' cy='8' r='1.7'/><circle cx='8' cy='26' r='1.7'/></g></svg>"),linear-gradient(135deg,#0F7A3C,#07502A) !important; }
body.theme-xmas .fac-tile:nth-child(4n+3), body.theme-xmas .sport-hub-tile:nth-child(4n+3), body.theme-xmas .random-tile:nth-child(4n+3), body.theme-xmas a[class$="-tile"]:nth-child(4n+3){ background:repeating-linear-gradient(135deg,rgba(255,255,255,.16) 0 6px,transparent 6px 15px),linear-gradient(135deg,#C2001E,#820013) !important; }
body.theme-xmas .fac-tile:nth-child(4n), body.theme-xmas .sport-hub-tile:nth-child(4n), body.theme-xmas .random-tile:nth-child(4n), body.theme-xmas a[class$="-tile"]:nth-child(4n){ background:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='36' height='36'><g fill='%23F6D77A' fill-opacity='.45'><path d='M9 2l2.1 5.2H16.5l-4.3 3.3 1.6 5.2L9 12.6 4.7 15.7l1.6-5.2L2 7.2h5.4Z'/><path d='M27 20l2.1 5.2h5.4l-4.3 3.3 1.6 5.2L27 30.6l-4.3 3.1 1.6-5.2L20 25.2h5.4Z'/></g></svg>"),linear-gradient(135deg,#0F7A3C,#07502A) !important; }
body.theme-xmas .fac-tile::before, body.theme-xmas .sport-hub-tile::before, body.theme-xmas .random-tile::before, body.theme-xmas a[class$="-tile"]::before{ content:""; position:absolute; inset:0; pointer-events:none; z-index:0; background:linear-gradient(90deg,transparent calc(50% - 8px),#9A6F12 calc(50% - 8px),#E9C656 calc(50% - 4px),#FBEAA6 50%,#E4BC45 calc(50% + 4px),#9A6F12 calc(50% + 8px),transparent calc(50% + 8px)),linear-gradient(180deg,transparent calc(50% - 8px),#9A6F12 calc(50% - 8px),#E9C656 calc(50% - 4px),#FBEAA6 50%,#E4BC45 calc(50% + 4px),#9A6F12 calc(50% + 8px),transparent calc(50% + 8px)); }
body.theme-xmas .fac-tile::after, body.theme-xmas .sport-hub-tile::after, body.theme-xmas .random-tile::after, body.theme-xmas a[class$="-tile"]::after{ content:""; position:absolute; left:50%; top:50%; width:52px; height:38px; margin:-30px 0 0 -26px; right:auto; bottom:auto; border:none; transform:none; pointer-events:none; z-index:0; filter:drop-shadow(0 2px 1px rgba(0,0,0,.5)); background:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 46'><defs><linearGradient id='g' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='%23FDF0B0'/><stop offset='.5' stop-color='%23E4BC45'/><stop offset='1' stop-color='%239A6F12'/></linearGradient></defs><path d='M30 24L13 42L22 44L30 33Z' fill='url(%23g)' stroke='%237A5508' stroke-width='1'/><path d='M34 24L51 42L42 44L34 33Z' fill='url(%23g)' stroke='%237A5508' stroke-width='1'/><path d='M32 23C24 3 3 1 3 14C3 25 20 27 32 23Z' fill='url(%23g)' stroke='%237A5508' stroke-width='1.3'/><path d='M32 23C40 3 61 1 61 14C61 25 44 27 32 23Z' fill='url(%23g)' stroke='%237A5508' stroke-width='1.3'/><path d='M30 21C22 11 12 9 9 13M34 21C42 11 52 9 55 13' fill='none' stroke='%23FFF6C8' stroke-opacity='.85' stroke-width='1.5' stroke-linecap='round'/><rect x='26.5' y='17' width='11' height='13' rx='4.5' fill='url(%23g)' stroke='%237A5508' stroke-width='1.3'/></svg>") center/contain no-repeat; }
body.theme-xmas .fac-tile > *, body.theme-xmas .sport-hub-tile > *, body.theme-xmas .random-tile > *, body.theme-xmas a[class$="-tile"] > *{ position:relative; z-index:1; }
body.theme-xmas .fac-tile, body.theme-xmas .fac-tile *, body.theme-xmas .sport-hub-tile, body.theme-xmas .sport-hub-tile *, body.theme-xmas .random-tile, body.theme-xmas .random-tile *, body.theme-xmas a[class$="-tile"], body.theme-xmas a[class$="-tile"] *{ color:#FFF6DF !important; text-shadow:0 0 3px #000,0 1px 2px #000,0 0 6px rgba(0,0,0,.7); }

body.theme-xmas .fac-tile .name, body.theme-xmas .sport-hub-tile .name, body.theme-xmas .random-tile .name, body.theme-xmas a[class$="-tile"] .name{ display:inline-block; position:relative; top:15px; padding:3px 12px; border-radius:999px; background:rgba(28,8,12,.82); border:1px solid rgba(212,175,55,.75); text-shadow:none !important; box-shadow:0 2px 3px rgba(0,0,0,.5); }

body.theme-xmas .fac-tile .name, body.theme-xmas .sport-hub-tile .name, body.theme-xmas .random-tile .name, body.theme-xmas a[class$="-tile"] .name{ display:inline-block; position:relative; top:15px; padding:3px 12px; border-radius:999px; background:rgba(28,8,12,.82); border:1px solid rgba(212,175,55,.75); text-shadow:none !important; box-shadow:0 2px 3px rgba(0,0,0,.5); }
body.theme-xmas a.random-tile::before, body.theme-xmas .random-tile::before, body.theme-xmas a.fac-tile.all::before, body.theme-xmas .fac-tile.all::before{ background:linear-gradient(90deg,transparent calc(100% - 52px),#9A6F12 calc(100% - 52px),#E9C656 calc(100% - 48px),#FBEAA6 calc(100% - 44px),#E4BC45 calc(100% - 40px),#9A6F12 calc(100% - 36px),transparent calc(100% - 36px)); }
body.theme-xmas a.random-tile::after, body.theme-xmas .random-tile::after, body.theme-xmas a.fac-tile.all::after, body.theme-xmas .fac-tile.all::after{ left:calc(100% - 44px); }
body.theme-xmas a.random-tile .name, body.theme-xmas .random-tile .name, body.theme-xmas a.fac-tile.all .name, body.theme-xmas .fac-tile.all .name{ top:0; display:inline; padding:0; background:none; border:none; box-shadow:none; }
body.theme-xmas .fac-tile .count, body.theme-xmas .sport-hub-tile .count, body.theme-xmas .random-tile .count, body.theme-xmas a[class$="-tile"] .count{ position:relative; top:15px; padding:1px 10px; border-radius:999px; background:rgba(28,8,12,.82); text-shadow:none !important; }
body.theme-xmas a.random-tile .count, body.theme-xmas .random-tile .count, body.theme-xmas a.fac-tile.all .count, body.theme-xmas .fac-tile.all .count{ top:0; background:none; padding:0; }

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
#xmGlobe{ position:fixed; left:8px; bottom:70px; z-index:99990; display:none; width:54px; height:58px; padding:0; border:0; background:none; cursor:pointer; -webkit-tap-highlight-color:transparent; }
body.theme-xmas #xmGlobe{ display:block; }
#xmGlobe.shake{ animation:xmShake .7s ease-in-out 1; }
@keyframes xmShake{ 0%,100%{transform:rotate(0)} 15%{transform:rotate(-16deg)} 35%{transform:rotate(14deg)} 55%{transform:rotate(-10deg)} 75%{transform:rotate(7deg)} }

/* ===== lab simulator (hidden in the live build) ===== */
#xmLab{ position:fixed; left:8px; bottom:134px; z-index:99999; font:13px/1.35 system-ui,sans-serif; color:#eee; }
#xmLab .pill{ padding:7px 12px; border-radius:99px; background:#111; border:2px solid #555; cursor:pointer; font-weight:700; color:#fff; }
#xmLab .pill.on{ background:#0E6B36; border-color:#F6D77A; }
#xmLab .panel{ display:none; margin-bottom:8px; width:min(300px,86vw); padding:10px; border-radius:12px; background:#111; border:2px solid #555; box-shadow:0 8px 24px rgba(0,0,0,.6); }
#xmLab.open .panel{ display:block; }
#xmLab select, #xmLab button.b{ width:100%; margin:4px 0; padding:8px; border-radius:8px; border:1px solid #666; background:#222; color:#fff; font:inherit; }
#xmLab .n{ color:#aaa; font-size:11.5px; margin-top:4px; }
</style>
'''

SCENE = r'''<div class="xm-scene" id="xmScene" aria-hidden="true">
<div class="xm-wall"></div><div class="xm-floor"></div>
<svg class="xm-fire" viewBox="0 0 120 150"><defs><radialGradient id="xmGl" cx=".5" cy=".72" r=".7"><stop offset="0" stop-color="#FFB347" stop-opacity=".6"/><stop offset="1" stop-color="#FFB347" stop-opacity="0"/></radialGradient></defs>
<circle class="xm-glow" cx="60" cy="112" r="66" fill="url(#xmGl)"/>
<rect x="8" y="34" width="104" height="116" rx="3" fill="#8A3A2E"/>
<path d="M8 56H112M8 78H112M8 100H112M8 122H112M36 34V56M64 34V56M92 34V56M22 56V78M50 56V78M78 56V78M106 56V78M36 78V100M64 78V100M92 78V100" stroke="#5E2219" stroke-width="1.4" fill="none"/>
<path d="M28 150V86A32 32 0 0 1 92 86V150Z" fill="#150A08"/>
<rect x="36" y="138" width="48" height="8" rx="4" fill="#5A3519"/><rect x="42" y="132" width="38" height="7" rx="3.5" fill="#6B4120" transform="rotate(-8 60 135)"/>
<g class="xm-flame"><path d="M46 138 Q38 118 52 104 Q50 118 58 112 Q56 100 66 90 Q66 108 74 112 Q84 122 76 138Z" fill="#FF6A1A"/><path d="M52 138 Q48 124 58 114 Q60 124 66 118 Q72 128 68 138Z" fill="#FFC23A"/><path d="M57 138 Q55 130 61 124 Q65 130 64 138Z" fill="#FFF3B0"/></g>
<rect x="0" y="22" width="120" height="14" rx="3" fill="#4A2A14" stroke="#D4AF37" stroke-width="1.5"/>
<path d="M3 24 Q20 38 40 27 Q60 36 80 27 Q100 38 117 24" fill="none" stroke="#1E7B3A" stroke-width="5" stroke-linecap="round"/>
<g fill="#E4002B"><circle cx="22" cy="31" r="2.2"/><circle cx="48" cy="31" r="2.2"/><circle cx="74" cy="31" r="2.2"/><circle cx="98" cy="31" r="2.2"/></g>
<path d="M14 36H30V56Q38 58 38 66Q38 74 30 74H22Q12 74 12 64Z" fill="#C8102E"/><rect x="13" y="36" width="18" height="7" rx="2" fill="#fff"/>
<path d="M52 36H68V56Q76 58 76 66Q76 74 68 74H60Q50 74 50 64Z" fill="#1E7B3A"/><rect x="51" y="36" width="18" height="7" rx="2" fill="#fff"/>
<path d="M90 36H106V56Q114 58 114 66Q114 74 106 74H98Q88 74 88 64Z" fill="#C8102E"/><rect x="89" y="36" width="18" height="7" rx="2" fill="#fff"/>
</svg>
<svg class="xm-win" id="xmWin" viewBox="0 0 120 160"><defs><linearGradient id="xmSky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#06122B"/><stop offset="1" stop-color="#2A5594"/></linearGradient>
<clipPath id="xmWc"><path d="M8 160V58A52 52 0 0 1 112 58V160Z"/></clipPath>
</defs>
<path d="M8 160V58A52 52 0 0 1 112 58V160Z" fill="url(#xmSky)"/>
<g clip-path="url(#xmWc)">
<g class="xm-stars" fill="#fff"><circle cx="22" cy="40" r="1"/><circle cx="38" cy="22" r="1.2"/><circle cx="58" cy="30" r=".9"/><circle cx="96" cy="26" r="1.1"/><circle cx="104" cy="60" r="1"/><circle cx="20" cy="74" r=".9"/><circle cx="70" cy="14" r="1"/></g>
<circle cx="82" cy="46" r="24" fill="#FFE9A8" opacity=".22"/><circle cx="82" cy="46" r="17" fill="#FFF6D6"/><circle cx="76" cy="42" r="3" fill="#EBD9A6"/><circle cx="87" cy="52" r="4" fill="#EBD9A6"/><circle cx="85" cy="40" r="2" fill="#EBD9A6"/>
<path d="M0 160V132L14 120L28 132V124L44 110L60 124V132L74 118L90 132V126L106 114L120 128V160Z" fill="#0B1731"/>
<path d="M14 120L8 126H20ZM44 110L36 118H52ZM74 118L67 125H81ZM106 114L99 121H113Z" fill="#E8F0FA"/>
<g fill="#FFD25A"><rect class="lw" x="20" y="136" width="4" height="5"/><rect class="lw" x="50" y="132" width="4" height="5"/><rect class="lw" x="80" y="137" width="4" height="5"/><rect class="lw" x="100" y="134" width="4" height="5"/></g>
</g>
<path d="M8 160V58A52 52 0 0 1 112 58V160Z" fill="none" stroke="#D4AF37" stroke-width="5"/>
<path d="M60 6V160M8 100H112" stroke="#D4AF37" stroke-width="3" fill="none"/>
<rect x="2" y="152" width="116" height="8" rx="2" fill="#F4F7FA"/></svg>
<svg class="xm-tree" viewBox="0 0 120 160">
<path d="M60 18L90 66H30Z" fill="#0E6A34"/><path d="M60 44L98 108H22Z" fill="#0B5A2C"/><path d="M60 78L108 148H12Z" fill="#095026"/><rect x="54" y="146" width="12" height="10" fill="#5A3519"/>
<path d="M42 62Q60 74 78 62M32 96Q60 114 88 96M22 136Q60 154 98 136" fill="none" stroke="#D4AF37" stroke-width="2.6" stroke-dasharray="1 5" stroke-linecap="round"/>
<g><circle cx="50" cy="58" r="4" fill="#E4002B"/><circle cx="72" cy="72" r="4" fill="#F6D77A"/><circle cx="40" cy="94" r="4" fill="#F6D77A"/><circle cx="72" cy="100" r="4" fill="#E4002B"/><circle cx="88" cy="126" r="4" fill="#E4002B"/><circle cx="34" cy="128" r="4" fill="#F6D77A"/><circle cx="58" cy="130" r="4" fill="#E4002B"/></g>
<g><circle class="l0" cx="60" cy="52" r="2.2" fill="#FF3B3B"/><circle class="l1" cx="48" cy="76" r="2.2" fill="#FFD84A"/><circle class="l2" cx="80" cy="88" r="2.2" fill="#3DDC6E"/><circle class="l0" cx="56" cy="110" r="2.2" fill="#FFFFFF"/><circle class="l1" cx="30" cy="112" r="2.2" fill="#FF3B3B"/><circle class="l2" cx="94" cy="110" r="2.2" fill="#FFD84A"/><circle class="l0" cx="76" cy="136" r="2.2" fill="#3DDC6E"/><circle class="l2" cx="46" cy="140" r="2.2" fill="#FFFFFF"/></g>
<path class="xm-star" d="M60 2L63.5 12H73L65.5 18L68.2 28L60 22L51.8 28L54.5 18L47 12H56.5Z" fill="#FFD84A"/>
<rect x="2" y="136" width="24" height="22" fill="#C8102E"/><path d="M14 136V158M2 147H26" stroke="#F6D77A" stroke-width="3"/><rect x="92" y="140" width="26" height="18" fill="#1E7B3A"/><path d="M105 140V158M92 149H118" stroke="#F6D77A" stroke-width="3"/>
</svg>
<div class="xm-bub" id="xmBub"></div>
</div>'''

STRIP = r'''<div class="xm-lights" id="xmLights" aria-hidden="true"></div>'''  # inserted into the scene by JS

HTML = r'''
<div class="xm-strip" id="xmStrip"><div class="xm-ribbon"><span id="xmRib">…</span></div><div class="xm-word" id="xmWord"></div><div class="xm-cane"></div></div>
<div class="xm-fly" id="xmFly" aria-hidden="true"><svg viewBox="0 0 150 54"><defs><g id="xmD"><ellipse cx="40" cy="30" rx="12" ry="6.5" fill="#8B5A2B"/><ellipse cx="40" cy="33" rx="9" ry="3" fill="#C99B63"/><path d="M50 27L58 18" stroke="#8B5A2B" stroke-width="5" stroke-linecap="round" fill="none"/><ellipse cx="61" cy="16" rx="5" ry="4" fill="#8B5A2B"/><path d="M59 12L56 4M56 8L52 6M63 12L66 4M66 8L70 6" stroke="#E8D8B0" stroke-width="1.6" stroke-linecap="round" fill="none"/><path d="M30 34L25 48M35 35L33 49M45 35L48 49M50 33L57 46" stroke="#6B4220" stroke-width="2.6" stroke-linecap="round" fill="none"/></g></defs>
<path d="M6 46H44Q54 46 54 36" fill="none" stroke="#D4AF37" stroke-width="3" stroke-linecap="round"/><path d="M8 24Q8 14 20 14H48L44 38Q42 42 36 42H14Q8 42 8 34Z" fill="#C8102E" stroke="#D4AF37" stroke-width="2"/><path d="M12 28H46" stroke="#D4AF37" stroke-width="1.6"/>
<circle cx="15" cy="16" r="7" fill="#7A4A21"/><circle cx="31" cy="9" r="5.5" fill="#F2C9A0"/><path d="M26 11Q31 21 36 11Q31 14 26 11Z" fill="#fff"/><path d="M25 8L31 -3L38 8Z" fill="#C8102E"/><rect x="24" y="6" width="15" height="3.5" rx="1.7" fill="#fff"/><circle cx="31" cy="-3" r="2.4" fill="#fff"/><rect x="26" y="12" width="12" height="9" rx="3" fill="#C8102E"/>
<path d="M54 32H64M84 31H94" stroke="#D4AF37" stroke-width="1.4" fill="none"/><use href="#xmD" x="18" y="0"/><use href="#xmD" x="52" y="-1"/><circle cx="131" cy="15.5" r="2.4" fill="#FF2A2A"/><circle cx="131" cy="15.5" r="5" fill="#FF2A2A" opacity=".28"/></svg></div>
<div id="xmBg" aria-hidden="true"><div class="xb-aurora"></div><div class="xb-stars"></div><div class="xb-paper"></div><div class="xb-bokeh"></div><div class="xb-hills"><svg viewBox="0 0 100 30" preserveAspectRatio="none"><path d="M0 14C14 6 28 8 42 13S72 20 100 8V30H0Z" fill="#DCEBFF" fill-opacity=".07"/><path d="M0 22C18 14 34 18 52 21S84 24 100 16V30H0Z" fill="#DCEBFF" fill-opacity=".10"/></svg></div><div class="xb-forest"></div></div>
<canvas id="xmSnow"></canvas>
<button id="xmGlobe" aria-label="Snow globe"><svg viewBox="0 0 54 58" width="54" height="58"><rect x="9" y="42" width="36" height="14" rx="4" fill="#7A0E1C" stroke="#D4AF37" stroke-width="2"/><circle cx="27" cy="25" r="22" fill="rgba(190,225,255,.25)" stroke="#fff" stroke-opacity=".7" stroke-width="2"/><path d="M27 8L36 24H18Z" fill="#0E6A34"/><path d="M27 15L39 34H15Z" fill="#0B5A2C"/><rect x="25" y="34" width="4" height="6" fill="#5A3519"/><path d="M27 4L28.4 7.6H32L29.2 9.8L30.2 13.4L27 11.3L23.8 13.4L24.8 9.8L22 7.6H25.6Z" fill="#FFD84A"/><g fill="#fff"><circle cx="14" cy="22" r="1.4"/><circle cx="40" cy="20" r="1.4"/><circle cx="20" cy="36" r="1.2"/><circle cx="36" cy="38" r="1.4"/><circle cx="27" cy="29" r="1.1"/></g></svg></button>
<div id="xmLab">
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
'''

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
  if(want)window.__xmasWas=1;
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
  var box=document.getElementById('xmLights');
  if(!box){var sc=document.getElementById('xmScene');if(!sc)return;box=document.createElement('div');box.id='xmLights';box.className='xm-lights';sc.appendChild(box);}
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

/* snow: 40 flakes, 30 fps, sleeps after 60 s without a touch, wakes on any input */
var cv=document.getElementById('xmSnow'),cx=cv.getContext('2d'),W=0,H=0,fl=[],bs=[],raf=0,lastF=0,idleT=Date.now(),asleep=false;
var reduce=false;try{reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;}catch(e){}
function size(){W=cv.width=innerWidth;H=cv.height=innerHeight;}
function seed(){fl=[];for(var i=0;i<40;i++)fl.push({x:Math.random()*W,y:Math.random()*H,r:1.2+Math.random()*2.2,v:.35+Math.random()*.7,p:Math.random()*6.28,s:.4+Math.random()*.8});}
addEventListener('resize',function(){size();seed();});size();seed();
function frame(ts){
  raf=0;
  if(!on()||document.hidden||asleep)return;
  if(ts-lastF<33){raf=requestAnimationFrame(frame);return;}
  lastF=ts;cx.clearRect(0,0,W,H);cx.fillStyle='#fff';cx.globalAlpha=.85;
  for(var i=0;i<fl.length;i++){var f=fl[i];f.y+=f.v;f.p+=.02*f.s;f.x+=Math.sin(f.p)*.5;if(f.y>H+4){f.y=-4;f.x=Math.random()*W;}
    cx.beginPath();cx.arc(f.x,f.y,f.r,0,6.283);cx.fill();}
  bs=bs.filter(function(p){return p.l>0;});
  for(var j=0;j<bs.length;j++){var p=bs[j];p.x+=p.vx;p.y+=p.vy;p.vy+=.07;p.vx*=.99;p.l-=.012;cx.globalAlpha=Math.max(p.l,0);cx.beginPath();cx.arc(p.x,p.y,p.r,0,6.283);cx.fill();}
  cx.globalAlpha=1;raf=requestAnimationFrame(frame);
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
function burst(x,y,n){size();for(var i=0;i<n&&bs.length<160;i++){var a=Math.random()*Math.PI*2,v=1+Math.random()*3;bs.push({x:x,y:y,vx:Math.cos(a)*v,vy:Math.sin(a)*v-2.2,r:1.2+Math.random()*2,l:1});}wake();}

/* speech bubble + globe + window */
var BUB=document.getElementById('xmBub'),bt=0,li=0;
var LINES=['Ho ho ho!','Merry Christmas!','Have you done your homework?','Keep warm and keep learning.','Happy holidays!'];
function say(t){if(!BUB)return;BUB.textContent=t||LINES[(li=(li+1)%LINES.length)];BUB.classList.add('show');clearTimeout(bt);bt=setTimeout(function(){BUB.classList.remove('show');},2600);}
var wn=document.getElementById('xmWin');if(wn)wn.addEventListener('click',function(){say();});
var gl=document.getElementById('xmGlobe');
gl.addEventListener('click',function(){gl.classList.remove('shake');void gl.offsetWidth;gl.classList.add('shake');var r=gl.getBoundingClientRect();burst(r.left+27,r.top+22,90);say('Ho ho ho!');var fy=document.getElementById('xmFly');if(fy){fy.style.animation='none';void fy.offsetWidth;fy.style.animation='xmFly 16s linear 0s 1 both';setTimeout(function(){fy.style.animation='';},16200);}});

/* lab controls */
document.getElementById('xmPill').onclick=function(){document.getElementById('xmLab').classList.toggle('open');};
document.getElementById('xmSim').onchange=function(e){sim=e.target.value?tk(e.target.value):null;apply();};
document.getElementById('xmPick').onclick=function(){try{localStorage.setItem(KEY,on()?'other':'xmas');}catch(e){}if(!on())window.__xmasWas=0;apply();};
document.getElementById('xmBurst').onclick=function(){burst(innerWidth/2,innerHeight/3,120);};

/* the moment 25 Dec 00:00 (Tashkent) arrives while the app is open */
var prevT=Date.now(),XM=tk('2026-12-25T00:00');
setInterval(function(){var t=Date.now();if(sim===null&&prevT<XM&&t>=XM&&on()){apply();burst(innerWidth/2,innerHeight/3,140);say('Merry Christmas!');}prevT=t;},1000);

window.__xmasOn=on;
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


if __name__ == '__main__':
    src = (root / 'index.html').read_text(encoding='utf-8')
    out = strip_uae(src)
    out = patch_picker(out)
    out = sub(out, '<head>', '<head>\n<meta name="robots" content="noindex,nofollow">')
    out = sub(out, '</head>', CSS + '</head>')
    out = sub(out, '<header>\n  <div class="aurora-layer"', '<header>\n' + SCENE + '\n  <div class="aurora-layer"')
    out = sub(out, '</header>', '</header>')  # exists once
    out = sub(out, '<div class="wrap masthead">', '<div class="wrap masthead">')  # sanity: masthead untouched
    # strip + canvas + globe + lab sit right after the header
    out = sub(out, '</header>', '</header>\n' + HTML)
    out = sub(out, '</body>', JS + '</body>')
    (root / 'xmas-lab.html').write_text(out, encoding='utf-8')
    print('xmas-lab.html', len(src), '->', len(out))
