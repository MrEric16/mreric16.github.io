"""Richer fireplace and Christmas tree (replaces the first, simpler drawings). Everything is static vector art:
generated brick, bark, needles, knit and wood grain; glass baubles with reflections; brass candlesticks; marble surround."""
import math, re, random, sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import art, draw as D


def _f(v):
    return ('%.1f' % v).rstrip('0').rstrip('.')


# ====================================================================== TREE (viewBox 120 x 240)
TIERS = [(60, 26, 70, 22), (60, 48, 100, 31), (60, 76, 130, 40), (60, 106, 158, 49), (60, 136, 188, 59)]
NEEDLE = ['#0E5A2B', '#157A3A', '#1D9549', '#2DAF5C', '#0A4524', '#3FC070']


def _needles(rnd):
    groups = {c: [] for c in NEEDLE}
    frost = []
    for ti, (cx, y0, y1, w) in enumerate(TIERS):
        rows = 4 + ti
        for r in range(rows):
            fy = (r + .6) / rows
            y = y0 + (y1 - y0) * (.14 + .82 * fy)
            hw = w * (.18 + .82 * fy) * .96
            for sd in (-1, 1):
                drop = hw * .26
                n = int(hw / 1.5)
                for k in range(n):
                    t = .06 + .94 * k / max(1, n - 1)
                    bx = cx + sd * hw * t
                    by = y + drop * t ** 1.3
                    for _ in range(2):
                        a = math.radians(rnd.uniform(22, 78))
                        L = rnd.uniform(4.5, 8.5) * (.7 + .5 * (ti / 4.0))
                        dx, dy = sd * math.cos(a) * L, math.sin(a) * L
                        # brightness: upper surface of a tier lit, under-edge dark; left side catches the fire's warm light
                        lit = (1 - fy) * .55 + (.25 if sd < 0 else 0) + rnd.uniform(-.2, .25)
                        idx = max(0, min(5, int(lit * 6)))
                        c = [4, 0, 1, 2, 3, 5][idx]
                        groups[NEEDLE[c]].append('M%s %sl%s %s' % (_f(bx), _f(by), _f(dx), _f(dy)))
                        if fy < .45 and rnd.random() < .22:
                            frost.append((bx + dx * .8, by + dy * .5))
    return groups, frost


def _ball(uid, x, y, r, col):
    """glass bauble: base colour, window reflection, rim light, gold cap and loop"""
    c1, c2, c3 = col
    return ('<defs><radialGradient id="%s" cx=".35" cy=".32" r=".85"><stop offset="0" stop-color="%s"/><stop offset=".55" stop-color="%s"/><stop offset="1" stop-color="%s"/></radialGradient></defs>'
            '<circle cx="%s" cy="%s" r="%s" fill="url(#%s)"/>'
            '<path d="M%s %s a%s %s 0 0 0 %s %s" fill="none" stroke="#fff" stroke-opacity=".22" stroke-width=".7"/>'
            '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="#fff" fill-opacity=".85" transform="rotate(-30 %s %s)"/>'
            '<circle cx="%s" cy="%s" r="%s" fill="#fff" fill-opacity=".35"/>'
            '<rect x="%s" y="%s" width="%s" height="%s" rx=".5" fill="#D9B13C"/><path d="M%s %s a1.1 1.1 0 1 1 1.4 0" fill="none" stroke="#D9B13C" stroke-width=".5"/>') % (
        uid, c1, c2, c3, _f(x), _f(y), _f(r), uid,
        _f(x - r * .7), _f(y + r * .55), _f(r * .9), _f(r * .9), _f(r * 1.3), _f(r * .1),
        _f(x - r * .38), _f(y - r * .42), _f(r * .26), _f(r * .14), _f(x - r * .38), _f(y - r * .42),
        _f(x + r * .35), _f(y + r * .4), _f(r * .12),
        _f(x - r * .28), _f(y - r - 1.4), _f(r * .56), '1.5', _f(x - .7), _f(y - r - 1.2))


BALLS = {'ruby': ('#FF8A8A', '#D4122E', '#6A0816'), 'gold': ('#FFF3B0', '#E2B73C', '#7A5410'), 'sapph': ('#B5DCFF', '#2F7BD6', '#10346A'),
         'silver': ('#FFFFFF', '#C9D1DE', '#6A7384'), 'emer': ('#9AF0B8', '#18A24E', '#0A4A24'), 'plum': ('#E6B5FF', '#9A48D0', '#40176A')}


def _swag(x0, y0, x1, y1, sag):
    return 'M%s %s Q%s %s %s %s' % (_f(x0), _f(y0), _f((x0 + x1) / 2), _f((y0 + y1) / 2 + sag), _f(x1), _f(y1))


