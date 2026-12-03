"""Christmas theme artwork. Vector emoji art from Noto Emoji (Apache-2.0, via @iconify-json/noto), composed here;
plus procedurally generated snowflakes, holly, stars, bows, pines. Everything returns SVG strings."""
import json, math, pathlib, re, random

HERE = pathlib.Path(__file__).resolve().parent
import sys
sys.path.insert(0, str(HERE))
import draw as D
NOTO = json.loads((HERE / 'noto-subset.json').read_text())['icons']


def icon_body(name, uid):
    b = NOTO[name]['body']
    for i in re.findall(r'id="([^"]+)"', b):
        b = b.replace('id="%s"' % i, 'id="%s%s"' % (uid, i)).replace('url(#%s)' % i, 'url(#%s%s)' % (uid, i)) \
             .replace('href="#%s"' % i, 'href="#%s%s"' % (uid, i))
    return b


def put(name, uid, x, y, w, flip=False, rot=0, style='', cls=''):
    s = w / 128.0
    t = 'translate(%.2f %.2f)' % (x + (w if flip else 0), y)
    if rot:
        t += ' rotate(%s %.2f %.2f)' % (rot, 64 * s * (-1 if flip else 1), 64 * s)
    t += ' scale(%.4f %.4f)' % (-s if flip else s, s)
    return '<g transform="%s"%s%s>%s</g>' % (t, (' style="%s"' % style) if style else '', (' class="%s"' % cls) if cls else '', icon_body(name, uid))


def _f(v):
    return ('%.1f' % v).rstrip('0').rstrip('.')


# ---------------------------------------------------------------- sleigh with six reindeer
def sleigh(pfx='', attrs='', van=False, left=False):
    o = ['<svg ' + (attrs + ' ' if attrs else '') + 'viewBox="0 0 350 124" overflow="visible"><defs>'
         '<linearGradient id="slR" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E8283E"/><stop offset=".55" stop-color="#C8102E"/><stop offset="1" stop-color="#8E0A1F"/></linearGradient>'
         '<pattern id="slC" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(38)"><rect width="9" height="9" fill="#FFFFFF"/><rect width="4.5" height="9" fill="#D4122E"/></pattern><linearGradient id="slG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FBE9A0"/><stop offset=".5" stop-color="#E0B53E"/><stop offset="1" stop-color="#9A6F12"/></linearGradient></defs>']
    o.append('<g opacity=".95">' + D.sparkle(-34, 34, 9) + D.sparkle(-18, 20, 5) + D.sparkle(-24, 52, 4) + '</g>')
    img = ''
    if van and not left:
        o.append('<image href="xmas/vanfly.webp" x="22" y="12" width="152" height="101"/>')
    elif van:
        img = '<image href="xmas/vanflyL.webp" x="176" y="12" width="152" height="101"/>'
    if van:
        pass
    else:
        # runners and struts
        run = 'M2 108 H104 C128 108 142 97 139 82 C137 71 125 70 123 79'   # long runner curling up into a cane crook
        o.append('<path d="%s" fill="none" stroke="#9A1024" stroke-width="8.4" stroke-linecap="round"/><path d="%s" fill="none" stroke="url(#slC)" stroke-width="6.4" stroke-linecap="round"/><path d="M4 105.6 H104 C122 105.6 134 99 136.5 88" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="1.2" stroke-linecap="round"/>' % (run, run))
        o.append('<path d="M30 100 V84 M76 100 V84" stroke="url(#slG)" stroke-width="3.5" stroke-linecap="round"/>')
        # gifts at the back and Santa
        o.append(D.gift('sg1', 6, 16, 28, 34, *D.GIFTS[0][:3], kind='cross', rot=-6))
        o.append(D.gift('sg2', 30, 30, 22, 24, *D.GIFTS[2][:3], kind='stripe', rot=6))
        o.append('<g transform="translate(58 -6)">' + D.santa('sa') + '</g>')
        # sleigh body: tall scrolled back, scooped curved front
        o.append('<path d="M6 60 C2 36 12 22 28 22 C38 22 42 30 36 36 C32 40 26 36 28 32 C20 34 16 46 22 56 L98 56 C108 56 116 50 122 40 C128 38 132 42 130 50 C128 72 112 88 92 90 H24 C12 90 8 76 6 60 Z" fill="url(#slR)" stroke="#7A0A1B" stroke-width="1.2"/>')
        o.append('<path d="M10 66 C40 74 90 76 124 52" fill="none" stroke="url(#slG)" stroke-width="2.4" stroke-linecap="round"/>')
        o.append('<path d="M22 56 H98 C108 56 116 50 122 40" fill="none" stroke="url(#slG)" stroke-width="3" stroke-linecap="round"/>')
        o.append('<path d="M8 78 C30 88 70 90 108 76" fill="none" stroke="#fff" stroke-opacity=".22" stroke-width="2" stroke-linecap="round"/>')
    cols = [(156, 0.0), (208, 0.25), (260, 0.5)]
    for i, (x, dl) in enumerate(cols):
        o.append('<g class="xm-deer d%d" style="animation-delay:-%.2fs">%s</g>' % (i % 2, dl, D.put_deer('db%d' % i, x + 10, 6, 62, bright=.7)))
    for i, (x, dl) in enumerate(cols):
        o.append('<g class="xm-deer d%d" style="animation-delay:-%.2fs">%s</g>' % ((i + 1) % 2, dl + .3, D.put_deer('df%d' % i, x, 20, 72)))
    hx = 168 if van else 126   # hitch on the van's front / sleigh's prow
    fr = [(x + 53 * .947, 20 + 32 * .947) for x, _ in cols]          # brass harness rings, front row
    bk = [(x + 10 + 53 * .816, 6 + 32 * .816) for x, _ in cols]      # back row
    def cord(pts, sag):
        d = 'M%s %s' % (hx, 54)
        px, py = hx, 54
        for (qx, qy) in pts:
            d += ' Q%s %s %s %s' % (_f((px + qx) / 2), _f((py + qy) / 2 + sag), _f(qx), _f(qy))
            px, py = qx, qy
        return '<path d="%s" fill="none" stroke="#5A3A1C" stroke-width="3" stroke-linecap="round"/><path d="%s" fill="none" stroke="#E6C48A" stroke-width="1.7" stroke-linecap="round"/><path d="%s" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width=".5" stroke-dasharray="1.6 1.6"/>' % (d, d, d)
    o.append(cord(bk, 2.5) + cord(fr, 4))
    o.append('<circle cx="%s" cy="54" r="3.6" fill="none" stroke="#E2B73C" stroke-width="1.8"/><circle cx="%s" cy="54" r="3.6" fill="none" stroke="#8F6410" stroke-width=".5"/>' % (hx, hx))
    if left:   # mirrored: sleigh/deer face left; the van photo is the pre-flipped left-facing one
        o = [o[0], img, '<g transform="translate(350 0) scale(-1 1)">'] + o[1:] + ['</g>']
    o.append('</svg>')
    out = ''.join(o)
    if pfx:   # unique ids so a second inline copy never collides
        for i in set(re.findall(r'id="([^"]+)"', out)):
            out = out.replace('id="%s"' % i, 'id="%s%s"' % (pfx, i)).replace('url(#%s)' % i, 'url(#%s%s)' % (pfx, i))
    return out


