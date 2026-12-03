"""Hand-drawn (non-emoji) pieces: gift boxes, Santa, 5-point star, reindeer, moon, candle, bell, little pines, snowman,
sparkle, Tashkent TV tower. All return SVG fragments with gradients defined inline and unique ids."""
import math

GOLD = ('#FFF3B0', '#E2B73C', '#8F6410')


def _shade(uid):
    return ('<linearGradient id="%ss" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".30"/>'
            '<stop offset=".45" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".40"/></linearGradient>') % uid


def _bow(cx, cy, s, col, uid):
    """satin bow: two shaded loops with inner folds, notched tails, knot with highlight"""
    return ('<g transform="translate(%.1f %.1f) scale(%.2f)" stroke-linejoin="round">'
            # tails
            '<path d="M-2 2 L-13 20 L-9 18.5 L-8.5 23 L1 4Z" fill="%s"/><path d="M2 2 L13 20 L9 18.5 L8.5 23 L-1 4Z" fill="%s"/>'
            '<path d="M-2 2 L-13 20 L-9 18.5 L-8.5 23 L1 4Z" fill="url(#%ss)"/><path d="M2 2 L13 20 L9 18.5 L8.5 23 L-1 4Z" fill="url(#%ss)"/>'
            # loops
            '<path d="M-1 -1 C-5 -13 -20 -14 -21 -5 C-21 3 -9 4 -1 1Z" fill="%s" stroke="#000" stroke-opacity=".3" stroke-width=".6"/>'
            '<path d="M1 -1 C5 -13 20 -14 21 -5 C21 3 9 4 1 1Z" fill="%s" stroke="#000" stroke-opacity=".3" stroke-width=".6"/>'
            '<path d="M-1 -1 C-5 -13 -20 -14 -21 -5 C-21 3 -9 4 -1 1Z" fill="url(#%ss)"/><path d="M1 -1 C5 -13 20 -14 21 -5 C21 3 9 4 1 1Z" fill="url(#%ss)"/>'
            # inner folds (darker) and satin highlights
            '<path d="M-3 -1 C-6 -8 -14 -9 -15 -5 C-15 -1 -8 1 -3 0Z" fill="#000" fill-opacity=".28"/><path d="M3 -1 C6 -8 14 -9 15 -5 C15 -1 8 1 3 0Z" fill="#000" fill-opacity=".28"/>'
            '<path d="M-6 -9 C-11 -11 -17 -10 -18 -6" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="1.2" stroke-linecap="round"/><path d="M6 -9 C11 -11 17 -10 18 -6" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="1.2" stroke-linecap="round"/>'
            # knot
            '<rect x="-3.6" y="-4" width="7.2" height="8" rx="3" fill="%s" stroke="#000" stroke-opacity=".35" stroke-width=".6"/><rect x="-3.6" y="-4" width="7.2" height="8" rx="3" fill="url(#%ss)"/><path d="M-1.6 -2.6 V1.6" stroke="#fff" stroke-opacity=".7" stroke-width="1.1" stroke-linecap="round"/></g>') % (
        cx, cy, s, col, col, uid, uid, col, col, uid, uid, col, uid)