def tree():
    rnd = random.Random(21)
    o = ['<svg class="xm-tree" viewBox="0 0 120 240" preserveAspectRatio="xMidYMax meet"><defs>'
         '<linearGradient id="t2Base" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0C4E27"/><stop offset=".5" stop-color="#0A3E20"/><stop offset="1" stop-color="#062A15"/></linearGradient>'
         '<linearGradient id="t2Under" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset=".7" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#021208" stop-opacity=".55"/></linearGradient>'
         '<linearGradient id="t2Warm" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FF9A3C" stop-opacity=".28"/><stop offset=".45" stop-color="#FF9A3C" stop-opacity="0"/></linearGradient>'
         '<radialGradient id="t2Lh"><stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop offset=".25" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
         '<linearGradient id="t2Fur" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#D5D9E4"/></linearGradient></defs>']
    # trunk + skirt
    o.append('<rect x="53" y="176" width="14" height="30" fill="#4A2C14"/>')
    # silhouette tiers, dark base then needle texture
    for (cx, y0, y1, w) in reversed(TIERS):
        n = int(w / 7) + 2
        d = art._tier(cx, y0, y1 + 2, w, n, 't')
        o.append('<path d="%s" fill="url(#t2Base)" stroke="#031A0C" stroke-width="1"/>' % d)
        o.append('<path d="%s" fill="url(#t2Under)"/>' % d)
        g, fr = None, None
    groups, frost = _needles(rnd)
    for c in NEEDLE:
        o.append('<path d="%s" stroke="%s" stroke-width=".9" stroke-linecap="round" fill="none"/>' % (''.join(groups[c]), c))
    o.append('<g fill="#fff" fill-opacity=".7">' + ''.join('<circle cx="%s" cy="%s" r=".55"/>' % (_f(x), _f(y)) for (x, y) in frost[:140]) + '</g>')
    # warm fire-light on the left side
    for (cx, y0, y1, w) in TIERS:
        o.append('<path d="%s" fill="url(#t2Warm)"/>' % art._tier(cx, y0, y1 + 2, w, int(w / 7) + 2, 't'))
    # tinsel garlands: gold rope with glints, two strands
    for k, (cx, y0, y1, w) in enumerate(TIERS):
        yy = y1 - 7
        x0, x1 = 60 - w * .88, 60 + w * .88
        yo = yy - 20 * (w / 58)
        d = _swag(x0, yo, x1, yo, 30 * (w / 58) + 8)
        o.append('<path d="%s" fill="none" stroke="#7A5410" stroke-width="3.4" stroke-linecap="round" opacity=".55" transform="translate(0 .9)"/>' % d)
        o.append('<path d="%s" fill="none" stroke="#E6C050" stroke-width="2.6" stroke-linecap="round"/>' % d)
        o.append('<path d="%s" fill="none" stroke="#FFF6C8" stroke-width=".9" stroke-dasharray="1 2.6" stroke-linecap="round"/>' % d)
    # ribbon bows and candy canes
    o.append('<defs>' + D._shade('t2b') + '</defs>')
    for (x, y, s) in [(60, 52, .5), (36, 112, .6), (84, 138, .6), (46, 170, .6)]:
        o.append(D._bow(x, y, s, '#C8102E', 't2b'))
    for (x, y, rot) in [(78, 86, 12), (42, 140, -10), (70, 166, 8)]:
        o.append(art.cane(x, y, .3, rot))
    # glass baubles
    place = [(52, 66, 'ruby', 4.4), (70, 70, 'gold', 4), (44, 96, 'sapph', 4.8), (76, 100, 'ruby', 4.8), (58, 116, 'silver', 4.6), (34, 126, 'gold', 5), (84, 128, 'plum', 5),
             (60, 144, 'ruby', 5.2), (28, 158, 'silver', 5), (92, 160, 'sapph', 5.2), (46, 176, 'emer', 5), (74, 178, 'gold', 5.2), (62, 94, 'emer', 4), (52, 146, 'sapph', 4.4), (40, 84, 'plum', 3.6), (68, 124, 'sapph', 4)]
    for i, (x, y, c, r) in enumerate(place):
        o.append(_ball('t2k%d' % i, x, y, r, BALLS[c]))
    # lights: bulbs with halos
    cols = ['#FF5A4A', '#FFD84A', '#5CE08A', '#FFF0B0', '#6AB4FF']
    for i in range(30):
        ti = rnd.randrange(5)
        cx, y0, y1, w = TIERS[ti]
        fy = rnd.uniform(.35, .95)
        y = y0 + (y1 - y0) * fy
        x = cx + rnd.uniform(-1, 1) * w * (.1 + .85 * fy)
        c = cols[i % 5]
        o.append('<g class="l%d"><circle cx="%s" cy="%s" r="4" fill="%s" opacity=".26"/><circle cx="%s" cy="%s" r="2" fill="%s"/><circle cx="%s" cy="%s" r=".8" fill="#fff"/></g>' % (
            i % 3, _f(x), _f(y), c, _f(x), _f(y), c, _f(x - .5), _f(y - .5)))
    # tree topper: faceted gold star with rays
    rays = ''.join('<path d="M60 19 L%s %s" stroke="#FFF3B0" stroke-opacity=".7" stroke-width=".8"/>' % (_f(60 + 24 * math.cos(math.radians(a))), _f(19 + 24 * math.sin(math.radians(a)))) for a in range(-165, -10, 30))
    halo = ('<defs><radialGradient id="t2Halo"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".45" stop-color="#FFF1B0" stop-opacity=".85"/><stop offset="1" stop-color="#FFD54A" stop-opacity="0"/></radialGradient></defs>'
            '<circle cx="60" cy="19" r="34" fill="url(#t2Halo)"/>')
    o.append('<g class="xm-star">' + halo + rays + D.star5('t2s', 60, 19, 16) + '<circle cx="60" cy="19" r="9" fill="#FFFFFF" opacity=".95"/></g>')
    # tree skirt (white fur, red trim) and the presents
    o.append('<ellipse cx="60" cy="208" rx="58" ry="12" fill="#7A0A1B"/><ellipse cx="60" cy="206" rx="56" ry="10.5" fill="url(#t2Fur)"/><ellipse cx="60" cy="206" rx="40" ry="6.5" fill="#C8102E" opacity=".35"/>')
    gifts = [(20, 196, 22, 26, 3, -3), (74, 195, 22, 28, 2, 4), (47, 200, 22, 24, 5, 0), (6, 211, 30, 24, 0, -3), (37, 215, 24, 21, 1, 2), (62, 211, 28, 25, 4, -2), (91, 209, 22, 26, 6, 4)]
    for (x, y, w, h, k, rot) in gifts:
        b, l, rb, kd = D.GIFTS[k]
        o.append(D.gift('t2g%d' % x, x, y, w, h, b, l, rb, kd, rot))
    o.append('</svg>')
    return ''.join(o)


# ====================================================================== FIREPLACE (viewBox 120 x 240)
def _bricks(rnd, x0, x1, y0, y1, bw=20, bh=9, gap=1.2, pal=None, uidshade=True):
    pal = pal or ['#8E3B2B', '#9B4431', '#A24C37', '#873828', '#94402F', '#A85540', '#7F3426', '#B05A42']
    r, hi, sh = [], [], []
    row = 0
    y = y0
    while y < y1:
        off = (bw / 2.0) if row % 2 else 0
        x = x0 - off
        while x < x1:
            xa, xb = max(x, x0), min(x + bw - gap, x1)
            if xb - xa > 2:
                r.append('<rect x="%s" y="%s" width="%s" height="%s" rx=".8" fill="%s"/>' % (_f(xa), _f(y), _f(xb - xa), _f(bh), rnd.choice(pal)))
                hi.append('M%s %sH%s' % (_f(xa + .6), _f(y + .5), _f(xb - .6)))
                sh.append('M%s %sH%s' % (_f(xa + .6), _f(y + bh - .4), _f(xb - .6)))
            x += bw
        y += bh + gap
        row += 1
    return ''.join(r) + '<path d="%s" stroke="#fff" stroke-opacity=".16" stroke-width=".8" fill="none"/><path d="%s" stroke="#000" stroke-opacity=".3" stroke-width=".9" fill="none"/>' % (''.join(hi), ''.join(sh))


def _stocking(uid, x, y, body, trim, rot=0, sx=.8, sy=.64):
    sock = 'M-7 0 H7 V26 C7 32 18 36 18 46 C18 54 12 58 5 58 H-4 C-12 58 -14 52 -12 46 L-7 30 Z'
    ribs = ''.join('<path d="M%d -2 V60" stroke="#000" stroke-opacity=".16" stroke-width=".9"/>' % i for i in range(-8, 19, 3))
    return ('<g transform="translate(%s %s) rotate(%s) scale(%s %s)"><defs><clipPath id="%sc"><path d="%s"/></clipPath>'
            '<linearGradient id="%sg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".28"/><stop offset=".4" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".4"/></linearGradient>'
            '<linearGradient id="%sf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#D2D6E2"/></linearGradient></defs>'
            '<path d="%s" fill="%s"/><g clip-path="url(#%sc)">%s<path d="M7 30 C14 33 19 38 19 48 C14 44 10 42 7 42Z" fill="%s"/><path d="M-13 44 C-8 48 -4 48 2 50 C8 52 14 52 19 46 V60 H-13Z" fill="%s"/>'
            '<path d="M-10 52 H14" stroke="#000" stroke-opacity=".15" stroke-width=".8" stroke-dasharray="2 2"/></g><path d="%s" fill="url(#%sg)"/>'
            '<path d="M-10 -3 H10 V6 q-2 3.4 -4 0 q-2 3.4 -4 0 q-2 3.4 -4 0 q-2 3.4 -4 0 q-2 3.4 -4 0 Z" fill="url(#%sf)" stroke="#B8BCCB" stroke-width=".6"/>'
            '<path d="M-8 1 q2 -2 4 0 M0 1 q2 -2 4 0" stroke="#B8BCCB" stroke-width=".6" fill="none"/>'
            '<path d="M-7 -3 q0 -6 4 -6" stroke="#D9B13C" stroke-width="1.4" fill="none" stroke-linecap="round"/></g>') % (
        x, y, rot, sx, sy, uid, sock, uid, uid, sock, body, uid, ribs, trim, trim, sock, uid, uid)