# ---------------------------------------------------------------- tall Christmas tree with presents (viewBox 120 x 240)
def _tier(cx, y0, y1, w, n, uid):
    """one scalloped bough tier: apex (cx,y0), base y1, half-width w, n scallops"""
    pts = ['M%.1f %.1f' % (cx, y0), 'C%.1f %.1f %.1f %.1f %.1f %.1f' % (cx - w * .15, y0 + (y1 - y0) * .35, cx - w * .75, y0 + (y1 - y0) * .6, cx - w, y1)]
    step = 2 * w / n
    for i in range(n):
        x0 = cx - w + i * step
        pts.append('Q%.1f %.1f %.1f %.1f' % (x0 + step / 2, y1 + 11, x0 + step, y1))
    pts.append('C%.1f %.1f %.1f %.1f %.1f %.1f Z' % (cx + w * .75, y0 + (y1 - y0) * .6, cx + w * .15, y0 + (y1 - y0) * .35, cx, y0))
    return ' '.join(pts)


def tree():
    random.seed(7)
    o = ['<svg class="xm-tree" viewBox="0 0 120 240" preserveAspectRatio="xMidYMax meet"><defs>'
         '<linearGradient id="trG" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0A4A25"/><stop offset=".45" stop-color="#17934A"/><stop offset="1" stop-color="#0B5A2C"/></linearGradient>'
         '<linearGradient id="trD" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#021a0c" stop-opacity=".45"/></linearGradient>'
         '<radialGradient id="trB" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset=".25" stop-color="#fff" stop-opacity="0"/></radialGradient>'
         '<radialGradient id="trRed" cx=".4" cy=".35" r=".75"><stop offset="0" stop-color="#FF6A6A"/><stop offset=".6" stop-color="#D4122E"/><stop offset="1" stop-color="#7A0A1B"/></radialGradient>'
         '<radialGradient id="trGold" cx=".4" cy=".35" r=".75"><stop offset="0" stop-color="#FFF3B0"/><stop offset=".6" stop-color="#E2B73C"/><stop offset="1" stop-color="#8F6410"/></radialGradient>'
         '<radialGradient id="trBlue" cx=".4" cy=".35" r=".75"><stop offset="0" stop-color="#9FD3FF"/><stop offset=".6" stop-color="#2F7BD6"/><stop offset="1" stop-color="#143E7A"/></radialGradient></defs>']
    # trunk
    o.append('<rect x="52" y="168" width="16" height="30" fill="#5A3519"/>')
    tiers = [(60, 26, 70, 22, 4), (60, 48, 100, 31, 5), (60, 76, 130, 40, 6), (60, 106, 158, 49, 7), (60, 136, 186, 58, 8)]
    for k, (cx, y0, y1, w, n) in enumerate(reversed(tiers)):
        d = _tier(cx, y0, y1, w, n, 't')
        o.append('<path d="%s" fill="url(#trG)" stroke="#06361B" stroke-width="1"/>' % d)
        o.append('<path d="%s" fill="url(#trD)"/>' % d)
        # needle strokes
        g = ['<g stroke="#2DB866" stroke-opacity=".35" stroke-width=".8" stroke-linecap="round" fill="none">']
        for j in range(16):
            yy = y0 + (y1 - y0) * (0.25 + 0.7 * random.random())
            half = w * ((yy - y0) / (y1 - y0)) * 0.9
            xx = cx + (random.random() * 2 - 1) * half
            g.append('<path d="M%.1f %.1f l%.1f %.1f"/>' % (xx, yy, (random.random() - .5) * 6, 4 + random.random() * 3))
        o.append(''.join(g) + '</g>')
    # garlands (gold beads) across the tiers
    for (cx, y0, y1, w, n) in tiers:
        yy = y1 - 8
        o.append('<path d="M%.1f %.1f Q60 %.1f %.1f %.1f" fill="none" stroke="#E8C25C" stroke-width="2.6" stroke-dasharray="1.2 4.2" stroke-linecap="round"/>' % (60 - w * .86, yy - 22 * (w / 58), yy + 14, 60 + w * .86, yy - 22 * (w / 58)))
    # baubles
    balls = [(50, 62, 'trRed'), (70, 66, 'trGold'), (44, 92, 'trBlue'), (74, 96, 'trRed'), (58, 112, 'trGold'), (36, 128, 'trRed'), (82, 126, 'trBlue'),
             (60, 146, 'trRed'), (30, 158, 'trGold'), (90, 160, 'trGold'), (48, 170, 'trBlue'), (72, 176, 'trRed'), (62, 88, 'trBlue'), (46, 140, 'trGold')]
    for (x, y, g) in balls:
        r = 4.6
        o.append('<rect x="%.1f" y="%.1f" width="2.4" height="2.2" fill="#C9A646"/><circle cx="%.1f" cy="%.1f" r="%.1f" fill="url(#%s)"/><circle cx="%.1f" cy="%.1f" r="%.1f" fill="url(#trB)"/>' % (x - 1.2, y - r - 2, x, y, r, g, x, y, r))
    # twinkling lights
    cols = ['#FF4040', '#FFD84A', '#40E070', '#FFFFFF']
    lights = [(60, 54), (52, 80), (72, 84), (40, 104), (82, 108), (62, 124), (46, 150), (78, 148), (26, 172), (96, 172), (60, 164), (36, 182), (84, 184)]
    for i, (x, y) in enumerate(lights):
        o.append('<circle class="l%d" cx="%d" cy="%d" r="2.1" fill="%s"/><circle class="l%d" cx="%d" cy="%d" r="4.6" fill="%s" opacity=".28"/>' % (i % 3, x, y, cols[i % 4], i % 3, x, y, cols[i % 4]))
    # star on top
    o.append('<g class="xm-star">' + D.star5('ts', 60, 19, 17) + '</g>')
    # presents pile
    gifts = [(16, 196, 24, 28, 3, -3), (74, 194, 24, 30, 2, 4), (46, 200, 22, 24, 5, 0), (0, 212, 34, 26, 0, -3), (36, 216, 26, 22, 1, 2), (62, 212, 30, 26, 4, -2), (92, 208, 26, 30, 6, 4)]
    for (x, y, w, h, k, rot) in gifts:
        b, l, rb, kd = D.GIFTS[k]
        o.append(D.gift('tg%d' % x, x, y, w, h, b, l, rb, kd, rot))
    o.append('</svg>')
    return ''.join(o)


