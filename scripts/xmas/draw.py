"""Hand-drawn (non-emoji) pieces: gift boxes, Santa, 5-point star, reindeer, moon, candle, bell, little pines, snowman,
sparkle, Tashkent TV tower. All return SVG fragments with gradients defined inline and unique ids."""
import math

GOLD = ('#FFF3B0', '#E2B73C', '#8F6410')


def _shade(uid):
    return ('<linearGradient id="%ss" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".30"/>'
            '<stop offset=".45" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".40"/></linearGradient>') % uid


def _bow(cx, cy, s, col, uid):
    return ('<g transform="translate(%.1f %.1f) scale(%.2f)"><ellipse cx="-7" cy="-3" rx="8" ry="4.6" transform="rotate(-24 -7 -3)" fill="%s" stroke="#000" stroke-opacity=".25" stroke-width=".7"/>'
            '<ellipse cx="7" cy="-3" rx="8" ry="4.6" transform="rotate(24 7 -3)" fill="%s" stroke="#000" stroke-opacity=".25" stroke-width=".7"/>'
            '<ellipse cx="-7" cy="-3.6" rx="4" ry="1.6" transform="rotate(-24 -7 -3)" fill="#fff" fill-opacity=".4"/><ellipse cx="7" cy="-3.6" rx="4" ry="1.6" transform="rotate(24 7 -3)" fill="#fff" fill-opacity=".4"/>'
            '<circle cx="0" cy="0" r="3.4" fill="%s" stroke="#000" stroke-opacity=".3" stroke-width=".7"/></g>') % (cx, cy, s, col, col, col)