def _candlestick(uid, cx, base, ph):
    """brass candlestick with an ivory candle (drips) and a glowing flame; ph = candle height"""
    b = base
    top = b - 13 - ph            # candle top
    fl = top - 3                 # flame base
    return (f'<defs><linearGradient id="{uid}b" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8F6410"/><stop offset=".35" stop-color="#FFE9A0"/><stop offset=".7" stop-color="#C79A26"/><stop offset="1" stop-color="#7A5410"/></linearGradient>'
            f'<linearGradient id="{uid}w" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff"/><stop offset=".5" stop-color="#F4EBD3"/><stop offset="1" stop-color="#B9AE92"/></linearGradient>'
            f'<radialGradient id="{uid}h"><stop offset="0" stop-color="#FFC060" stop-opacity=".7"/><stop offset="1" stop-color="#FFC060" stop-opacity="0"/></radialGradient></defs>'
            f'<ellipse cx="{cx}" cy="{b-1}" rx="6.5" ry="1.8" fill="url(#{uid}b)"/>'
            f'<path d="M{cx-2.6} {b-2} C{cx-1} {b-6} {cx-3} {b-8} {cx-1.4} {b-13} H{cx+1.4} C{cx+3} {b-8} {cx+1} {b-6} {cx+2.6} {b-2}Z" fill="url(#{uid}b)"/>'
            f'<ellipse cx="{cx}" cy="{b-8.4}" rx="2.6" ry="1" fill="url(#{uid}b)"/><ellipse cx="{cx}" cy="{b-5.2}" rx="2.2" ry=".9" fill="url(#{uid}b)"/><ellipse cx="{cx}" cy="{b-13}" rx="4.4" ry="1.4" fill="url(#{uid}b)"/>'
            f'<rect x="{cx-3}" y="{top}" width="6" height="{ph}" rx="1" fill="url(#{uid}w)"/>'
            f'<path d="M{cx-1.6} {top} q1.2 4 0 6 q-1.2 -1 0 -6z M{cx+1.4} {top} q.9 3 0 4.5 q-.9 -1 0 -4.5z" fill="#fff" fill-opacity=".9"/>'
            f'<path d="M{cx} {top} V{fl}" stroke="#3A2A20" stroke-width=".8"/>'
            f'<g class="{ph_cls(uid)}"><circle cx="{cx}" cy="{fl-5}" r="10" fill="url(#{uid}h)"/>'
            f'<path d="M{cx} {fl-11} Q{cx-3.4} {fl-5} {cx} {fl-.6} Q{cx+3.4} {fl-5} {cx} {fl-11}Z" fill="#FF9A1E"/>'
            f'<path d="M{cx} {fl-7} Q{cx-1.6} {fl-3.6} {cx} {fl-1.4} Q{cx+1.6} {fl-3.6} {cx} {fl-7}Z" fill="#FFF0A0"/></g>')


def ph_cls(uid):
    return 'l1' if uid.endswith('1') else 'l2'


def _bell(uid, cx, base):
    return ('<defs><linearGradient id="%sb" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#7A5410"/><stop offset=".3" stop-color="#FFF0B0"/><stop offset=".55" stop-color="#D9AE38"/><stop offset="1" stop-color="#6B4A0C"/></linearGradient></defs>'
            '<g transform="translate(%s %s)"><path d="M-9 0 C-9 -2 -8 -3 -7 -4 C-6 -10 -5 -19 0 -19 C5 -19 6 -10 7 -4 C8 -3 9 -2 9 0 Z" fill="url(#%sb)" stroke="#5A3E08" stroke-width=".6"/>'
            '<path d="M-7.4 -5.4 C-3 -3.8 3 -3.8 7.4 -5.4 M-6.6 -9.6 C-2.4 -8 2.4 -8 6.6 -9.6" fill="none" stroke="#5A3E08" stroke-opacity=".5" stroke-width=".6"/>'
            '<path d="M-4.6 -16 C-5.4 -11 -5.4 -6 -6.2 -3" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="1.2" stroke-linecap="round"/>'
            '<ellipse cx="0" cy=".2" rx="9" ry="1.5" fill="#E2B73C" stroke="#5A3E08" stroke-width=".5"/><circle cx="0" cy="-19.4" r="1.6" fill="none" stroke="#D9AE38" stroke-width="1"/></g>') % (uid, _f(cx), _f(base), uid)


def _deer_figure(uid, x, base):
    """porcelain reindeer figurine: one-piece silhouette, glaze shading, gold antlers/hooves/collar, plinth (~36 x 42)"""
    body = ('M-12.5 -15.5 C-9 -18.2 -2 -17.8 3 -17.2 C5.6 -17 7 -19.4 8.4 -23 C9.4 -26 10.4 -28.4 12 -30 '
            'C14 -31.8 17.2 -30.6 20 -28.6 C21.6 -27.6 22.2 -26.4 21 -25.7 C19.4 -24.9 17.4 -25.5 15.4 -25.1 '
            'C13.4 -24.5 12.4 -22.4 11.8 -19.8 C11.2 -17.4 10.6 -15 10 -13 L10.5 -1.2 L10.7 0 L7.3 0 L7.2 -1.2 L6.9 -11.4 '
            'C4.6 -11.8 1.8 -12 -1 -11.6 C-3 -11 -4.6 -7.6 -5.1 -4 L-5.2 0 L-8.3 0 L-8.1 -1.2 C-8.3 -3.6 -9.2 -6 -10.4 -8.4 C-12.6 -10.6 -14.2 -13 -12.5 -15.5 Z')
    return ('<defs><linearGradient id="%(u)sp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".55" stop-color="#EEF0F7"/><stop offset="1" stop-color="#B4B9CC"/></linearGradient>'
            '<linearGradient id="%(u)sf" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8E93AC" stop-opacity=".55"/><stop offset=".35" stop-color="#8E93AC" stop-opacity="0"/><stop offset=".8" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#8E93AC" stop-opacity=".35"/></linearGradient>'
            '<linearGradient id="%(u)sg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFF0B0"/><stop offset=".5" stop-color="#D9AE38"/><stop offset="1" stop-color="#8F6410"/></linearGradient>'
            '<radialGradient id="%(u)sn"><stop offset="0" stop-color="#FF6A6A"/><stop offset="1" stop-color="#C40F2A"/></radialGradient></defs>'
            '<g transform="translate(%(x)s %(y)s)">'
            # plinth
            '<ellipse cx="0" cy="3.2" rx="16" ry="2.6" fill="#8F6410"/><path d="M-16 1.6 V3.2 A16 2.6 0 0 0 16 3.2 V1.6Z" fill="url(#%(u)sg)"/><ellipse cx="0" cy="1.6" rx="16" ry="2.6" fill="url(#%(u)sg)"/><ellipse cx="0" cy="1.2" rx="13.4" ry="1.9" fill="#F6E7B8" opacity=".5"/>'
            # far legs
            '<path d="M3.8 -12 L4 -1.2 M-1.2 -12 L-1.6 -1.2" stroke="#C9CDDC" stroke-width="2.7" stroke-linecap="round" fill="none"/>'
            '<path d="M-14.4 -15.6 C-16.4 -16.6 -16.8 -14 -15.2 -13.2 C-14 -13 -13.2 -14 -12.8 -14.6Z" fill="#fff" stroke="#C9CDDC" stroke-width=".4"/>'
            # body
            '<path d="%(b)s" fill="url(#%(u)sp)"/><path d="%(b)s" fill="url(#%(u)sf)"/>'
            '<path d="%(b)s" fill="none" stroke="#9CA2BA" stroke-width=".5" stroke-linejoin="round"/>'
            # hooves
            '<path d="M7.2 -1.6 H10.5 L10.7 0 H7.3Z M-8.3 -1.6 H-5.2 L-5.2 0 H-8.4Z" fill="url(#%(u)sg)"/>'
            '<path d="M3.2 -2 H5 V-.3 H3.2Z M-2.4 -2 H-.7 V-.3 H-2.4Z" fill="#B8902C"/>'
            # gold collar + dotted trim
            '<path d="M8.8 -22.6 C10.6 -21.8 12.4 -22 13.6 -23" fill="none" stroke="url(#%(u)sg)" stroke-width="1.6" stroke-linecap="round"/>'
            '<path d="M-9 -15.6 C-5 -17.2 0 -16.8 4 -16.4" fill="none" stroke="url(#%(u)sg)" stroke-width=".7" stroke-dasharray="1 1.3" stroke-linecap="round"/>'
            # ear, cheek, eye, nose
            '<path d="M11.6 -29.4 C9.6 -31.8 8.6 -32.4 8.2 -31.4 C8 -30 9.6 -28.6 11.4 -28.2Z" fill="#fff" stroke="#9CA2BA" stroke-width=".4"/><path d="M10.4 -29.4 C9.6 -30.4 9 -30.6 8.9 -30.2" stroke="#E9A8B4" stroke-width=".6" fill="none"/>'
            '<ellipse cx="16.2" cy="-27" rx="1.5" ry="1" fill="#F4A9B6" opacity=".55"/>'
            '<ellipse cx="15.6" cy="-28.4" rx=".75" ry=".9" fill="#1c1c28"/><circle cx="15.3" cy="-28.8" r=".25" fill="#fff"/>'
            '<circle cx="21" cy="-26.3" r="1.35" fill="url(#%(u)sn)"/><circle cx="20.6" cy="-26.8" r=".4" fill="#fff" opacity=".8"/>'
            # antlers
            '<g fill="none" stroke="url(#%(u)sg)" stroke-linecap="round" stroke-width="1.15">'
            '<path d="M13.2 -30.6 C11.6 -34 11.8 -37.4 14.2 -40.4 M12.6 -33.4 C10.6 -34.2 9.4 -35.8 9.2 -37.6 M13.2 -36.4 C15.2 -36.6 16.8 -37.8 17.4 -39.6 M14 -39 C12.8 -40 12.6 -41.4 13 -42.4"/>'
            '<path d="M15.2 -30.8 C15 -34 16.6 -36.8 19 -38.4" stroke-width=".9" opacity=".75"/></g>'
            # gloss
            '<path d="M-8 -17 C-4 -18 0 -17.8 3 -17.4" fill="none" stroke="#fff" stroke-width="1.3" stroke-linecap="round" opacity=".9"/>'
            '<path d="M9.4 -23.6 C10 -25.6 10.8 -27.4 11.8 -28.6" fill="none" stroke="#fff" stroke-width="1" stroke-linecap="round" opacity=".85"/>'
            '</g>') % dict(u=uid, x=_f(x), y=_f(base), b=body)