# ---------------------------------------------------------------- tall fireplace (viewBox 120 x 240)
def _stocking(x, y, body, cuff, uid, rot=0):
    return ('<g transform="translate(%d %d) rotate(%d) scale(.8 .64)"><defs><linearGradient id="%sg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="%s"/><stop offset=".5" stop-color="%s" stop-opacity=".85"/><stop offset="1" stop-color="#000" stop-opacity=".35"/></linearGradient></defs>'
            '<path d="M-7 0 H7 V26 C7 32 18 36 18 46 C18 54 12 58 5 58 H-4 C-12 58 -14 52 -12 46 L-7 30 Z" fill="%s"/><path d="M-7 0 H7 V26 C7 32 18 36 18 46 C18 54 12 58 5 58 H-4 C-12 58 -14 52 -12 46 L-7 30 Z" fill="url(#%sg)"/>'
            '<path d="M-12 46 C-14 52 -12 58 -4 58 H5 C12 58 18 54 18 46 C14 52 8 52 2 50 C-4 48 -8 48 -12 46Z" fill="#fff" opacity=".9"/>'
            '<rect x="-9" y="-3" width="18" height="10" rx="4" fill="%s"/><path d="M-8 -1 q3 4 6 0 q3 4 6 0 q3 4 6 0" fill="none" stroke="#d8d8d8" stroke-width="1"/>'
            '<path d="M-5 8 V24" stroke="#fff" stroke-opacity=".3" stroke-width="2" stroke-linecap="round"/></g>') % (x, y, rot, uid, body, body, body, uid, cuff)


def fireplace():
    o = ['<svg class="xm-fire" viewBox="0 0 120 240" preserveAspectRatio="xMidYMax meet"><defs>'
         '<pattern id="fpBrick" width="24" height="12" patternUnits="userSpaceOnUse"><rect width="24" height="12" fill="#8C3B2D"/>'
         '<rect x="1" y="1" width="22" height="4.5" rx="1" fill="#A64A39"/><rect x="-11" y="7" width="22" height="4.5" rx="1" fill="#99432F"/><rect x="13" y="7" width="22" height="4.5" rx="1" fill="#A44837"/>'
         '<path d="M0 .5H24M0 6.5H24M12 6.5V12M0 12" stroke="#5B2218" stroke-width="1"/></pattern>'
         '<radialGradient id="fpGlow" cx=".5" cy=".85" r=".7"><stop offset="0" stop-color="#FFB347" stop-opacity=".7"/><stop offset="1" stop-color="#FFB347" stop-opacity="0"/></radialGradient>'
         '<linearGradient id="fpWood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8A5A31"/><stop offset=".5" stop-color="#5E3A1D"/><stop offset="1" stop-color="#3A2110"/></linearGradient>'
         '<linearGradient id="fpGold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FBE9A0"/><stop offset=".5" stop-color="#D9AE38"/><stop offset="1" stop-color="#8F6410"/></linearGradient>'
         '<linearGradient id="fpSky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0E2750"/><stop offset="1" stop-color="#4A78B8"/></linearGradient>'
         '<linearGradient id="fpShade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000" stop-opacity=".35"/><stop offset=".25" stop-color="#000" stop-opacity="0"/><stop offset=".75" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".35"/></linearGradient></defs>']
    # chimney breast
    o.append('<rect x="8" y="0" width="104" height="236" fill="url(#fpBrick)"/><rect x="8" y="0" width="104" height="236" fill="url(#fpShade)"/>')
    # framed winter painting
    o.append('<rect x="17" y="20" width="86" height="64" rx="2" fill="url(#fpGold)"/><rect x="22" y="25" width="76" height="54" fill="#2A1A10"/>'
             '<image href="xmas/van.jpg" x="22" y="25" width="76" height="54" preserveAspectRatio="xMidYMid slice"/>'
             '<rect x="22" y="25" width="76" height="54" fill="none" stroke="#6B4A0C" stroke-width="1.2"/><rect x="17" y="20" width="86" height="64" rx="2" fill="none" stroke="#6B4A0C" stroke-width="1"/>')
    # mantel shelf with moulding
    o.append('<rect x="0" y="100" width="120" height="9" rx="2" fill="url(#fpWood)"/><rect x="3" y="109" width="114" height="6" fill="#4A2A14"/><rect x="0" y="100" width="120" height="2" fill="#B7864F" opacity=".7"/>')
    # candles, deer, bell on the mantel
    o.append(D.candle(14, 100, 22, 9) + D.candle(106, 100, 22, 9) + '<g transform="translate(46 78) scale(.36)">' + D.deer('md') + '</g>' + D.bell('mb', 34, 99, 16))
    # garland along the mantel front with berries and lights
    o.append('<path d="M2 112 Q30 128 60 114 Q90 128 118 112" fill="none" stroke="#14793A" stroke-width="7" stroke-linecap="round"/><path d="M2 112 Q30 128 60 114 Q90 128 118 112" fill="none" stroke="#2DB866" stroke-width="2" stroke-dasharray="3 5" stroke-linecap="round"/>')
    for i, (x, y) in enumerate([(16, 119), (36, 124), (60, 114), (84, 124), (104, 119)]):
        o.append('<circle cx="%d" cy="%d" r="3.2" fill="#D4122E"/><circle cx="%d" cy="%d" r="1.1" fill="#fff" opacity=".7"/><circle class="l%d" cx="%d" cy="%d" r="2" fill="%s"/>' % (x, y, x - 1, y - 1, i % 3, x + 5, y + 2, ['#FFD84A', '#40E070', '#FF4040'][i % 3]))
    # stockings hanging from the mantel
    # firebox
    o.append('<path d="M22 236 V172 A38 38 0 0 1 98 172 V236Z" fill="#2A1710"/><path d="M22 236 V172 A38 38 0 0 1 98 172 V236Z" fill="none" stroke="#C9A646" stroke-width="2"/>')
    o.append('<path d="M30 236 V174 A30 30 0 0 1 90 174 V236Z" fill="#120806"/>')
    o.append('<ellipse class="xm-glow" cx="60" cy="214" rx="40" ry="26" fill="url(#fpGlow)"/>')
    o.append('<rect x="34" y="222" width="52" height="9" rx="4.5" fill="#5A3519"/><rect x="40" y="214" width="42" height="8" rx="4" fill="#6B4120" transform="rotate(-7 60 218)"/><rect x="38" y="208" width="40" height="7" rx="3.5" fill="#4E2E16" transform="rotate(6 58 212)"/>')
    o.append('<g class="xm-flame"><path d="M42 224 Q32 198 50 182 Q48 200 58 194 Q54 176 68 162 Q68 186 78 192 Q90 204 80 224Z" fill="#FF5A14"/><path d="M48 224 Q42 204 56 192 Q58 204 66 198 Q74 208 72 224Z" fill="#FF9A1E"/><path d="M53 224 Q50 210 60 202 Q68 210 66 224Z" fill="#FFD84A"/><path d="M57 224 Q56 214 62 210 Q66 216 64 224Z" fill="#FFF6C0"/></g>')
    o.append(_stocking(26, 118, '#C8102E', '#fff', 's1', 4) + _stocking(60, 122, '#1E8A44', '#E4002B', 's2', -3) + _stocking(94, 118, '#C8102E', '#fff', 's3', -4))
    # hearth slab and floor
    o.append('<rect x="4" y="232" width="112" height="8" rx="1" fill="#6E6E78"/><path d="M4 236 H116" stroke="#4A4A54" stroke-width="1"/><rect x="4" y="232" width="112" height="1.6" fill="#B7B7C2"/>')
    o.append('</svg>')
    return ''.join(o)