def gift(uid, x, y, w, h, body, lid, rib, kind='box', rot=0):
    """Soft, rounded present: pillowy body, rounded lid, satin ribbon without hard edges, contact shadow.
    kind: box (single ribbon), cross (ribbon both ways), stripe, dots, cyl (round tin)"""
    cx = x + w / 2.0
    lh = h * .24
    o = ['<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#000" opacity=".32"/>' % (cx, y + h + h * .01, w * .6, max(1.2, h * .075))]
    o.append('<g transform="rotate(%s %.1f %.1f)"><defs>%s'
             '<radialGradient id="%sh" cx=".3" cy=".22" r=".85"><stop offset="0" stop-color="#fff" stop-opacity=".42"/><stop offset=".6" stop-color="#fff" stop-opacity="0"/></radialGradient>'
             '<linearGradient id="%sv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".30"/><stop offset=".22" stop-color="#000" stop-opacity="0"/><stop offset=".78" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".28"/></linearGradient>'
             '<linearGradient id="%sr" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000" stop-opacity=".22"/><stop offset=".35" stop-color="#fff" stop-opacity=".30"/><stop offset=".7" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".25"/></linearGradient>'
             '<clipPath id="%sc"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f"/></clipPath></defs>' % (
                 rot, cx, y + h, _shade(uid), uid, uid, uid, uid, x, y + lh * .55, w, h - lh * .55, min(w, h) * .2))
    if kind == 'cyl':
        ry = h * .11
        d = 'M%.1f %.1f V%.1f A%.1f %.1f 0 0 0 %.1f %.1f V%.1f Z' % (x, y + ry, y + h - ry, w / 2, ry, x + w, y + h - ry, y + ry)
        o.append('<path d="%s" fill="%s"/><path d="%s" fill="url(#%ss)"/>' % (d, body, d, uid))
        o.append('<g clip-path="url(#%sc)"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="url(#%ss)"/></g>' % (uid, x, y + h * .5, w, h * .16, rib, x, y + h * .5, w, h * .16, uid))
        o.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" stroke="#000" stroke-opacity=".25" stroke-width=".7"/>' % (cx, y + ry, w / 2, ry, lid))
        o.append(_bow(cx, y + ry - 1, w / 28.0, rib, uid))
        o.append('</g>')
        return ''.join(o)
    by = y + lh * .55
    bh = h - lh * .55
    rr = min(w, h) * .2
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="%s"/>' % (x, by, w, bh, rr, body))
    pat = ''
    if kind == 'stripe':
        pat = ''.join('<path d="M%.1f %.1f l%.1f %.1f" stroke="%s" stroke-width="%.1f" stroke-opacity=".5" stroke-linecap="round"/>' % (x + i * w / 4.0 - 4, by + bh, h * .5, -h, rib, w * .08) for i in range(-1, 7))
    if kind == 'dots':
        pat = ''.join('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" fill-opacity=".6"/>' % (x + w * (.2 + .3 * (i % 3)) + (w * .15 if (i // 3) % 2 else 0), by + bh * (.22 + .3 * (i // 3)), w * .065, rib) for i in range(9))
    rb = ''
    if kind in ('box', 'cross', 'dots', 'stripe'):
        rb += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="url(#%sr)"/>' % (cx - w * .1, by, w * .2, bh, rib, cx - w * .1, by, w * .2, bh, uid)
    if kind == 'cross':
        rb += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (x, by + bh * .5 - h * .07, w, h * .14, rib)
    o.append('<g clip-path="url(#%sc)">%s%s<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="url(#%ss)"/><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="url(#%sv)"/><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="url(#%sh)"/>'
             '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#000" opacity=".22" /></g>' % (
                 uid, pat, rb, x, by, w, bh, uid, x, by, w, bh, uid, x, by, w, bh, uid, x, by + lh * .45, w, lh * .25))
    # lid: rounded, slightly wider, with soft shade and a ribbon band
    lx, lw = x - w * .05, w * 1.1
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="%s"/>' % (lx, y, lw, lh, lh * .42, lid))
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="url(#%sv)"/><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="url(#%ss)"/><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="url(#%sh)"/>' % (lx, y, lw, lh, lh * .42, uid, lx, y, lw, lh, lh * .42, uid, lx, y, lw, lh, lh * .42, uid))
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="%s"/><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="url(#%sr)"/>' % (cx - w * .1, y, w * .2, lh, lh * .3, rib, cx - w * .1, y, w * .2, lh, lh * .3, uid))
    o.append(_bow(cx, y + 1, max(.5, w / 30.0), rib, uid))
    o.append('</g>')
    return ''.join(o)


GIFTS = [  # body, lid, ribbon, kind
    ('#C8102E', '#E8283E', '#F2CE62', 'box'), ('#1E8A44', '#2FAE5E', '#D4122E', 'cross'), ('#2F6FD0', '#4A8BEA', '#E8E8F0', 'stripe'),
    ('#7B3FB5', '#9A5BD4', '#F2CE62', 'dots'), ('#E8B22E', '#F6D060', '#C8102E', 'box'), ('#1FA6A0', '#38C8C0', '#fff', 'cyl'),
    ('#D94F8A', '#EE72A8', '#2FAE5E', 'cross'),
]


def star5(uid, cx, cy, R, r=None):
    r = r or R * .46
    pts = []
    for i in range(10):
        a = math.radians(-90 + i * 36)
        rr = R if i % 2 == 0 else r
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    tri = []
    for i in range(0, 10, 2):
        o_, pa, pn = pts[i], pts[(i - 1) % 10], pts[(i + 1) % 10]
        tri.append('<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f Z" fill="#FFE98A"/><path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f Z" fill="#D9A52A"/>' % (cx, cy, pa[0], pa[1], o_[0], o_[1], cx, cy, o_[0], o_[1], pn[0], pn[1]))
    poly = ' '.join('%.1f,%.1f' % p for p in pts)
    return ('<defs><radialGradient id="%sg"><stop offset="0" stop-color="#FFE9A0" stop-opacity=".7"/><stop offset="1" stop-color="#FFE9A0" stop-opacity="0"/></radialGradient></defs>'
            '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="url(#%sg)"/>%s<polygon points="%s" fill="none" stroke="#8F6410" stroke-width=".9" stroke-linejoin="round"/>'
            '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#FFF8D0"/>') % (uid, cx, cy, R * 1.9, uid, ''.join(tri), poly, cx, cy, R * .13)


def deer(uid, body='#B97A43', dark='#85502A', belly='#EBCFA6', antler='#D8C49A', nose=False):
    """Galloping reindeer facing right in a ~76 x 62 box (antlers above y=0): tapered legs with hooves, deep chest with
    white ruff, harness with brass ring, leaf ear, brow antlers with tines. nose=True adds a red nose fixed on the muzzle tip."""
    ad = '#9C8A62' if antler == '#D8C49A' else '#8F7E5A'
    o = ['<defs><linearGradient id="%sb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>'
         '<radialGradient id="%sn" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#FF7B6B"/><stop offset=".5" stop-color="#E5202A"/><stop offset="1" stop-color="#9E0F18"/></radialGradient></defs>' % (uid, body, dark, uid)]
    o.append('<g stroke-linecap="round" stroke-linejoin="round">')

    def leg(pts, wd, col, hoof):
        d = ''
        for (x1, y1), (x2, y2), w_ in zip(pts, pts[1:], wd):
            d += '<path d="M%s %s L%s %s" stroke="%s" stroke-width="%s" fill="none"/>' % (x1, y1, x2, y2, col, w_)
        hx, hy = pts[-1]
        return d + '<ellipse cx="%s" cy="%s" rx="2.3" ry="1.5" fill="#2A1A10" transform="rotate(%s %s %s)"/>' % (hx, hy + .4, hoof, hx, hy)
    # far legs (shadowed), then body, then near legs
    o.append(leg([(42, 34), (54, 40), (64, 45)], (3.6, 2.2), dark, 25))
    o.append(leg([(20, 33), (11, 41), (3, 49)], (3.8, 2.3), dark, -35))
    o.append('<path d="M9 26 C8 19 19 16 33 17 C45 17 52 20 54 26 C55 34 48 40 38 40.5 C28 42 15 41 11 33 C9.5 31 9 28.5 9 26Z" fill="url(#%sb)"/>' % uid)
    o.append('<path d="M15 33 C23 40 42 42 51 34 C46 41 33 44 21 41Z" fill="%s" opacity=".9"/>' % belly)
    o.append('<path d="M14 20 C22 17 38 16 50 21" stroke="%s" stroke-width="2.6" fill="none" opacity=".35"/>' % dark)
    o.append(leg([(45, 35), (53, 45), (58, 55)], (4.2, 2.5), body, 15))
    o.append(leg([(23, 35), (17, 46), (10, 57)], (4.4, 2.6), body, -20))
    # tail tuft
    o.append('<path d="M10 24 C4 21 3 27 6.5 31 C9.5 31.5 10.5 28 10 24Z" fill="#fff"/>')
    # neck, white ruff, head
    o.append('<path d="M42 21 C47 14 52 10 56 7 L64 13 C61 18 60 25 57 33 C53 36 46 32 42 21Z" fill="url(#%sb)"/>' % uid)
    o.append('<path d="M47 26 C50 24 54 27 57 30 C55 36 50 38 46 35 C45 32 45 29 47 26Z" fill="#fff"/><path d="M48 31 l2 2 M51 29 l2 2.5 M52 33 l1.6 2" stroke="#D5D9E2" stroke-width=".7" fill="none"/>')
    # harness: collar band + chest strap with brass ring and bell
    o.append('<path d="M48 18.5 C52 22 55 27 56 32" stroke="#B8142A" stroke-width="2.6" fill="none"/><path d="M48 18.5 C52 22 55 27 56 32" stroke="#FF6A78" stroke-opacity=".5" stroke-width=".8" fill="none"/>'
             '<circle cx="53" cy="32" r="2.6" fill="none" stroke="#E2B73C" stroke-width="1.3"/><circle cx="53" cy="35" r="1.8" fill="#F2CE62" stroke="#8F6410" stroke-width=".4"/>')
    o.append('<path d="M55 9 C57 3.5 63 3.5 67 7 L73 11 C74.5 13 73 15.5 70.5 15.8 L64 15.2 C60 15.5 56 13 55 9Z" fill="url(#%sb)"/>' % uid)
    o.append('<path d="M62 14.6 C66 15.6 69 15.7 71 14.8" stroke="#3A2214" stroke-width=".7" fill="none" opacity=".7"/>')
    if nose:   # red nose seated on the muzzle tip
        o.append('<circle cx="72.4" cy="12.2" r="3.2" fill="url(#%sn)" stroke="#7A0A12" stroke-width=".4"/><circle cx="71.4" cy="11" r=".9" fill="#fff" opacity=".8"/>' % uid)
    else:
        o.append('<circle cx="73" cy="12.4" r="1.5" fill="#2A1A10"/>')
    o.append('<circle cx="63" cy="8.8" r="1.5" fill="#fff"/><circle cx="63.3" cy="8.9" r="1" fill="#1A0F08"/><circle cx="63.6" cy="8.5" r=".35" fill="#fff"/>')
    # ears (far one darker behind), antlers
    o.append('<path d="M57 6 L52 -1 L60 3Z" fill="%s"/>' % dark)
    o.append('<path d="M60 5 L55 -2.5 L64 2.5Z" fill="%s"/><path d="M59.4 3.6 L56.6 -.6 L61.6 2.6Z" fill="#F0B8A8"/>' % body)
    far = '<path d="M58 2 C54 -5 54 -11 57 -15 M55.5 -6 C52 -8 50 -11 50.5 -14 M56 -11 C58 -11 59.5 -13 59.5 -16" stroke="%s" stroke-width="1.5" fill="none"/>' % ad
    near = ('<path d="M61 3 C59 -4 62 -10 67 -14.5" stroke="%s" stroke-width="2.1" fill="none"/>'
            '<path d="M60.6 -2.5 C57.5 -4 55.5 -7.5 56 -11 M62.2 -6.5 C66 -7 68.5 -9.5 69.5 -13 M64 -10 C62.5 -12 62.5 -15 63.5 -17 M66 -12.5 C69 -13 71 -15.5 71.5 -18" stroke="%s" stroke-width="1.4" fill="none"/>'
            '<path d="M61 3 C59 -4 62 -10 67 -14.5" stroke="#fff" stroke-opacity=".35" stroke-width=".6" fill="none"/>') % (antler, antler)
    o.append(far + near)
    o.append('<path d="M18 21 C28 18 40 18 50 22" stroke="#fff" stroke-opacity=".22" stroke-width="2" fill="none"/></g>')
    return ''.join(o)


def put_deer(uid, x, y, w, flip=False, bright=1.0, cls=''):
    s = w / 76.0
    t = 'translate(%.1f %.1f) scale(%.3f %.3f)' % (x + (w if flip else 0), y, -s if flip else s, s)
    g = deer(uid, nose=True) if bright >= 1 else deer(uid, body='#8F5A31', dark='#60381C', belly='#C8A57A', antler='#B7A27A', nose=True)
    return '<g transform="%s"%s>%s</g>' % (t, (' class="%s"' % cls) if cls else '', g)


def santa(uid):
    """Santa seated, facing right, ~64 x 72, origin top-left."""
    return ('<defs><linearGradient id="%sc" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#E8283E"/><stop offset=".55" stop-color="#C8102E"/><stop offset="1" stop-color="#8E0A1F"/></linearGradient>'
            '<radialGradient id="%sf" cx=".4" cy=".35" r=".8"><stop offset="0" stop-color="#FBD9B8"/><stop offset="1" stop-color="#E9AE86"/></radialGradient></defs>'
            '<path d="M4 72 C2 52 10 36 28 35 C44 34 54 48 52 72Z" fill="url(#%sc)"/>'
            '<path d="M2 66 C4 62 10 62 12 66 L52 66 C54 62 58 62 56 68 V74 H2Z" fill="#fff" opacity=".0"/>'
            '<rect x="3" y="58" width="50" height="6" fill="#241512"/><rect x="24" y="57" width="9" height="8" rx="1.5" fill="#E2B73C" stroke="#8F6410" stroke-width=".8"/>'
            '<path d="M40 44 C48 44 56 46 63 50" stroke="#C8102E" stroke-width="10" stroke-linecap="round" fill="none"/>'
            '<path d="M40 44 C48 44 56 46 63 50" stroke="#fff" stroke-opacity=".18" stroke-width="3" stroke-linecap="round" fill="none"/>'
            '<circle cx="60" cy="49.5" r="5.6" fill="#fff"/><circle cx="66" cy="52" r="5.2" fill="#2A1A12"/>'
            '<circle cx="31" cy="25" r="12" fill="url(#%sf)"/>'
            '<path d="M19 26 C17 44 28 50 34 50 C44 50 48 40 44 26 C41 33 24 33 19 26Z" fill="#fff"/>'
            '<path d="M22 34 C24 40 28 44 32 44 M42 34 C41 40 37 44 33 46" stroke="#D5D9E2" stroke-width="1.2" fill="none" stroke-linecap="round"/>'
            '<path d="M24 31 C26 26 32 27 33 31 C33 33 28 34 24 31Z M33 31 C34 27 41 27 42 31 C40 34 35 34 33 31Z" fill="#fff" stroke="#D5D9E2" stroke-width=".7"/>'
            '<circle cx="36" cy="27.6" r="3.1" fill="#E58E7A"/><circle cx="37" cy="21.5" r="1.4" fill="#1F2A44"/><circle cx="29" cy="21.5" r="1.4" fill="#1F2A44"/>'
            '<path d="M24 20 C24 9 34 3 46 8 C56 12 60 22 60 30 C54 28 50 24 48 18 L24 20Z" fill="url(#%sc)"/>'
            '<path d="M20 19 C20 15 24 14 29 15 L46 18 C50 19 52 22 49 24 L26 24 C22 24 20 22 20 19Z" fill="#fff"/>'
            '<circle cx="60" cy="31" r="5.4" fill="#fff"/></g>'.replace('</g>', '')) % (uid, uid, uid, uid, uid)


def sparkle(cx, cy, r, col='#FFE9A0'):
    return '<path d="M%.1f %.1f Q%.1f %.1f %.1f %.1f Q%.1f %.1f %.1f %.1f Q%.1f %.1f %.1f %.1f Q%.1f %.1f %.1f %.1fZ" fill="%s"/>' % (
        cx, cy - r, cx, cy, cx + r, cy, cx, cy, cx, cy + r, cx, cy, cx - r, cy, cx, cy, cx, cy - r, col)


def moon(uid, cx, cy, r):
    return ('<defs><radialGradient id="%sm" cx=".38" cy=".35" r=".8"><stop offset="0" stop-color="#FFFBE6"/><stop offset=".7" stop-color="#F3E3A8"/><stop offset="1" stop-color="#D9C27A"/></radialGradient>'
            '<radialGradient id="%sh"><stop offset="0" stop-color="#FFF3C0" stop-opacity=".45"/><stop offset="1" stop-color="#FFF3C0" stop-opacity="0"/></radialGradient></defs>'
            '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="url(#%sh)"/><circle cx="%.1f" cy="%.1f" r="%.1f" fill="url(#%sm)"/>'
            '<g fill="#C9B070" fill-opacity=".45"><circle cx="%.1f" cy="%.1f" r="%.1f"/><circle cx="%.1f" cy="%.1f" r="%.1f"/><circle cx="%.1f" cy="%.1f" r="%.1f"/><circle cx="%.1f" cy="%.1f" r="%.1f"/></g>') % (
        uid, uid, cx, cy, r * 1.9, uid, cx, cy, r, uid,
        cx - r * .3, cy - r * .2, r * .22, cx + r * .32, cy + r * .1, r * .16, cx - r * .05, cy + r * .45, r * .13, cx + r * .1, cy - r * .5, r * .1)


def candle(cx, base, h=20, w=8):
    return ('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1.5" fill="#F4EBD3"/><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#fff" fill-opacity=".45"/>'
            '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#000" fill-opacity=".15"/>'
            '<path d="M%.1f %.1f q1.5 5 0 6 q-1.5 0 0 -6z" fill="#E7DCBF"/><path d="M%.1f %.1f V%.1f" stroke="#3A2A20" stroke-width="1"/>'
            '<path d="M%.1f %.1f Q%.1f %.1f %.1f %.1f Q%.1f %.1f %.1f %.1f Z" fill="#FF9A1E"/><path d="M%.1f %.1f Q%.1f %.1f %.1f %.1f Q%.1f %.1f %.1f %.1f Z" fill="#FFE27A"/>') % (
        cx - w / 2, base - h, w, h, cx - w / 2 + 1, base - h, 2, h, cx + w / 2 - 2.5, base - h, 2.5, h,
        cx + 1.4, base - h, cx, base - h, base - h - 3,
        cx, base - h - 10, cx - 3.2, base - h - 5, cx, base - h - 2.5, cx + 3.2, base - h - 5, cx, base - h - 10,
        cx, base - h - 7, cx - 1.5, base - h - 4.5, cx, base - h - 3, cx + 1.5, base - h - 4.5, cx, base - h - 7)


def bell(uid, cx, by, w=16):
    s = w / 16.0
    return ('<g transform="translate(%.1f %.1f) scale(%.2f)"><defs><linearGradient id="%sb" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8F6410"/><stop offset=".35" stop-color="#FFE9A0"/><stop offset="1" stop-color="#B98A1E"/></linearGradient></defs>'
            '<path d="M-7 -1 C-7 -6 -5 -14 0 -14 C5 -14 7 -6 7 -1 L9 1 H-9 Z" fill="url(#%sb)" stroke="#6B4A0C" stroke-width=".7"/><circle cx="0" cy="2.6" r="2" fill="#E2B73C" stroke="#6B4A0C" stroke-width=".5"/>'
            '<path d="M-3 -10 C-5 -8 -5 -5 -5 -2" stroke="#fff" stroke-opacity=".6" stroke-width="1.2" fill="none" stroke-linecap="round"/>'
            '<path d="M-1 -15 c-3 -4 -7 -2 -4 1 c1 1 4 0 4 -1 c0 1 3 2 4 1 c3 -3 -1 -5 -4 -1z" fill="#D4122E"/></g>') % (cx, by, s, uid, uid)


def mini_pine(cx, base, h, w, fill='#17934A', snow=True):
    o = []
    for j in range(3):
        y1 = base - h * .22 * j - h * .12
        y0 = y1 - h * .46
        ww = w * (1 - j * .22) / 2
        o.append('<path d="M%.1f %.1f L%.1f %.1f H%.1f Z" fill="%s"/>' % (cx, y0, cx + ww, y1, cx - ww, fill))
        if snow:
            o.append('<path d="M%.1f %.1f L%.1f %.1f Q%.1f %.1f %.1f %.1f Q%.1f %.1f %.1f %.1f Z" fill="#fff" opacity=".9"/>' % (cx, y0, cx + ww * .5, y0 + (y1 - y0) * .5, cx + ww * .2, y0 + (y1 - y0) * .42, cx, y0 + (y1 - y0) * .55, cx - ww * .2, y0 + (y1 - y0) * .42, cx - ww * .5, y0 + (y1 - y0) * .5))
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#5A3519"/>' % (cx - w * .06, base - h * .12, w * .12, h * .13))
    return ''.join(o)


def snowman(cx, base, s):
    r1, r2 = 7 * s, 5 * s
    return ('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#F4F8FF"/><circle cx="%.1f" cy="%.1f" r="%.1f" fill="#F4F8FF"/>'
            '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#000" fill-opacity=".1"/>'
            '<path d="M%.1f %.1f h%.1f l-1 %.1f h-%.1f z" fill="#C8102E"/>'
            '<path d="M%.1f %.1f l%.1f .8 l-%.1f .8z" fill="#FF8A1E"/><circle cx="%.1f" cy="%.1f" r=".7" fill="#222"/><circle cx="%.1f" cy="%.1f" r=".7" fill="#222"/>'
            '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#2A2A33"/><rect x="%.1f" y="%.1f" width="%.1f" height="1.2" fill="#2A2A33"/>') % (
        cx, base - r1, r1, cx, base - 2 * r1 - r2 + 1, r2, cx + r1 * .35, base - r1, r1 * .8,
        cx - r2, base - 2 * r1 + .5, 2 * r2, 2 * s, 2 * r2 - 1,
        cx, base - 2 * r1 - r2 + 1.4, 3.4 * s, 3.4 * s, cx - 1.5 * s, base - 2 * r1 - r2 - .2, cx + 1.5 * s, base - 2 * r1 - r2 - .2,
        cx - r2 * .6, base - 2 * r1 - 2 * r2 - 2.2, r2 * 1.2, 3.4 * s, cx - r2 * .85, base - 2 * r1 - 2 * r2 + 1, r2 * 1.7)


def tashkent_tower(cx, base, top):
    """Tashkent TV Tower floodlit in one amber colour: splayed legs with a lit lattice column, big lower drum, solid lit shaft,
    smaller upper drum and a solid tapering spire with cross arms and a red beacon."""
    H = base - top
    up, lo = top + H * .44, top + H * .78
    o = ['<g><defs><linearGradient id="twL" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#E88A22"/><stop offset=".45" stop-color="#FFD27A"/><stop offset="1" stop-color="#F29A2A"/></linearGradient>'
         '<linearGradient id="twV" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFD98A"/><stop offset="1" stop-color="#F09A2C"/></linearGradient>'
         '<radialGradient id="twG"><stop offset="0" stop-color="#FFB13B" stop-opacity=".5"/><stop offset="1" stop-color="#FFB13B" stop-opacity="0"/></radialGradient></defs>']
    o.append('<ellipse cx="%.1f" cy="%.1f" rx="24" ry="%.1f" fill="url(#twG)"/>' % (cx, top + H * .55, H * .6))
    # legs + lattice column
    o.append('<rect x="%.1f" y="%.1f" width="6.4" height="%.1f" fill="url(#twL)"/>' % (cx - 3.2, lo + 8, base - lo - 8))
    o.append('<path d="' + ' '.join('M%.1f %.1f l6.4 -4' % (cx - 3.2, lo + 12 + k * 5) for k in range(int((base - lo - 12) / 5))) + '" stroke="#B8651A" stroke-width=".6" fill="none"/>')
    for sg in (-1, 1):
        o.append('<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f L%.1f %.1f Z" fill="url(#twL)"/>' % (cx + sg * 1.2, lo + 8, cx + sg * 5.2, lo + 9, cx + sg * 14.5, base, cx + sg * 11, base))
        o.append('<path d="M%.1f %.1f L%.1f %.1f" stroke="#FFF0B8" stroke-opacity=".8" stroke-width=".8"/>' % (cx + sg * 2.6, lo + 9, cx + sg * 12, base))
    # solid lit shaft with light strips
    o.append('<rect x="%.1f" y="%.1f" width="6.4" height="%.1f" fill="url(#twL)"/>' % (cx - 3.2, up, lo - up))
    o.append('<path d="M%.1f %.1f V%.1f M%.1f %.1f V%.1f M%.1f %.1f V%.1f" stroke="#FFF6D0" stroke-width=".7" stroke-dasharray="1 1.1"/>' % (cx - 1.6, up, lo, cx, up, lo, cx + 1.6, up, lo))
    # lower drum
    o.append('<path d="M%.1f %.1f C%.1f %.1f %.1f %.1f %.1f %.1f L%.1f %.1f L%.1f %.1f C%.1f %.1f %.1f %.1f %.1f %.1f Z" fill="url(#twL)"/>' % (
        cx - 10, lo - 3, cx - 11, lo + 4, cx - 8, lo + 8, cx - 4.5, lo + 11, cx + 4.5, lo + 11, cx + 10, lo - 3, cx + 11, lo + 4, cx + 8, lo + 8, cx + 10, lo - 3))
    o.append('<ellipse cx="%.1f" cy="%.1f" rx="10" ry="3" fill="#FFE49A"/><path d="M%.1f %.1f H%.1f" stroke="#FFF6D0" stroke-width="1.4" stroke-dasharray="1.1 1.1"/>' % (cx, lo - 3, cx - 9, lo + 1.6, cx + 9))
    o.append('<path d="M%.1f %.1f H%.1f" stroke="#C8741E" stroke-width=".7"/>' % (cx - 9, lo + 4.6, cx + 9))
    # upper drum
    o.append('<path d="M%.1f %.1f C%.1f %.1f %.1f %.1f %.1f %.1f L%.1f %.1f C%.1f %.1f %.1f %.1f %.1f %.1f Z" fill="url(#twL)"/>' % (
        cx - 6.4, up - 3, cx - 7, up + 1, cx - 5.5, up + 4, cx - 3, up + 5.5, cx + 3, up + 5.5, cx + 5.5, up + 4, cx + 7, up + 1, cx + 6.4, up - 3))
    o.append('<ellipse cx="%.1f" cy="%.1f" rx="6.4" ry="2" fill="#FFE49A"/><path d="M%.1f %.1f H%.1f" stroke="#FFF6D0" stroke-width="1" stroke-dasharray="1 1"/>' % (cx, up - 3, cx - 5.6, up, cx + 5.6))
    # solid spire with cross arms
    o.append('<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f L%.1f %.1f Z" fill="url(#twL)"/>' % (cx - 2.8, up - 3, cx - .8, top + 8, cx + .8, top + 8, cx + 2.8, up - 3))
    mid = up - (up - top) * .5
    for (yy, w) in ((up - (up - top) * .22, 9), (mid, 7)):
        o.append('<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f L%.1f %.1f Z" fill="#FFD27A"/>' % (cx - w, yy - 2.2, cx - 1.6, yy, cx + 1.6, yy, cx + w, yy - 2.2))
    o.append('<rect x="%.1f" y="%.1f" width="5" height="2.6" rx="1" fill="#FFE49A"/>' % (cx - 2.5, top + 8))
    o.append('<path d="M%.1f %.1f V%.1f" stroke="#FFD27A" stroke-width="1"/>' % (cx, top + 8, top + 1))
    o.append('<g class="lw"><circle cx="%.1f" cy="%.1f" r="1.5" fill="#FF3030"/><circle cx="%.1f" cy="%.1f" r="4.5" fill="#FF3030" opacity=".3"/></g></g>' % (cx, top, cx, top))
    return ''.join(o)