def _nutcracker(uid, x, base, sc=1, plinth=True):
    """ballet-style nutcracker soldier: tall black shako, red coat with gold braid, white moustache and beard, black boots (~22 x 48)"""
    d = dict(u=uid, x=_f(x), y=_f(base), sc=_f(sc))
    return ('<defs><linearGradient id="%(u)sr" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#F0384E"/><stop offset=".45" stop-color="#D4122E"/><stop offset="1" stop-color="#7E0818"/></linearGradient>'
            '<linearGradient id="%(u)sg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFF0B0"/><stop offset=".5" stop-color="#D9AE38"/><stop offset="1" stop-color="#8F6410"/></linearGradient>'
            '<linearGradient id="%(u)sk" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".6" stop-color="#F1F1F6"/><stop offset="1" stop-color="#B9BDD0"/></linearGradient>'
            '<linearGradient id="%(u)sb" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#4A4A5A"/><stop offset=".4" stop-color="#1B1B24"/><stop offset="1" stop-color="#0A0A10"/></linearGradient>'
            '<linearGradient id="%(u)sf" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFD9B8"/><stop offset="1" stop-color="#E9A87E"/></linearGradient></defs>'
            '<g transform="translate(%(x)s %(y)s) scale(%(sc)s)" stroke-linejoin="round">'
            # plinth
            + ('<ellipse cx="0" cy="3" rx="13" ry="2.4" fill="#8F6410"/><path d="M-13 1.4 V3 A13 2.4 0 0 0 13 3 V1.4Z" fill="url(#%(u)sg)"/><ellipse cx="0" cy="1.4" rx="13" ry="2.4" fill="url(#%(u)sg)"/><ellipse cx="0" cy="1" rx="10.6" ry="1.7" fill="#F6E7B8" opacity=".5"/>' if plinth else '<ellipse cx="0" cy="0.4" rx="10" ry="2" fill="#000" opacity=".28"/>') +
            # boots
            '<path d="M-6.2 -7 H-.6 V-1.6 C-.6 -.4 -.8 0 -2 0 H-7.2 C-7.8 0 -7.6 -1.4 -6.8 -2Z M.6 -7 H6.2 L6.8 -2 C7.6 -1.4 7.8 0 7.2 0 H2 C.8 0 .6 -.4 .6 -1.6Z" fill="url(#%(u)sb)"/>'
            '<path d="M-6.2 -7 H-.6 V-5.6 H-6.2Z M.6 -7 H6.2 V-5.6 H.6Z" fill="url(#%(u)sg)"/>'
            # white trousers
            '<path d="M-6 -15 H6 L6.4 -7 H.5 V-12 H-.5 V-7 H-6.4Z" fill="url(#%(u)sk)" stroke="#AEB3C8" stroke-width=".4"/><path d="M-5 -14 V-8 M5 -14 V-8" stroke="url(#%(u)sg)" stroke-width=".7"/>'
            # arms behind coat
            '<path d="M-8.6 -28 C-10.6 -26 -10.6 -19 -9.6 -15.6 H-6.8 L-6.6 -27Z M8.6 -28 C10.6 -26 10.6 -19 9.6 -15.6 H6.8 L6.6 -27Z" fill="url(#%(u)sr)" stroke="#6A0A18" stroke-width=".4"/>'
            '<circle cx="-8.3" cy="-14.4" r="1.9" fill="url(#%(u)sk)" stroke="#AEB3C8" stroke-width=".3"/><circle cx="8.3" cy="-14.4" r="1.9" fill="url(#%(u)sk)" stroke="#AEB3C8" stroke-width=".3"/>'
            '<path d="M-10 -18 H-7.2 M7.2 -18 H10" stroke="url(#%(u)sg)" stroke-width=".9"/>'
            # coat
            '<path d="M-7 -28 C-8 -24 -7.4 -18 -7.2 -13.6 H7.2 C7.4 -18 8 -24 7 -28 C3 -29.4 -3 -29.4 -7 -28Z" fill="url(#%(u)sr)" stroke="#6A0A18" stroke-width=".4"/>'
            '<path d="M-7.2 -15 H7.2 V-13.2 H-7.2Z" fill="#14141C"/><rect x="-1.9" y="-15.3" width="3.8" height="2.4" rx=".5" fill="url(#%(u)sg)"/><rect x="-1" y="-14.6" width="2" height="1" fill="#14141C"/>'
            '<path d="M-5.6 -26.4 L-.8 -16.4 M5.6 -26.4 L.8 -16.4" stroke="url(#%(u)sg)" stroke-width=".8" stroke-linecap="round"/>'
            '<circle cx="0" cy="-19" r=".9" fill="url(#%(u)sg)"/><circle cx="0" cy="-22" r=".9" fill="url(#%(u)sg)"/><circle cx="0" cy="-25" r=".9" fill="url(#%(u)sg)"/>'
            '<path d="M-5 -22 H-3 M3 -22 H5 M-5.4 -19.4 H-3.4 M3.4 -19.4 H5.4" stroke="url(#%(u)sg)" stroke-width=".6" stroke-linecap="round"/>'
            # epaulettes
            '<path d="M-9.4 -28.6 C-9.4 -30.4 -5.6 -30.6 -5.2 -29 L-5.6 -27.6 H-9.2Z M9.4 -28.6 C9.4 -30.4 5.6 -30.6 5.2 -29 L5.6 -27.6 H9.2Z" fill="url(#%(u)sg)" stroke="#8F6410" stroke-width=".3"/>'
            '<path d="M-9 -27.2 V-25.8 M-7.6 -27.2 V-25.8 M-6.2 -27.2 V-25.8 M9 -27.2 V-25.8 M7.6 -27.2 V-25.8 M6.2 -27.2 V-25.8" stroke="#D9AE38" stroke-width=".6" stroke-linecap="round"/>'
            # collar
            '<path d="M-4.4 -29.6 H4.4 V-27.4 H-4.4Z" fill="url(#%(u)sg)"/>'
            # side hair
            '<path d="M-5.4 -34.6 C-8.2 -35 -8.8 -31 -6.4 -30.4 C-5.4 -30.2 -5 -32 -5.4 -34.6Z M5.4 -34.6 C8.2 -35 8.8 -31 6.4 -30.4 C5.4 -30.2 5 -32 5.4 -34.6Z" fill="url(#%(u)sk)" stroke="#AEB3C8" stroke-width=".3"/>'
            # head
            '<ellipse cx="0" cy="-33.4" rx="5.3" ry="5.4" fill="url(#%(u)sf)" stroke="#B9744E" stroke-width=".35"/>'
            '<circle cx="-3.2" cy="-32.2" r="1.1" fill="#F08A8A" opacity=".55"/><circle cx="3.2" cy="-32.2" r="1.1" fill="#F08A8A" opacity=".55"/>'
            '<path d="M-3.8 -35.2 Q-2.4 -36.1 -1.2 -35.1 M1.2 -35.1 Q2.4 -36.1 3.8 -35.2" stroke="#fff" stroke-width=".9" fill="none" stroke-linecap="round"/>'
            '<circle cx="-2.4" cy="-34.2" r=".7" fill="#16161E"/><circle cx="2.4" cy="-34.2" r=".7" fill="#16161E"/><circle cx="-2.2" cy="-34.45" r=".22" fill="#fff"/><circle cx="2.6" cy="-34.45" r=".22" fill="#fff"/>'
            '<path d="M-.9 -33.4 Q0 -32.2 .9 -33.4" stroke="#C4805A" stroke-width=".5" fill="none"/>'
            # moustache + beard + mouth
            '<path d="M0 -31.7 C-1.6 -32.6 -4.6 -32.4 -5 -30.6 C-5 -29.6 -3.6 -29.8 -2.6 -30.4 C-1.6 -30.8 -.6 -30.4 0 -30.8 C.6 -30.4 1.6 -30.8 2.6 -30.4 C3.6 -29.8 5 -29.6 5 -30.6 C4.6 -32.4 1.6 -32.6 0 -31.7Z" fill="url(#%(u)sk)" stroke="#AEB3C8" stroke-width=".3"/>'
            '<path d="M-3 -29.6 C-1.4 -28.6 1.4 -28.6 3 -29.6" stroke="#5A1A18" stroke-width=".8" fill="none" stroke-linecap="round"/>'
            '<path d="M-3.4 -29 C-4.4 -26.8 -2.6 -25.4 0 -25.2 C2.6 -25.4 4.4 -26.8 3.4 -29 C1.6 -28 -1.6 -28 -3.4 -29Z" fill="url(#%(u)sk)" stroke="#AEB3C8" stroke-width=".3"/>'
            # shako (tall black hat)
            '<path d="M-5.8 -37.2 L-4.3 -47.6 H4.3 L5.8 -37.2 C2 -36.2 -2 -36.2 -5.8 -37.2Z" fill="url(#%(u)sb)" stroke="#000" stroke-width=".3"/>'
            '<path d="M-5.9 -38.4 C-2 -37.4 2 -37.4 5.9 -38.4 L5.7 -36.9 C2 -35.9 -2 -35.9 -5.7 -36.9Z" fill="url(#%(u)sg)"/>'
            '<path d="M-4.4 -46.4 H4.4" stroke="url(#%(u)sg)" stroke-width=".9"/><circle cx="0" cy="-42.2" r="2" fill="url(#%(u)sg)" stroke="#8F6410" stroke-width=".3"/>'
            '<ellipse cx="0" cy="-47.6" rx="4.3" ry="1" fill="#2A2A34"/><path d="M0 -47.6 C-1 -50.4 1 -52 2.6 -51" stroke="#fff" stroke-width="1.6" stroke-linecap="round" fill="none"/><circle cx="2.8" cy="-50.8" r="1.5" fill="url(#%(u)sk)"/>'
            # gloss
            '<path d="M-3.4 -46.4 L-4.2 -38.8" stroke="#fff" stroke-opacity=".35" stroke-width="1" stroke-linecap="round"/><path d="M-5.2 -27 C-5.8 -23 -5.6 -19 -5.4 -16" stroke="#fff" stroke-opacity=".4" stroke-width="1" stroke-linecap="round" fill="none"/>'
            '</g>') % d