# ---------------------------------------------------------------- big arched window with curtains (viewBox 200 x 260)
def window():
    random.seed(11)
    GL = 'M40 250 V92 A60 60 0 0 1 160 92 V250 Z'
    o = ['<svg class="xm-win" id="xmWin" viewBox="0 0 200 260"><defs><clipPath id="wGl"><path d="%s"/></clipPath>'
         '<linearGradient id="wSky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#040C22"/><stop offset=".55" stop-color="#173B7A"/><stop offset="1" stop-color="#3A6FB4"/></linearGradient>'
         '<linearGradient id="wCur" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#7A0A1B"/><stop offset=".35" stop-color="#D4122E"/><stop offset=".6" stop-color="#A50E25"/><stop offset="1" stop-color="#6A0816"/></linearGradient>'
         '<linearGradient id="wGold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FBE9A0"/><stop offset=".5" stop-color="#D9AE38"/><stop offset="1" stop-color="#8F6410"/></linearGradient>'
         '<radialGradient id="wAur" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#4CE0A0" stop-opacity=".35"/><stop offset="1" stop-color="#4CE0A0" stop-opacity="0"/></radialGradient></defs>' % GL]
    o.append('<path d="%s" fill="url(#wSky)"/><g clip-path="url(#wGl)">' % GL)
    o.append('<ellipse cx="90" cy="70" rx="70" ry="22" fill="url(#wAur)" transform="rotate(-12 90 70)"/>')
    o.append('<g class="xm-stars" fill="#fff">' + ''.join('<circle cx="%d" cy="%d" r="%.1f"/>' % (random.randint(48, 152), random.randint(36, 150), .7 + random.random() * .9) for _ in range(26)) + '</g>')
    o.append(D.moon('wm', 132, 104, 19))
    # far hills, village, pines
    o.append('<path d="M40 190 C70 164 90 176 110 166 C130 156 148 172 160 168 V250 H40Z" fill="#8EA9D3"/>')
    o.append('<path d="M40 204 C64 188 84 196 104 190 C128 184 146 196 160 192 V250 H40Z" fill="#DCE8F8"/>')
    o.append(D.tashkent_tower(64, 214, 58))   # background landmark: stands on the snowy rise, legs visible, behind the village
    o.append('<g class="xm-wfly" id="xmWFly">' + ''.join(
        sleigh('w%s_' % k, 'class="xv xv-%s" x="-112" y="50" width="100" height="36"' % k, k[0] == 'v', k[1] == 'l') for k in ('sr', 'sl', 'vr', 'vl')) + '</g>')
    # Tashkent State Circus (after the photo): shallow turquoise ribbed dome, cream ring wall with tapered pylons, lattice windows, lit entrance
    pyl = ''.join('<path d="M%s 26 H%s L%s 52 H%s Z" fill="#CFD6E6"/><path d="M%s 26 H%s V29 H%s Z" fill="#fff"/>' % (x - 2.6, x + 2.6, x + 3.6, x - 3.6, x - 2.6, x + 2.6, x - 2.6) for x in (9, 22, 35, 65, 78, 91))
    lat = ''.join('<g class="lw"><rect x="%s" y="37" width="7" height="10" fill="#FFD25A"/><path d="M%s 37 V47 M%s 37 V47 M%s 42 H%s" stroke="#9A7A2A" stroke-width=".6"/></g>' % (x, x + 2.3, x + 4.6, x, x + 7) for x in (13, 26, 69, 82))
    ribs = ''.join('<path d="M50 2 L%s 30" stroke="#0A6978" stroke-opacity=".55" stroke-width=".7"/>' % x for x in (10, 20, 30, 40, 50, 60, 70, 80, 90))
    o.append('<defs><linearGradient id="wGran" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#A04A38"/><stop offset=".5" stop-color="#7E3326"/><stop offset="1" stop-color="#5E241A"/></linearGradient></defs>')
    o.append('<defs><linearGradient id="wCirD" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#62E6E0"/><stop offset=".55" stop-color="#1AB0B8"/><stop offset="1" stop-color="#0A6B7A"/></linearGradient></defs>')
    o.append('<g id="xmCircus" transform="translate(76 201) scale(.52)">'
             '<rect x="3" y="30" width="94" height="22" fill="#A9B3CB"/><rect x="3" y="30" width="94" height="4" fill="#16A9B4"/>'
             + pyl + lat +
             '<rect x="40" y="36" width="20" height="16" fill="#2A3350"/><rect class="lw" x="42" y="38" width="16" height="9" fill="#9B3DB4"/><rect x="42" y="38" width="16" height="9" fill="none" stroke="#FFD25A" stroke-width=".8"/><rect class="lw" x="45" y="48" width="10" height="4" fill="#FFD25A"/>'
             '<rect x="1" y="52" width="98" height="3.4" fill="#6F7A96"/>'
             '<path d="M4 30 C12 9 34 2 50 2 C66 2 88 9 96 30 Z" fill="url(#wCirD)"/>' + ribs +
             '<path d="M12 22 C20 12 32 7 46 5" fill="none" stroke="#fff" stroke-opacity=".45" stroke-width="2" stroke-linecap="round"/>'
             '<path d="M4.6 28 C10 12 32 3.4 50 3.4 C68 3.4 90 12 95.4 28 C92 22 90 24 86 18 C82 24 80 14 74 14 C70 8 64 12 58 7 C54 11 48 6 42 9 C36 7 32 12 26 14 C20 15 18 22 14 22 C10 21 8 26 4.6 28Z" fill="#fff"/>'
             '<path d="M4 30 H96" stroke="#0A6978" stroke-width="1.4"/></g>')
    # Amir Timur monument (after the photo): bronze rider, arm outstretched, shield on the horse, left foreleg raised, tail out; wide red-granite plinth
    br = '#4B4339'
    o.append('<g id="xmTimur" transform="translate(127 210) scale(.26)" stroke-linejoin="round" stroke-linecap="round">'
             '<path d="M8 78 L20 74 H88 L95 78 Z" fill="#3A332B"/><rect x="5" y="78" width="92" height="17" fill="url(#wGran)"/><rect x="1" y="94" width="100" height="6" fill="#5C241B"/><rect x="3" y="76.6" width="96" height="2.6" fill="#B66A57"/>'
             '<path d="M3 76.6 C14 70 28 73 40 70 C54 73 70 69 82 72 C90 71 96 74 99 76.6Z" fill="#fff"/>'
             '<path d="M80 44 C90 42 98 48 96 60 C95 66 92 68 90 66 C93 58 90 52 82 50Z" fill="%(b)s"/>'
             '<path d="M80 44 C70 40 56 41 46 43 C41 38 37 28 33 23 L36 20 L38 25 L33.6 22 L26 26 C21 31 17 40 15 46 L19 49.4 C22 44 26 40 29 37 C32 44 34 50 38 56 L29 59 L30 63 L38 69.6 L40 66.4 L35 62 L42 62 L45 64 L44 74 L48 76.4 L52.6 76.4 L51 70 L52 64 C58 67 64 67 68 64 L70 66 L66 74 L68 76.4 L74.6 76.4 L74 70 L78 62 L84 70 L82 76.4 L88.6 76.4 L88 68 L86 58 C88 52 86 46 80 44Z" fill="%(b)s"/>'
             '<path d="M45 43 C41 38 37 28 33 23" fill="none" stroke="#2C2620" stroke-width="3"/>'
             '<path d="M52 44 C62 40 74 42 82 46" fill="none" stroke="#8A7C68" stroke-width="1.4" opacity=".8"/>'
             '<path d="M30 33 L24 29" stroke="#C9B98E" stroke-width="1.2" fill="none"/><circle cx="27" cy="31" r="1" fill="#E8DCC0"/>'
             '<path d="M24 36 C32 38 40 42 56 44" fill="none" stroke="#C9A646" stroke-width="1.2"/>'
             '<circle cx="62" cy="48" r="8.4" fill="#6B5B3E"/><circle cx="62" cy="48" r="6.4" fill="#8A7650"/><circle cx="62" cy="48" r="3" fill="#6B5B3E"/><circle cx="62" cy="48" r="8.4" fill="none" stroke="#B89B5C" stroke-width="1"/>'
             '<path d="M52 51 L74 51 L73 56 L53 56Z" fill="#33392E" opacity=".9"/>'
             '<path d="M56 41 C54 34 54 28 57 22 L63 22 C65 28 66 34 66 41Z" fill="#3D4F44"/>'
             '<path d="M57 23 C52 20 46 18 40 17" fill="none" stroke="#3D4F44" stroke-width="5"/><circle cx="38" cy="16.4" r="2.6" fill="#E2B58A"/>'
             '<path d="M62 24 C70 22 78 25 82 30 C80 36 72 38 66 36Z" fill="#33423A"/>'
             '<circle cx="62" cy="17" r="4.4" fill="#E2B58A"/><path d="M57.4 16 C57.4 10 66 10 66.6 15 Z" fill="#33423A"/><path d="M62 11 C62 6 64 3 68 2" stroke="#C9A646" stroke-width="1.6" fill="none"/>'
             '<path d="M58 40 C56 47 54 52 56 56 L61 56 C62 50 64 46 66 42Z" fill="#33423A"/>'
             '<path d="M33 25 C36 24 38 28 40 32" fill="none" stroke="#8A7C68" stroke-width="1.2" opacity=".8"/>'
             '<path d="M18 49 L29 59" stroke="none"/>'
             '<path d="M22 72 L-0 0" stroke="none"/>'
             '</g>' % dict(b=br))
    for (x, y, h) in [(86, 244, 18), (121, 246, 15), (156, 242, 26)]:
        o.append('<path d="M%d %d L%d %d H%d Z" fill="#0B3B21"/><path d="M%d %d L%d %d L%d %d Z" fill="#103F28"/><path d="M%d %d l-5 9 h10z" fill="#E8F0FA" opacity=".9"/>' % (x, y - h, x - h * .28, y, x + h * .28, x, y - h * .62, x - h * .22, y - h * .2, x + h * .22, y - h * .2, x, y - h))
    o.append('<path d="M40 238 C70 230 90 238 110 234 C130 230 148 238 160 234 V250 H40Z" fill="#fff"/>')
    o.append('</g>')
    # frame: cream wood, arch fan bars, muntins
    o.append('<path d="%s" fill="none" stroke="#F1E6CC" stroke-width="7"/><path d="%s" fill="none" stroke="#B89B5C" stroke-width="1" transform="translate(0 0)"/>' % (GL, GL))
    o.append('<path d="M100 32 V250 M40 152 H160 M40 200 H160" stroke="#F1E6CC" stroke-width="3.4" fill="none"/>')
    o.append('<path d="M100 92 L52 52 M100 92 L74 38 M100 92 L126 38 M100 92 L148 52" stroke="#F1E6CC" stroke-width="2.6" fill="none"/>')
    # sill with snow
    o.append('<rect x="30" y="248" width="140" height="10" rx="2" fill="#E9DFC6"/><path d="M30 248 q10 -8 20 -2 q10 -8 22 -1 q10 -9 22 -1 q10 -8 22 0 q12 -9 22 -1 q12 -6 32 3 V250 H30Z" fill="#fff"/>')
    # sill: cookies and a glass of milk for Santa (bites and the milk level change after each flight)
    gx = 66
    ck = ['<g id="xmCookies"><defs><clipPath id="ckGl"><path d="M%d 233 L%s 249 H%s L%d 233Z"/></clipPath>' % (gx + 1, gx + 2.6, gx + 13.4, gx + 15),
          '<radialGradient id="ckCk" cx=".35" cy=".3" r=".85"><stop offset="0" stop-color="#E8B56E"/><stop offset=".7" stop-color="#C98A46"/><stop offset="1" stop-color="#9A6028"/></radialGradient>']
    for k, (cx_, cy_, r_, bites) in {'A': (106, 242, 8, [(111, 237.4, 3.5), (113.4, 242.4, 3.2), (109.4, 247.6, 3.2)]), 'B': (124, 243.5, 7.4, [(128.8, 239.8, 3.3), (130.6, 244.6, 3), (126.4, 249, 3)])}.items():
        ck.append('<mask id="ckM%s"><rect x="%d" y="228" width="34" height="30" fill="#fff"/>%s</mask>' % (k, cx_ - 14, ''.join('<circle id="ck%s%d" cx="%s" cy="%s" r="%s" fill="#000" style="opacity:0"/>' % (k, i + 1, b[0], b[1], b[2]) for i, b in enumerate(bites))))
    ck.append('</defs><ellipse cx="116" cy="250" rx="27" ry="4.4" fill="#000" opacity=".25"/><ellipse cx="116" cy="248.4" rx="26" ry="4.4" fill="#F5F2EA" stroke="#9DB6D8" stroke-width="1"/><ellipse cx="116" cy="248.2" rx="19" ry="3" fill="#E4E0D3"/>')
    for k, (cx_, cy_, r_) in {'A': (106, 242, 8), 'B': (124, 243.5, 7.4)}.items():
        chips = ''.join('<ellipse cx="%s" cy="%s" rx="1.3" ry=".9" fill="#3A2012"/>' % (cx_ + dx * r_, cy_ + dy * r_) for dx, dy in ((-.35, -.3), (.25, -.45), (.4, .15), (-.1, .25), (-.5, .35), (.05, -.05)))
        ck.append('<g mask="url(#ckM%s)"><circle cx="%s" cy="%s" r="%s" fill="url(#ckCk)" stroke="#7E4A1E" stroke-width=".6"/>%s</g>' % (k, cx_, cy_, r_, chips))
    ck.append('<path d="M%d 232 L%d 250 H%d L%d 232Z" fill="#BFD2EE" fill-opacity=".35" stroke="#6F86AA" stroke-opacity=".95" stroke-width="1.1" stroke-linejoin="round"/>' % (gx, gx + 2, gx + 14, gx + 16))
    ck.append('<g clip-path="url(#ckGl)"><rect id="ckMilk" x="%d" y="233" width="18" height="16" fill="#FDFDF8"/><rect x="%d" y="233" width="3" height="16" fill="#fff" opacity=".6"/></g><path d="M%d 234 L%d 247" stroke="#fff" stroke-width="1.2" opacity=".5" stroke-linecap="round"/></g>' % (gx, gx + 2, gx + 2.5, gx + 3.4))
    o.append(''.join(ck))
    # snow cap on the arch
    o.append('<path d="M38 94 A62 62 0 0 1 162 94" fill="none" stroke="#fff" stroke-width="3.2" stroke-dasharray="10 6" stroke-linecap="round" opacity=".9" transform="translate(0 -4)"/>')
    # curtains (left drawn, right mirrored)
    def drape():
        return ('<path d="M0 12 C28 16 40 28 42 60 C44 108 34 138 38 166 C28 178 14 182 0 182 Z" fill="url(#wCur)"/>'
                '<path d="M38 166 C44 196 44 226 34 258 H0 V182 C14 182 28 178 38 166Z" fill="url(#wCur)"/>'
                '<path d="M10 20 C16 70 12 120 8 176 M22 22 C30 70 24 120 22 172 M32 40 C38 86 32 124 34 160 M12 190 C14 214 12 238 8 256 M24 186 C28 212 26 236 22 256" fill="none" stroke="#5E0614" stroke-opacity=".55" stroke-width="1.4"/>'
                '<path d="M16 20 C20 70 18 120 15 176" fill="none" stroke="#FF6A7A" stroke-opacity=".3" stroke-width="2"/>'
                '<path d="M0 170 C14 174 28 170 38 162 L40 170 C28 180 12 184 0 182Z" fill="url(#wGold)"/><circle cx="34" cy="174" r="3" fill="url(#wGold)"/><path d="M34 177 l-3 14 M34 177 l0 15 M34 177 l3 14" stroke="#D9AE38" stroke-width="1.6" stroke-linecap="round"/>')
    o.append('<g>%s</g><g transform="translate(200 0) scale(-1 1)">%s</g>' % (drape(), drape()))
    # valance swag with fringe
    o.append('<path d="M-2 2 H202 V16 C190 30 172 30 160 16 C148 32 120 34 100 20 C80 34 52 32 40 16 C28 30 10 30 -2 16Z" fill="url(#wCur)" stroke="#5E0614" stroke-width=".8"/>')
    o.append('<path d="M-2 16 C10 30 28 30 40 16 C52 32 80 34 100 20 C120 34 148 32 160 16 C172 30 190 30 202 16" fill="none" stroke="url(#wGold)" stroke-width="2.4"/>')
    o.append('<g fill="#D9AE38">' + ''.join('<circle cx="%d" cy="%d" r="1.3"/>' % (x, 17 + (14 * math.sin((x % 80) / 80 * math.pi) if False else 0)) for x in []) + '</g>')
    o.append('</svg>')
    return ''.join(o)