def gift(uid, x, y, w, h, body, lid, rib, kind='box', rot=0):
    """kind: box (single ribbon), cross (ribbon both ways), stripe, dots, cyl (round tin)"""
    cx = x + w / 2.0
    lh = h * .22
    o = ['<g transform="rotate(%s %.1f %.1f)"><defs>%s<clipPath id="%sc"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f"/></clipPath></defs>' % (rot, cx, y + h, _shade(uid), uid, x, y, w, h)]
    if kind == 'cyl':
        ry = h * .11
        d = 'M%.1f %.1f V%.1f A%.1f %.1f 0 0 0 %.1f %.1f V%.1f Z' % (x, y + ry, y + h - ry, w / 2, ry, x + w, y + h - ry, y + ry)
        o.append('<path d="%s" fill="%s"/><path d="%s" fill="url(#%ss)"/>' % (d, body, d, uid))
        o.append('<g clip-path="url(#%sc)"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="url(#%ss)"/></g>' % (uid, x, y + h * .5, w, h * .16, rib, x, y + h * .5, w, h * .16, uid))
        o.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" stroke="#000" stroke-opacity=".25" stroke-width=".7"/>' % (cx, y + ry, w / 2, ry, lid))
        o.append(_bow(cx, y + ry - 1, w / 26.0, rib, uid))
        o.append('</g>')
        return ''.join(o)
    by = y + lh * .8
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (x, by, w, h - lh * .8, body))
    if kind == 'stripe':
        st = ''.join('<path d="M%.1f %.1f l%.1f %.1f" stroke="%s" stroke-width="%.1f" stroke-opacity=".55"/>' % (x + i * w / 4.0 - 4, by + h, h * .5, -h, rib, w * .09) for i in range(-1, 7))
        o.append('<g clip-path="url(#%sc)">%s</g>' % (uid, st))
    if kind == 'dots':
        dots = ''.join('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" fill-opacity=".6"/>' % (x + w * (.2 + .3 * (i % 3)) + (w * .15 if (i // 3) % 2 else 0), by + (h - lh) * (.25 + .3 * (i // 3)), w * .06, rib) for i in range(9))
        o.append('<g clip-path="url(#%sc)">%s</g>' % (uid, dots))
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="url(#%ss)"/>' % (x, by, w, h - lh * .8, uid))
    if kind in ('box', 'cross', 'dots', 'stripe'):
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#fff" fill-opacity=".28"/>' % (cx - w * .09, by, w * .18, h - lh * .8, rib, cx - w * .09, by, w * .05, h - lh * .8))
    if kind == 'cross':
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (x, by + (h - lh) * .5, w, h * .14, rib))
    # lid (a little wider, with its own shade) and ribbon over it
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1.2" fill="%s"/><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1.2" fill="url(#%ss)"/>' % (x - w * .05, y, w * 1.1, lh, lid, x - w * .05, y, w * 1.1, lh, uid))
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (cx - w * .09, y, w * .18, lh, rib))
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="1.2" fill="#000" fill-opacity=".25"/>' % (x - w * .05, y + lh - .6, w * 1.1))
    o.append(_bow(cx, y + 1, max(.5, w / 24.0), rib, uid))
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


def deer(uid, body='#B97A43', dark='#85502A', belly='#EBCFA6', antler='#D8C49A'):
    """side-on galloping reindeer facing right in a ~76 x 62 box (antlers go above y=0)."""
    return ('<defs><linearGradient id="%sb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient></defs>'
            '<g stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M40 33 L50 47 L56 55 M44 34 L58 44 L64 50" stroke="%s" stroke-width="3.4" fill="none"/>'
            '<path d="M16 33 L7 45 L2 53 M22 35 L14 47 L10 57" stroke="%s" stroke-width="3.4" fill="none"/>'
            '<circle cx="56.5" cy="55.6" r="1.8" fill="#2A1A10"/><circle cx="64.5" cy="50.6" r="1.8" fill="#2A1A10"/><circle cx="2" cy="53.6" r="1.8" fill="#2A1A10"/><circle cx="10" cy="57.6" r="1.8" fill="#2A1A10"/>'
            '<path d="M12 28 C11 20 24 18 36 19 C47 19 52 22 53 27 C53 35 46 39 36 39 C25 41 13 38 12 28Z" fill="url(#%sb)"/>'
            '<path d="M16 33 C24 40 42 41 50 34 C46 40 34 43 22 40Z" fill="%s" opacity=".85"/>'
            '<path d="M44 24 C48 16 52 11 56 8 L63 13 C59 17 58 23 55 31Z" fill="url(#%sb)"/>'
            '<path d="M55 9 C57 4 63 4 67 8 L73 12 C74 14.5 71.5 16 69 15 L63 14 C59 14.5 56 12.5 55 9Z" fill="url(#%sb)"/>'
            '<circle cx="73" cy="12.6" r="1.7" fill="#2A1A10"/><circle cx="62" cy="8.6" r="1.1" fill="#1A0F08"/>'
            '<path d="M58 7 L55 0 L62 5Z" fill="%s"/><path d="M12 25 C7 23 6 28 9 31 C11 31 12 28 12 25Z" fill="#fff"/>'
            '<path d="M60 4 C58 -4 62 -9 66 -13 M62 -3 C66 -5 68 -8 70 -12 M59 -1 C56 -4 54 -8 55 -12 M64 -9 C66 -9 68 -10 69 -13" stroke="%s" stroke-width="1.8" fill="none"/>'
            '<path d="M20 22 C28 19 40 19 48 23" stroke="#fff" stroke-opacity=".25" stroke-width="2" fill="none"/></g>') % (uid, body, dark, dark, dark, uid, belly, uid, uid, dark, antler)


def put_deer(uid, x, y, w, flip=False, bright=1.0, cls=''):
    s = w / 76.0
    t = 'translate(%.1f %.1f) scale(%.3f %.3f)' % (x + (w if flip else 0), y, -s if flip else s, s)
    g = deer(uid) if bright >= 1 else deer(uid, body='#8F5A31', dark='#60381C', belly='#C8A57A', antler='#B7A27A')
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
    """Tashkent TV Tower: A-frame legs, concrete shaft, three-tier pod, lattice mast with red beacon. silhouette in the window."""
    H = base - top
    sh = base - H * .30       # shaft top / pod level
    k = '#26345C'
    o = ['<g>']
    # A-frame legs
    o.append('<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f L%.1f %.1f Z" fill="%s"/>' % (cx - 11, base, cx - 3.6, base - H * .2, cx + 3.6, base - H * .2, cx + 11, base, k))
    o.append('<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f L%.1f %.1f Z" fill="#0E1730" opacity=".55"/>' % (cx - 5, base, cx - 2, base - H * .2, cx + 2, base - H * .2, cx + 5, base))
    # shaft
    o.append('<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f L%.1f %.1f Z" fill="%s"/><path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f L%.1f %.1f Z" fill="#3E5391" opacity=".7"/>' % (
        cx - 3.6, base - H * .2, cx + 3.6, base - H * .2, cx + 2.4, sh, cx - 2.4, sh, k, cx + .5, base - H * .2, cx + 3.6, base - H * .2, cx + 2.4, sh, cx + .5, sh))
    # three-tier pod
    py = sh - 12
    o.append('<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f L%.1f %.1f Z" fill="%s"/>' % (cx - 9, py + 12, cx + 9, py + 12, cx + 5, py + 17, cx - 5, py + 17, k))
    o.append('<rect x="%.1f" y="%.1f" width="22" height="6" rx="1" fill="%s"/><rect x="%.1f" y="%.1f" width="22" height="1.2" fill="#6F86C4" opacity=".7"/>' % (cx - 11, py + 6, k, cx - 11, py + 6))
    o.append('<path d="M%.1f %.1f H%.1f L%.1f %.1f H%.1f Z" fill="%s"/>' % (cx - 8, py + 6, cx + 8, cx + 6, py, cx - 6, k))
    o.append('<g fill="#FFD25A" class="lw">' + ''.join('<rect x="%.1f" y="%.1f" width="1.6" height="1.8"/>' % (cx - 9.5 + i * 3.4, py + 8) for i in range(6)) + '</g>')
    o.append('<g fill="#FFC040" class="lw">' + ''.join('<rect x="%.1f" y="%.1f" width="1.4" height="1.4"/>' % (cx - 5.5 + i * 3.2, py + 2.4) for i in range(4)) + '</g>')
    o.append('<rect x="%.1f" y="%.1f" width="22" height="1.4" fill="#0E1730" opacity=".5"/>' % (cx - 11, py + 11.4))
    # lattice mast
    my = py
    o.append('<path d="M%.1f %.1f L%.1f %.1f M%.1f %.1f L%.1f %.1f" stroke="%s" stroke-width="1.1" fill="none"/>' % (cx - 2, my, cx - .5, top + 6, cx + 2, my, cx + .5, top + 6, k))
    for i in range(1, 7):
        yy = my - (my - top - 6) * i / 7.0
        wd = 2 - 1.5 * i / 7.0
        o.append('<path d="M%.1f %.1f L%.1f %.1f" stroke="%s" stroke-width=".7"/>' % (cx - wd, yy, cx + wd, yy - 3, k))
    o.append('<rect x="%.1f" y="%.1f" width="9" height="2.2" rx="1" fill="%s"/>' % (cx - 4.5, my - (my - top) * .46, k))
    o.append('<path d="M%.1f %.1f V%.1f" stroke="%s" stroke-width=".9"/>' % (cx, top + 6, top, k))
    o.append('<circle class="lw" cx="%.1f" cy="%.1f" r="1.5" fill="#FF3030"/><circle class="lw" cx="%.1f" cy="%.1f" r="4.5" fill="#FF3030" opacity=".3"/>' % (cx, top, cx, top))
    o.append('</g>')
    return ''.join(o)