def _log(x1, y1, x2, y2, r, k):
    """A split, charred, bark-textured log (side view, cut end with growth rings), lit from below by the coals."""
    rnd = random.Random(ord(k) * 7)
    L = math.hypot(x2 - x1, y2 - y1)
    ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
    g = ['<g transform="translate(%s %s) rotate(%s)">' % (_f(x1), _f(y1), _f(ang))]
    g.append('<rect x="0" y="%s" width="%s" height="%s" rx="%s" fill="url(#f2LogG)"/>' % (_f(-r), _f(L), _f(2 * r), _f(r * .85)))
    g.append('<rect x="0" y="%s" width="%s" height="%s" rx="%s" fill="#000" filter="url(#f2Bk)" opacity=".75"/>' % (_f(-r), _f(L), _f(2 * r), _f(r * .85)))
    for _ in range(9):   # bark fissures
        x = rnd.uniform(2, L - 8); y = rnd.uniform(-r * .8, r * .8); ln = rnd.uniform(5, 13)
        g.append('<path d="M%s %s q%s %s %s %s" stroke="#0E0704" stroke-width="%s" fill="none" stroke-linecap="round" opacity=".8"/>' % (_f(x), _f(y), _f(ln * .4), _f(rnd.uniform(-.8, .8)), _f(ln), _f(rnd.uniform(-1, 1)), _f(rnd.uniform(.4, .9))))
    g.append('<rect x="0" y="%s" width="%s" height="%s" rx="%s" fill="url(#f2LogChar)"/>' % (_f(-r), _f(L), _f(2 * r), _f(r * .85)))
    g.append('<rect x="0" y="%s" width="%s" height="%s" rx="%s" fill="url(#f2LogGlow)"/>' % (_f(-r), _f(L), _f(2 * r), _f(r * .85)))
    for _ in range(3):   # glowing cracks in the char
        x = rnd.uniform(4, L - 16); y = rnd.uniform(-r * .2, r * .7); ln = rnd.uniform(7, 15)
        g.append('<path class="xm-crk c%d" d="M%s %s q%s %s %s %s" stroke="#FF7A1E" stroke-width=".7" fill="none" stroke-linecap="round"/>' % (_ % 3, _f(x), _f(y), _f(ln * .5), _f(rnd.uniform(-1, 1)), _f(ln), _f(rnd.uniform(-.8, .8))))
    # cut end with growth rings and a charred rim
    g.append('<ellipse cx="%s" cy="0" rx="%s" ry="%s" fill="#C79A5F" stroke="#2A160A" stroke-width=".9"/>' % (_f(L), _f(r * .42), _f(r)))
    for q in (.78, .55, .32):
        g.append('<ellipse cx="%s" cy="0" rx="%s" ry="%s" fill="none" stroke="#8A5A2C" stroke-width=".45"/>' % (_f(L), _f(r * .42 * q), _f(r * q)))
    g.append('<ellipse cx="%s" cy="0" rx="%s" ry="%s" fill="#FF6A14" opacity=".18"/><path d="M%s %s L%s %s" stroke="#6E4520" stroke-width=".4"/>' % (_f(L), _f(r * .42), _f(r), _f(L - r * .4), _f(-r * .3), _f(L + r * .4), _f(r * .3)))
    g.append('</g>')
    return ''.join(g)