# ---------------------------------------------------------------- bow (viewBox 80 x 58)
def bow():
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 58"><defs>'
            '<linearGradient id="b1" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFF3B8"/><stop offset=".35" stop-color="#EBC650"/><stop offset=".7" stop-color="#C79A26"/><stop offset="1" stop-color="#8F6410"/></linearGradient>'
            '<linearGradient id="b2" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFF3B8"/><stop offset=".35" stop-color="#EBC650"/><stop offset=".7" stop-color="#C79A26"/><stop offset="1" stop-color="#8F6410"/></linearGradient>'
            '<linearGradient id="bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8F6410"/><stop offset="1" stop-color="#5E4008"/></linearGradient></defs>'
            # tails with V-notched ends
            '<path d="M36 32 L42 36 L33 56 L30 51 L21 55 L29 38Z" fill="url(#b1)" stroke="#6B4A0C" stroke-width=".8" stroke-linejoin="round"/>'
            '<path d="M44 32 L38 36 L47 56 L50 51 L59 55 L51 38Z" fill="url(#b2)" stroke="#6B4A0C" stroke-width=".8" stroke-linejoin="round"/>'
            # loops: outer, inner shade, highlight
            '<path d="M40 29 C30 4 3 0 3 17 C3 33 27 37 40 29Z" fill="url(#b1)" stroke="#6B4A0C" stroke-width="1" stroke-linejoin="round"/>'
            '<path d="M38 28 C30 13 13 10 11 18 C10 26 26 31 38 28Z" fill="url(#bd)" opacity=".85"/>'
            '<path d="M40 29 C50 4 77 0 77 17 C77 33 53 37 40 29Z" fill="url(#b2)" stroke="#6B4A0C" stroke-width="1" stroke-linejoin="round"/>'
            '<path d="M42 28 C50 13 67 10 69 18 C70 26 54 31 42 28Z" fill="url(#bd)" opacity=".85"/>'
            '<path d="M36 25 C28 10 14 6 8 12 M44 25 C52 10 66 6 72 12" fill="none" stroke="#FFF8D0" stroke-opacity=".85" stroke-width="1.6" stroke-linecap="round"/>'
            # knot
            '<rect x="33" y="22" width="14" height="16" rx="5.5" fill="url(#b1)" stroke="#6B4A0C" stroke-width="1"/><path d="M36 25 V34" stroke="#FFF8D0" stroke-opacity=".8" stroke-width="1.8" stroke-linecap="round"/></svg>')