def _coals():
    return ('<defs><linearGradient id="f2LogG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9A6234"/><stop offset=".35" stop-color="#63401F"/><stop offset=".75" stop-color="#2E1A0E"/><stop offset="1" stop-color="#150A05"/></linearGradient>'
            '<linearGradient id="f2LogChar" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#050302" stop-opacity=".7"/><stop offset=".18" stop-color="#050302" stop-opacity=".05"/><stop offset=".8" stop-color="#050302" stop-opacity=".1"/><stop offset="1" stop-color="#050302" stop-opacity=".55"/></linearGradient>'
            '<linearGradient id="f2LogGlow" x1="0" y1="0" x2="0" y2="1"><stop offset=".45" stop-color="#FF6A14" stop-opacity="0"/><stop offset="1" stop-color="#FF8A24" stop-opacity=".7"/></linearGradient>'
            '<radialGradient id="f2Em"><stop offset="0" stop-color="#FFF2B0"/><stop offset=".35" stop-color="#FF9A2A"/><stop offset="1" stop-color="#E5380C" stop-opacity="0"/></radialGradient>'
            '<filter id="f2Bk" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency=".035 .9" numOctaves="3" seed="4" result="n"/><feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  1.6 0 0 0 -.25"/></filter></defs>'
            '<ellipse cx="60" cy="226.5" rx="31" ry="5.5" fill="#1A0B06"/><ellipse cx="60" cy="226" rx="26" ry="3.6" fill="#E5380C" opacity=".55"/>')


def _embers():
    rnd = random.Random(21)
    o = ['<g>']
    for i in range(46):   # glowing coal chips lying in the bed and between the logs
        x = rnd.uniform(34, 86); y = rnd.uniform(224.6, 228.2); w = rnd.uniform(1.4, 3.6); h = w * rnd.uniform(.55, .9)
        col = rnd.choice(['#FF4A10', '#FF6A14', '#FF8A24', '#FFB347', '#E5380C'])
        pts = [(x - w, y), (x - w * .4, y - h), (x + w * .5, y - h * .8), (x + w, y + h * .1), (x + w * .3, y + h * .7), (x - w * .6, y + h * .6)]
        o.append('<g class="xm-em e%d"><circle cx="%s" cy="%s" r="%s" fill="url(#f2Em)" opacity=".75"/><polygon points="%s" fill="%s"/></g>' % (
            i % 4, _f(x), _f(y), _f(w * 1.9), ' '.join('%s,%s' % (_f(a_), _f(b_)) for a_, b_ in pts), col))
    o.append('</g>')
    return ''.join(o)



def _flames():
    """Layered, slender tongues: white-hot at the base, orange body, tips fading to nothing; each tongue flickers on its own beat."""
    rnd = random.Random(8)
    base = 222
    tongues = [(60, 50, 9, -7), (49, 38, 8, 7), (71, 41, 8, -7), (40, 26, 6.5, 6), (80, 28, 6.5, -6), (55, 42, 7, -6), (66, 44, 7, 7), (45, 30, 5.5, -5), (75, 32, 5.5, 5), (35, 15, 4.6, 4), (85, 16, 4.6, -4)]
    o = ['<defs><linearGradient id="f2FlA" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#FFE9A0"/><stop offset=".3" stop-color="#FF9B26"/><stop offset=".7" stop-color="#E8420E"/><stop offset="1" stop-color="#B21E08" stop-opacity="0"/></linearGradient>'
         '<linearGradient id="f2FlB" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#FFFBE6"/><stop offset=".35" stop-color="#FFD25A"/><stop offset=".8" stop-color="#FF8C1E" stop-opacity=".6"/><stop offset="1" stop-color="#FF8C1E" stop-opacity="0"/></linearGradient></defs><g class="xm-flame">']
    def tongue(cx, h, w, lean, grad, op, i):
        P = lambda dx, fy: (_f(cx + dx), _f(base - h * fy))
        pts = [P(-w, 0), P(-w * 1.9, .24), P(-w * 1.3, .54), P(-w * .2 + lean * .4, .72),
               P(lean * .6, .83), P(lean * .1, .9), P(lean * 1.7, 1),
               P(lean * .8, .82), P(w * .9 + lean * .3, .72), P(w * 1.3, .5),
               P(w * 2, .28), P(w * 1.4, .08), P(w, 0)]
        d = 'M%s %s' % pts[0]
        for k in range(1, 13, 3):
            d += ' C%s %s %s %s %s %s' % (pts[k] + pts[k + 1] + pts[k + 2])
        return '<path d="%sZ" fill="url(#%s)" opacity="%s" style="animation-delay:-%.2fs"/>' % (d, grad, op, (i * .23) % .8)
    for i, (cx, h, w, lean) in enumerate(tongues):
        o.append(tongue(cx, h, w, lean, 'f2FlA', '.92', i))
    for i, (cx, h, w, lean) in enumerate(tongues):
        o.append(tongue(cx + lean * .1, h * .66, w * .6, lean * .6, 'f2FlB', '.95', i + 3))
    o.append('</g>')
    return ''.join(o)


def _boots():
    """Santa stuck in the flue: two kicking legs that drop into the firebox now and then."""
    def leg(x, k):
        return ('<g class="xm-leg lg%d"><rect x="%s" y="140" width="9" height="23" rx="3" fill="#C8102E"/><rect x="%s" y="140" width="3" height="23" rx="1.5" fill="#fff" opacity=".22"/>'
                '<rect x="%s" y="160" width="10.5" height="6" rx="3" fill="#fff"/>'
                '<path d="M%s 165 H%s V173 C%s 175 %s 175.5 %s 178.5 C%s 181 %s 181 %s 179Z" fill="#1C1410"/><path d="M%s 178.6 H%s" stroke="#5A3A22" stroke-width="1.2" stroke-linecap="round"/><path d="M%s 166 V172" stroke="#fff" stroke-opacity=".25" stroke-width="1.2"/></g>') % (
            k, x, x, x - .8, x, x + 9, x + 9, x + 14, x + 15, x + 15, x + 8, x, x, x + 14, x + 2)
    return '<g class="xm-boots">' + leg(52, 1) + leg(65, 2) + '</g>'


def fireplace():
    rnd = random.Random(5)
    o = ['<svg class="xm-fire" viewBox="0 0 120 240" preserveAspectRatio="xMidYMax meet"><defs>'
         '<filter id="f2N" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="4"/><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .55 -.18"/></filter>'
         '<linearGradient id="f2Gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FBE9A0"/><stop offset=".5" stop-color="#D9AE38"/><stop offset="1" stop-color="#8F6410"/></linearGradient>'
         '<linearGradient id="f2Wood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#A06A38"/><stop offset=".45" stop-color="#6E4222"/><stop offset="1" stop-color="#3A2110"/></linearGradient>'
         '<linearGradient id="f2Stone" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#C9BDA4"/><stop offset=".3" stop-color="#F2EAD8"/><stop offset=".7" stop-color="#E4DAC4"/><stop offset="1" stop-color="#B3A78E"/></linearGradient>'
         '<linearGradient id="f2Shade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000" stop-opacity=".4"/><stop offset=".22" stop-color="#000" stop-opacity="0"/><stop offset=".78" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".42"/></linearGradient>'
         '<linearGradient id="f2Top" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".45"/><stop offset=".25" stop-color="#000" stop-opacity="0"/></linearGradient>'
         '<radialGradient id="f2Fire" cx=".5" cy=".9" r=".8"><stop offset="0" stop-color="#FFB347" stop-opacity=".85"/><stop offset="1" stop-color="#FFB347" stop-opacity="0"/></radialGradient>'
         '<radialGradient id="f2Cone" cx=".5" cy=".0" r="1"><stop offset="0" stop-color="#FFE6A8" stop-opacity=".35"/><stop offset="1" stop-color="#FFE6A8" stop-opacity="0"/></radialGradient>'
         '<linearGradient id="f2Bark" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7C5230"/><stop offset=".5" stop-color="#4A2C16"/><stop offset="1" stop-color="#241208"/></linearGradient>'
         '<linearGradient id="f2Flame1" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#E8300A"/><stop offset=".5" stop-color="#FF7A18"/><stop offset="1" stop-color="#FFB02E"/></linearGradient>'
         '<linearGradient id="f2Flame2" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#FF7A18"/><stop offset="1" stop-color="#FFD84A"/></linearGradient>'
         '<linearGradient id="f2Iron" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#1A1A1E"/><stop offset=".4" stop-color="#5A5A66"/><stop offset="1" stop-color="#101014"/></linearGradient>'
         '<clipPath id="f2Op"><path d="M30 232 V174 A30 30 0 0 1 90 174 V232Z"/></clipPath><clipPath id="f2Wall"><rect x="8" y="0" width="104" height="238"/></clipPath>'
         '<pattern id="f2Back" width="12" height="6" patternUnits="userSpaceOnUse"><rect width="12" height="6" fill="#2A120C"/><path d="M0 .5H12M0 3.5H12M6 .5V3.5M0 3.5V6M12 3.5V6" stroke="#0E0504" stroke-width=".8"/></pattern></defs>']
    # chimney breast: running-bond brick with mortar, noise and shading
    _bricks(rnd, 8, 112, 0, 238)  # draws are discarded: only keeps the random stream (logs, embers) unchanged
    o.append('<g clip-path="url(#f2Wall)"><defs><pattern id="f2Br" width="160" height="72" patternUnits="userSpaceOnUse">' + wall_inner() + '</pattern></defs>' + '<rect x="8" y="0" width="104" height="238" fill="url(#f2Br)"/>'
             '<rect x="8" y="0" width="104" height="238" fill="url(#f2Shade)"/><rect x="8" y="0" width="104" height="238" fill="url(#f2Top)"/></g>')
    # picture: ornate gold frame, the van image, brass picture light
    o.append('<rect x="22" y="22" width="76" height="60" rx="2" fill="url(#f2Gold)"/><rect x="25" y="25" width="70" height="54" rx="1" fill="#6B4A0C"/><rect x="27" y="27" width="66" height="50" fill="#1A0F08"/>'
             '<image href="xmas/van.jpg" x="27" y="27" width="66" height="50" preserveAspectRatio="xMidYMid slice"/>'
             '<rect x="27" y="27" width="66" height="50" fill="none" stroke="#000" stroke-opacity=".5" stroke-width="1.2"/>'
             '<path d="M24 24 H96 M24 80 H96" stroke="#FFF3B0" stroke-opacity=".7" stroke-width=".6"/>'
             '<path d="M60 22 V16 M48 16 H72" stroke="url(#f2Gold)" stroke-width="2" stroke-linecap="round"/><rect x="46" y="11" width="28" height="5" rx="2.5" fill="url(#f2Gold)"/><path d="M46 16 L36 38 H84 L74 16Z" fill="url(#f2Cone)"/>')
    # mantel: top surface, front board with moulding, dentils, inlay
    o.append('<path d="M-2 102 L6 95 H114 L122 102Z" fill="#B27B45"/><path d="M-2 102 L6 95 H114 L122 102Z" fill="#fff" opacity=".12"/>'
             '<rect x="-2" y="102" width="124" height="11" fill="url(#f2Wood)"/><path d="M0 105 C30 103 60 107 120 104 M0 109 C40 111 80 107 120 110" stroke="#2A160A" stroke-opacity=".35" stroke-width=".7" fill="none"/>'
             '<path d="M0 107 H120" stroke="url(#f2Gold)" stroke-width="1"/><rect x="2" y="113" width="116" height="4" fill="#4A2A14"/><rect x="2" y="113" width="116" height="1" fill="#B88A55" opacity=".6"/>'
             + ''.join('<rect x="%d" y="117" width="3.2" height="2.6" fill="#8A5A31"/>' % x for x in range(3, 116, 6)) + '<rect x="2" y="120" width="116" height="1.4" fill="#000" opacity=".4"/>')
    # stone surround, pilasters, capitals, keystone
    o.append('<rect x="12" y="121" width="96" height="111" fill="url(#f2Stone)"/><rect x="12" y="121" width="96" height="111" filter="url(#f2N)" opacity=".18"/>')
    for sx in (14, 94):
        o.append('<rect x="%d" y="123" width="12" height="100" fill="#000" opacity=".06"/>' % sx)
        for fl in (17, 20.5, 24):
            o.append('<path d="M%s 125 V222" stroke="#8E8368" stroke-opacity=".55" stroke-width="1.2"/><path d="M%s 125 V222" stroke="#fff" stroke-opacity=".6" stroke-width=".6"/>' % (_f(fl + (80 if sx == 94 else 0)), _f(fl + .9 + (80 if sx == 94 else 0))))
        o.append('<rect x="%d" y="121" width="16" height="4.5" rx="1" fill="#E4DAC4" stroke="#8E8368" stroke-width=".5"/><rect x="%d" y="222" width="16" height="6" rx="1" fill="#D9CFB8" stroke="#8E8368" stroke-width=".5"/>' % (sx - 2, sx - 2))
    o.append('<path d="M52 140 H68 L66 152 H54Z" fill="#EFE6D2" stroke="#8E8368" stroke-width=".7"/><path d="M58 142 q2 -2 4 0 M58 146 q2 -2 4 0" stroke="#B8AB8E" stroke-width=".6" fill="none"/>')
    # firebox: interior brick back, glow, andirons, logs, embers, flames, sparks
    o.append('\x00B1')
    o.append('<path d="M30 232 V174 A30 30 0 0 1 90 174 V232Z" fill="#120806"/><g clip-path="url(#f2Op)"><rect x="30" y="140" width="60" height="92" fill="url(#f2Back)"/>'
             '<rect x="30" y="140" width="60" height="92" fill="url(#f2Shade)" opacity=".9"/><ellipse class="xm-glow" cx="60" cy="214" rx="42" ry="40" fill="url(#f2Fire)"/>')
    o.append('<ellipse cx="60" cy="226" rx="26" ry="3.4" fill="#FF6A14" opacity=".8"/>')
    o.append(_coals() + _boots())
    o.append('<path d="M34 228 V206 M86 228 V206" stroke="url(#f2Iron)" stroke-width="2.4" stroke-linecap="round"/><circle cx="34" cy="204.6" r="2.4" fill="url(#f2Iron)"/><circle cx="86" cy="204.6" r="2.4" fill="url(#f2Iron)"/><path d="M31 228 h6 M83 228 h6" stroke="#2A2A30" stroke-width="2" stroke-linecap="round"/>')
    # flames (animated: children of .xm-flame)
    o.append(_flames())
    o.append(_log(35, 212, 86, 209, 6, 'a') + _log(38, 220, 82, 203, 5.2, 'b') + _log(31, 221, 72, 221.5, 6, 'c') + _log(50, 223.5, 91, 221.5, 5.4, 'd') + _embers())
    o.append('<g fill="#FFB347">' + ''.join('<circle class="l%d" cx="%s" cy="%s" r=".7"/>' % (i % 3, _f(x), _f(y)) for i, (x, y) in enumerate([(50, 160), (70, 150), (62, 142), (80, 168), (44, 172), (74, 160)])) + '</g>')
    o.append('</g>')
    o.append('\x00B2')
    o.append('<path d="M30 232 V174 A30 30 0 0 1 90 174 V232" fill="none" stroke="url(#f2Gold)" stroke-width="2.4"/><path d="M27.6 232 V174 A32.4 32.4 0 0 1 92.4 174 V232" fill="none" stroke="#8E8368" stroke-width=".7"/>')
    # hearth slab with the fire reflected in the marble
    o.append('<path d="M2 233 L8 228 H112 L118 233Z" fill="#CFCAD6"/><rect x="2" y="233" width="116" height="7" fill="#8F8A9A"/><rect x="2" y="233" width="116" height="1.4" fill="#fff" opacity=".55"/><ellipse class="xm-glow" cx="60" cy="230" rx="32" ry="2.6" fill="#FFB347" opacity=".6"/>')
    # evergreen garland along the mantel with berries, cones and warm lights
    gp = 'M0 121 Q30 140 60 124 Q90 140 120 121'
    o.append('<path d="%s" fill="none" stroke="#0A3A1E" stroke-width="9" stroke-linecap="round"/>' % gp)
    gr = {c: [] for c in NEEDLE}
    for seg in ((0, 121, 30, 130.5, 60, 124), (60, 124, 90, 130.5, 120, 121)):
        for k in range(46):
            t = k / 45.0
            x = (1 - t) ** 2 * seg[0] + 2 * (1 - t) * t * seg[2] + t * t * seg[4]
            y = (1 - t) ** 2 * seg[1] + 2 * (1 - t) * t * seg[3] + t * t * seg[5]
            y += 5 * math.sin(math.pi * t) * .0
            for _ in range(3):
                a = rnd.uniform(0, 6.28)
                L = rnd.uniform(3, 6.5)
                c = rnd.choice(NEEDLE)
                gr[c].append('M%s %sl%s %s' % (_f(x), _f(y), _f(math.cos(a) * L), _f(math.sin(a) * L)))
    for c in NEEDLE:
        o.append('<path d="%s" stroke="%s" stroke-width=".9" stroke-linecap="round" fill="none"/>' % (''.join(gr[c]), c))
    for i, (x, y) in enumerate([(12, 128), (28, 134), (44, 133), (76, 133), (92, 134), (108, 128)]):
        o.append('<circle cx="%d" cy="%d" r="2.2" fill="#D4122E"/><circle cx="%s" cy="%s" r=".7" fill="#fff" opacity=".85"/>' % (x, y, _f(x - .7), _f(y - .7)))
        o.append('<g class="l%d"><circle cx="%d" cy="%d" r="4.4" fill="#FFD27A" opacity=".35"/><circle cx="%d" cy="%d" r="1.5" fill="#FFF0B0"/></g>' % (i % 3, x + 5, y - 2, x + 5, y - 2))
    for (x, y, rot) in [(20, 131, -20), (60, 126, 0), (100, 131, 20)]:
        o.append('<g transform="translate(%d %d) rotate(%d)"><ellipse cx="0" cy="0" rx="2.6" ry="4" fill="#6B3E1C"/><path d="M-2.4 -1 l2.4 1.4 l2.4 -1.4 M-2.4 1.6 l2.4 1.4 l2.4 -1.4 M-1.6 -2.8 l1.6 1 l1.6 -1" stroke="#3A2010" stroke-width=".6" fill="none"/></g>' % (x, y, rot))
    o.append('<defs>' + D._shade('f2b') + '</defs>' + D._bow(60, 122, .7, '#D4122E', 'f2b'))
    # mantel decor: brass candlesticks, brass bell with bow and holly, porcelain reindeer; two nutcrackers stand on the portal pillars
    o.append(_candlestick('f2c1', 12, 96, 22) + _candlestick('f2c2', 108, 96, 22))
    o.append(_bell('f2bl', 36, 96) + '<defs>' + D._shade('f2bb') + '</defs>' + D._bow(36, 78, .42, '#C8102E', 'f2bb') + art.holly(40, 94, .5, 20))
    o.append(_nutcracker('f2nL', 18, 230.6, .825, False) + _nutcracker('f2nR', 102, 230.6, .825, False))
    # four small stockings in a row along the top of the portal: red, green, green, red
    for (x, y, b, f) in [(20, 128, '#C8102E', -1), (42, 128, '#1E8A44', -1), (78, 128, '#1E8A44', 1), (100, 128, '#C8102E', 1)]:
        o.append('<circle cx="%d" cy="%d" r="1.3" fill="url(#f2Gold)"/>' % (x, y - 2) + _stocking('f2s%d_%d' % (x, y), x, y, b, '#F2CE62', 0, .3 * f, .3))
    o.append('</svg>')
    # The firebox interior animates ~60 times a second (flames, embers, glow). Painted inside the big SVG it re-records
    # the whole chimney each frame, so it is cut out into its own same-size SVG on its own layer, stacked in the same
    # order: wall + surround below, interior in the middle, arch frame / hearth / garland / decor on top. Same pixels.
    head, mid, tail = ''.join(o).split('\x00B1')[0], ''.join(o).split('\x00B1')[1].split('\x00B2')[0], ''.join(o).split('\x00B2')[1]
    op = re.match(r'<svg [^>]*>', head).group(0)
    return head + '</svg>' + op.replace('class="xm-fire"', 'class="xm-fire xm-fire-live"') + mid + '</svg>' + op + tail