# ---------------------------------------------------------------- motif helpers for wrapping paper
def snowflake(cx, cy, r, rot=0, stroke='#fff', op=.85, w=1.3):
    g = ['<g transform="translate(%.1f %.1f) rotate(%d)" fill="none" stroke="%s" stroke-opacity="%.2f" stroke-width="%.2f" stroke-linecap="round" stroke-linejoin="round">' % (cx, cy, rot, stroke, op, w)]
    for k in range(6):
        a = k * 60
        arm = ['M0 0 L0 %.1f' % -r]
        for (f, l, ang) in ((.42, .34, 55), (.68, .24, 55)):
            y = -r * f
            for sgn in (-1, 1):
                dx = sgn * l * r * math.sin(math.radians(ang)); dy = -l * r * math.cos(math.radians(ang))
                arm.append('M0 %.1f l%.1f %.1f' % (y, dx, dy))
        arm.append('M%.1f %.1f l%.1f %.1f M%.1f %.1f l%.1f %.1f' % (0, -r, -r * .11, -r * .1, 0, -r, r * .11, -r * .1))
        g.append('<path transform="rotate(%d)" d="%s"/>' % (a, ' '.join(arm)))
    g.append('<circle r="%.1f" stroke-width="%.2f"/>' % (r * .13, w * .8))
    g.append('</g>')
    return ''.join(g)


def star8(cx, cy, r, uid):
    pts = []
    for i in range(16):
        ang = math.radians(i * 22.5 - 90)
        rr = r if i % 2 == 0 else r * .46
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    tri = []
    for i in range(16):
        a, b = pts[i], pts[(i + 1) % 16]
        tri.append('<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f Z" fill="%s"/>' % (cx, cy, a[0], a[1], b[0], b[1], '#F7E08A' if i % 2 == 0 else '#C99A2A'))
    return '<g>' + ''.join(tri) + '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#FFF3B8"/></g>' % (cx, cy, r * .14)