if __name__ == '__main__':
    out = HERE.parent.parent / 'xmas'
    for n, f in (('fire', fireplace), ('tree', tree)):
        (out / ('_prev_%s.svg' % n)).write_text(f().replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" ', 1))


def wall_inner():
    """Seamless running-bond brick tile (160x72, bricks 38x16, mortar 2) for the header wall."""
    import random
    rnd = random.Random(11)
    pal = ['#7A3326', '#843A2B', '#8C4030', '#733022', '#80372A', '#93453A', '#6C2C20', '#9A4A36']
    W, H, bw, bh, pitch = 160, 72, 40, 16, 18
    r, hi, sh = [], [], []
    for row in range(4):
        off = 20 if row % 2 else 0
        cols = [rnd.choice(pal) for _ in range(4)]
        for k in range(5):
            x = k * bw - off
            c = cols[k % 4]
            y = row * pitch
            r.append('<rect x="%d" y="%d" width="%d" height="%d" rx=".8" fill="%s"/>' % (x, y, bw - 2, bh, c))
            xa, xb = max(x, 0) + .6, min(x + bw - 2, W) - .6
            if xb > xa:
                hi.append('M%.1f %.1fH%.1f' % (xa, y + .5, xb)); sh.append('M%.1f %.1fH%.1f' % (xa, y + bh - .4, xb))
    return ('<rect width="%d" height="%d" fill="#2A1612"/>%s'
            '<path d="%s" stroke="#fff" stroke-opacity=".14" stroke-width=".8" fill="none"/><path d="%s" stroke="#000" stroke-opacity=".3" stroke-width=".9" fill="none"/>'
            % (W, H, ''.join(r), ''.join(hi), ''.join(sh)))


def wall_tile():
    return '<svg xmlns="http://www.w3.org/2000/svg" width="160" height="72" viewBox="0 0 160 72">' + wall_inner() + '</svg>'