def holly(cx, cy, s, rot=0):
    def leaf(a):
        pts = []
        n = 12
        for i in range(n + 1):
            t = math.pi * i / n
            x = 14 * math.cos(t) * 1.0
            y = 6.2 * math.sin(t) * (1.18 if i % 2 else .86)
            pts.append((x, y))
        top = ' '.join('%s%.1f %.1f' % ('M' if i == 0 else 'L', x, y) for i, (x, y) in enumerate(pts))
        bot = ' '.join('L%.1f %.1f' % (x, -y * (1.18 if i % 2 else .86) / (1.18 if i % 2 else .86) * (1 if i % 2 else 1)) for i, (x, y) in enumerate(reversed(pts)))
        return '<g transform="rotate(%d)"><path d="%s %s Z" fill="#6FD08C" stroke="#fff" stroke-opacity=".75" stroke-width=".9" stroke-linejoin="round"/><path d="M-14 0 L14 0 M-4 0 L2 -4 M-4 0 L2 4 M4 0 L8 -3 M4 0 L8 3" stroke="#fff" stroke-opacity=".6" stroke-width=".8" fill="none"/></g>' % (top, bot, ) if False else \
               '<g transform="rotate(%d)"><path d="M-15 0 L-11 -3.6 L-9 -6 L-6 -3.4 L-3 -6.6 L0 -3.4 L3 -6.6 L6 -3.4 L9 -6 L11 -3.6 L15 0 L11 3.6 L9 6 L6 3.4 L3 6.6 L0 3.4 L-3 6.6 L-6 3.4 L-9 6 L-11 3.6 Z" fill="#74D690" stroke="#fff" stroke-opacity=".8" stroke-width=".9" stroke-linejoin="round"/><path d="M-13 0 H13 M-5 0 L-1 -3.6 M-5 0 L-1 3.6 M3 0 L7 -3 M3 0 L7 3" stroke="#fff" stroke-opacity=".6" stroke-width=".8" fill="none" stroke-linecap="round"/></g>' % a
    return ('<g transform="translate(%.1f %.1f) rotate(%d) scale(%.2f)">%s%s<circle cx="-3" cy="2" r="3.6" fill="#E4122E"/><circle cx="3.4" cy="1" r="3.6" fill="#D4102B"/><circle cx="0" cy="-3" r="3.6" fill="#EE2A44"/>'
            '<circle cx="-4" cy="1" r="1.1" fill="#fff" opacity=".8"/><circle cx="2.4" cy="0" r="1.1" fill="#fff" opacity=".8"/><circle cx="-1" cy="-4" r="1.1" fill="#fff" opacity=".8"/></g>') % (cx, cy, rot, s, leaf(-32), leaf(30))


def cane(cx, cy, s, rot=0):
    path = 'M0 22 V-8 C0 -26 22 -26 22 -8'
    return ('<g transform="translate(%.1f %.1f) rotate(%d) scale(%.2f)" fill="none" stroke-linecap="round"><path d="%s" stroke="#B7B7B7" stroke-width="7.4"/><path d="%s" stroke="#fff" stroke-width="6"/>'
            '<path d="%s" stroke="#D4122E" stroke-width="6" stroke-dasharray="3.4 4.6"/><path d="%s" stroke="#fff" stroke-opacity=".55" stroke-width="1.2" transform="translate(-1.6 0)"/></g>') % (cx, cy, rot, s, path, path, path, path)


def _tile(inner, w=160, h=160):
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>' % (w, h, w, h, inner)


def wrap(n):
    if n == 1:   # red paper, white snowflakes
        return _tile(snowflake(40, 40, 24, 0) + snowflake(120, 120, 24, 30) + snowflake(120, 34, 13, 15, op=.7) + snowflake(36, 124, 13, 40, op=.7) +
                     '<g fill="#fff" fill-opacity=".55"><circle cx="80" cy="80" r="2"/><circle cx="80" cy="10" r="1.4"/><circle cx="10" cy="80" r="1.4"/><circle cx="150" cy="80" r="1.4"/><circle cx="80" cy="150" r="1.4"/></g>')
    if n == 2:   # green paper, faceted gold stars
        return _tile(star8(40, 40, 18, 'a') + star8(120, 120, 18, 'b') + star8(120, 40, 9, 'c') + star8(40, 120, 9, 'd') +
                     '<g fill="#F6D77A" fill-opacity=".6"><circle cx="80" cy="80" r="2"/><circle cx="80" cy="8" r="1.5"/><circle cx="8" cy="80" r="1.5"/><circle cx="152" cy="80" r="1.5"/><circle cx="80" cy="152" r="1.5"/></g>')
    if n == 3:   # red paper, candy canes and little stars
        return _tile(cane(38, 52, 1.0, -14) + cane(118, 112, 1.0, 14) + star8(120, 36, 8, 'e') + star8(38, 128, 8, 'f') + '<g fill="#fff" fill-opacity=".5"><circle cx="80" cy="80" r="2"/><circle cx="80" cy="8" r="1.4"/><circle cx="8" cy="80" r="1.4"/></g>')
    return _tile(holly(40, 44, 1.15, -20) + holly(120, 118, 1.15, 160) + snowflake(120, 38, 11, 10, op=.7) + snowflake(38, 122, 11, 20, op=.7))


def paper():
    """400 x 400 seamless wallpaper: hand-drawn motifs, each with a faint tint of its own"""
    random.seed(3)
    TINT = ['#F4F8FF', '#9CC8F0', '#C9A8F0', '#F2A6B8', '#9DE0C0', '#F6D77A', '#FFB48A']
    def tinted(kind, tint, k):
        u = 'm%d' % k
        if kind == 'flake':
            return D_flake(tint)
        if kind == 'star':
            return D.star5(u, 64, 64, 56)
        if kind == 'sock':
            return _stocking(60, 22, tint, '#fff', u, 0).replace('scale(.8)', 'scale(1.6)')
        if kind == 'bell':
            return D.bell(u, 64, 96, 80)
        if kind == 'tree':
            return D.mini_pine(64, 120, 110, 80, fill=tint, snow=True)
        if kind == 'gift':
            b, l, rb, kd = D.GIFTS[k % 7]
            return D.gift(u, 24, 24, 80, 84, b, l, rb, kd)
        if kind == 'deer':
            return '<g transform="translate(14 36) scale(1.3)">' + D.deer(u) + '</g>'
        if kind == 'holly':
            return holly(64, 64, 3.2, 0)
        if kind == 'cane':
            return cane(40, 78, 2.4, 0)
        if kind == 'sparkle':
            return D.sparkle(64, 64, 52, tint)
        if kind == 'snowman':
            return D.snowman(64, 118, 6.5)
    def D_flake(t):
        return snowflake(64, 64, 58, 0, stroke=t, op=1, w=4.2)
    kinds = ['flake', 'star', 'flake', 'sock', 'flake', 'bell', 'tree', 'flake', 'gift', 'sparkle', 'flake', 'holly', 'deer', 'flake', 'cane', 'snowman', 'flake', 'star', 'sock', 'tree', 'flake', 'gift', 'bell', 'flake', 'sparkle']
    # tint = soft colour per motif; the whole sheet stays faint
    tints = [TINT[(n * 3 + 1) % len(TINT)] for n in range(len(kinds))]
    symbols, uses = [], []
    cols, rows, cell, i = 5, 5, 80, 0
    for r in range(rows):
        for c in range(cols):
            kd = kinds[i]; tn = tints[i]
            symbols.append('<symbol id="s%d" viewBox="0 0 128 128" overflow="visible">%s</symbol>' % (i, tinted(kd, tn, i)))
            size = random.choice([46, 54, 62]) if kd != 'flake' else random.choice([52, 64, 76])
            x = c * cell + (cell - size) / 2 + random.uniform(-8, 8) + (cell / 2 if r % 2 else 0)
            y = r * cell + (cell - size) / 2 + random.uniform(-8, 8)
            rot = random.choice([-24, -12, 0, 12, 24]) if kd not in ('flake', 'star') else random.choice([0, 15, 30, 45])
            for dx in (0, -400, 400):
                xx = x + dx
                if -size < xx < 400:
                    uses.append('<use href="#s%d" x="%.1f" y="%.1f" width="%d" height="%d" transform="rotate(%d %.1f %.1f)"/>' % (i, xx, y, size, size, rot, xx + size / 2, y + size / 2))
            i += 1
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400" viewBox="0 0 400 400"><defs>%s</defs><g opacity=".2">%s</g></svg>') % (''.join(symbols), ''.join(uses))


# ---------------------------------------------------------------- pine forest strip (360 x 130)
def _pine(cx, base, h, w, fill, snow):
    o = []
    n = 5
    for j in range(n):
        y1 = base - h * (j / n) * .72 - h * .06
        y0 = y1 - h * .42
        ww = w * (1 - j * .16) / 2
        o.append('<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f L%.1f %.1f L%.1f %.1f L%.1f %.1f Z" fill="%s"/>' % (cx, y0, cx + ww, y1, cx + ww * .55, y1 - h * .03, cx, y1 + h * .02, cx - ww * .55, y1 - h * .03, cx - ww, y1, fill))
        o.append('<path d="M%.1f %.1f L%.1f %.1f Q%.1f %.1f %.1f %.1f Q%.1f %.1f %.1f %.1f Z" fill="%s" opacity=".85"/>' % (cx, y0, cx + ww * .62, y0 + (y1 - y0) * .62, cx + ww * .3, y0 + (y1 - y0) * .5, cx, y0 + (y1 - y0) * .66, cx - ww * .3, y0 + (y1 - y0) * .5, cx - ww * .62, y0 + (y1 - y0) * .62, snow))
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (cx - 2.5, base - h * .08, 5, h * .1, fill))
    return ''.join(o)


def forest():
    random.seed(5)
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="360" height="130" viewBox="0 0 360 130"><defs><linearGradient id="fg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0E3A24"/><stop offset="1" stop-color="#082A19"/></linearGradient></defs>']
    for cx, h in [(20, 70), (62, 84), (104, 66), (150, 90), (196, 72), (238, 82), (282, 64), (326, 78), (360, 70), (0, 70)]:
        o.append(_pine(cx, 128, h, h * .62, '#0C3220', '#7FA39A'))
    for cx, h in [(40, 108), (90, 120), (128, 100), (176, 124), (218, 106), (262, 118), (304, 102), (348, 114)]:
        o.append(_pine(cx, 134, h, h * .66, '#05190F', '#DCEBFF'))
    o.append('</svg>')
    return ''.join(o)


# ---------------------------------------------------------------- snow globe (viewBox 76 x 90)
def globe():
    o = ['<svg viewBox="0 0 76 90" width="76" height="90"><defs>'
         '<radialGradient id="gG" cx=".35" cy=".3" r=".9"><stop offset="0" stop-color="#E8F4FF" stop-opacity=".55"/><stop offset=".6" stop-color="#9CC8F0" stop-opacity=".25"/><stop offset="1" stop-color="#5E8FC8" stop-opacity=".5"/></radialGradient>'
         '<linearGradient id="gIn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0B1E4A"/><stop offset="1" stop-color="#2E5CA6"/></linearGradient>'
         '<linearGradient id="gBase" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#A5142C"/><stop offset=".55" stop-color="#7A0E1C"/><stop offset="1" stop-color="#4A0812"/></linearGradient>'
         '<linearGradient id="gGold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FBE9A0"/><stop offset=".5" stop-color="#D9AE38"/><stop offset="1" stop-color="#8F6410"/></linearGradient>'
         '<clipPath id="gC"><circle cx="38" cy="36" r="31"/></clipPath></defs>']
    # base: pedestal with gold rim and plaque
    o.append('<path d="M10 88 C8 76 14 68 22 66 H54 C62 68 68 76 66 88Z" fill="url(#gBase)" stroke="#2E050B" stroke-width="1"/>')
    o.append('<path d="M14 70 C24 62 52 62 62 70 C60 74 16 74 14 70Z" fill="url(#gGold)" stroke="#6B4A0C" stroke-width=".8"/>')
    o.append('<rect x="26" y="77" width="24" height="7" rx="2" fill="url(#gGold)"/><path d="M30 80.5 H46" stroke="#6B4A0C" stroke-width="1" stroke-linecap="round" stroke-dasharray="1.5 2"/>')
    # glass interior
    o.append('<circle cx="38" cy="36" r="31" fill="url(#gIn)"/><g clip-path="url(#gC)">')
    o.append('<g fill="#FFF3B8"><circle cx="22" cy="14" r=".9"/><circle cx="52" cy="12" r=".8"/><circle cx="58" cy="26" r=".7"/><circle cx="16" cy="28" r=".7"/></g>')
    o.append(D.moon('gm', 51, 15, 7))
    o.append('<path d="M5 58 C18 48 30 54 40 50 C52 46 62 52 72 48 V70 H5Z" fill="#fff"/><path d="M5 62 C20 56 34 60 46 57 C56 55 64 58 72 56 V70 H5Z" fill="#DCE8F8"/>')
    o.append(D.mini_pine(21, 52, 22, 14) + D.mini_pine(34, 54, 30, 18) + D.snowman(53, 55, 1.15))
    # flakes inside (swirl on shake)
    fl = [(18, 20), (30, 12), (46, 18), (56, 30), (24, 38), (40, 28), (52, 44), (14, 46), (34, 44), (60, 18)]
    o.append('<g class="gfl" fill="#fff">' + ''.join('<circle cx="%d" cy="%d" r="%.1f"/>' % (x, y, 1 + (i % 3) * .4) for i, (x, y) in enumerate(fl)) + '</g>')
    o.append('</g>')
    # glass shell + highlights
    o.append('<circle cx="38" cy="36" r="31" fill="url(#gG)" stroke="#E8F4FF" stroke-opacity=".8" stroke-width="1.4"/>')
    o.append('<path d="M16 24 C18 14 26 8 34 7" fill="none" stroke="#fff" stroke-opacity=".9" stroke-width="2.6" stroke-linecap="round"/><path d="M60 52 C57 58 52 62 46 64" fill="none" stroke="#fff" stroke-opacity=".45" stroke-width="1.6" stroke-linecap="round"/>')
    o.append('<path d="M8 70 H68" stroke="url(#gGold)" stroke-width="3" stroke-linecap="round"/>')
    o.append('</svg>')
    return ''.join(o)


if __name__ == '__main__':
    import sys
    out = HERE.parent.parent / 'xmas'
    for n,f in (('sleigh',sleigh),('tree',tree),('fire',fireplace),('win',window),('bow',bow),('globe',globe),('forest',forest),('paper',paper),('wrap1',lambda:wrap(1)),('wrap2',lambda:wrap(2)),('wrap3',lambda:wrap(3)),('wrap4',lambda:wrap(4))):
        (out / ('_prev_%s.svg' % n)).write_text(f().replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" ', 1))
    print('ok')
