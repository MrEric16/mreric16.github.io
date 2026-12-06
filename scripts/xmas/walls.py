"""Six static wall-covering options (seamless SVG tiles) for the Xmas header, to replace the brick wall. Lab-only picker."""
import random

NS = 'xmlns="http://www.w3.org/2000/svg"'


def fir():
    W = H = 120
    rnd = random.Random(5)
    out = ['<rect width="120" height="120" fill="#0E3321"/>']

    def sprig(cx, cy, rot, sc=1.0):
        g = ['<g transform="translate(%g %g) rotate(%g) scale(%g)">' % (cx, cy, rot, sc)]
        g.append('<path d="M0 -34 L0 34" stroke="#2C6A44" stroke-width="2" stroke-linecap="round"/>')
        for i in range(-30, 31, 6):
            ln = 15 - abs(i) * .17
            g.append('<path d="M0 %d L%.1f %.1f M0 %d L%.1f %.1f" stroke="%s" stroke-width="2.2" stroke-linecap="round"/>'
                     % (i, ln, i - 8, i, -ln, i - 8, rnd.choice(['#1F5A38', '#256B43', '#2E7A4E'])))
        g.append('<circle cx="0" cy="-2" r="3" fill="#B3262E"/><circle cx="-5" cy="6" r="2.6" fill="#C42F37"/><circle cx="5" cy="9" r="2.6" fill="#A81F28"/>')
        g.append('</g>')
        return ''.join(g)
    out += [sprig(30, 32, 28), sprig(90, 92, -28), sprig(90, 30, -150, .8), sprig(30, 92, 150, .8)]
    return '<svg %s width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>' % (NS, W, H, W, H, ''.join(out))


def damask():
    W, H = 100, 120
    base, mid, gold = '#4E0C17', '#74182A', '#C9A24B'
    motif = ('<path d="M0 -40 C14 -26 16 -10 0 0 C-16 -10 -14 -26 0 -40Z" fill="%s"/>'
             '<path d="M0 0 C22 -4 34 8 24 22 C14 14 6 8 0 0Z M0 0 C-22 -4 -34 8 -24 22 C-14 14 -6 8 0 0Z" fill="%s"/>'
             '<path d="M0 0 C6 14 6 28 0 40 C-6 28 -6 14 0 0Z" fill="%s"/>'
             '<circle cx="0" cy="-8" r="3.2" fill="%s" opacity=".85"/>'
             '<path d="M-22 22 Q0 46 22 22" stroke="%s" stroke-width="1" fill="none" opacity=".6"/>') % (mid, mid, mid, gold, gold)
    g = lambda x, y: '<g transform="translate(%g %g) scale(.62)">%s</g>' % (x, y, motif)
    diam = '<path d="M50 0 L100 60 L50 120 L0 60Z" stroke="%s" stroke-width=".8" fill="none" opacity=".35"/>' % gold
    return ('<svg %s width="%d" height="%d" viewBox="0 0 %d %d"><rect width="100" height="120" fill="%s"/>%s%s%s%s%s</svg>'
            % (NS, W, H, W, H, base, diam, g(50, 60), g(0, 0), g(100, 0), g(0, 120) + g(100, 120)))


def wood():
    W, H, bw = 160, 200, 40
    rnd = random.Random(8)
    cols = ['#5B3A22', '#4E301C', '#63412A', '#563620', '#6A4730', '#4A2D1A']
    out = []
    for i in range(4):
        x = i * bw
        out.append('<rect x="%d" width="%d" height="%d" fill="%s"/>' % (x, bw, H, rnd.choice(cols)))
        for _ in range(9):
            gx = x + rnd.uniform(4, bw - 4)
            amp = rnd.uniform(.8, 2.4)
            out.append('<path d="M%.1f 0 C%.1f 60 %.1f 140 %.1f 200" stroke="#000" stroke-opacity="%.2f" stroke-width="%.1f" fill="none"/>'
                       % (gx, gx + amp, gx - amp, gx, rnd.uniform(.07, .17), rnd.uniform(.6, 1.4)))
        out.append('<rect x="%d" width="1.6" height="%d" fill="#1C0F08"/>' % (x, H))
        out.append('<rect x="%d" width="1" height="%d" fill="#fff" fill-opacity=".07"/>' % (x + 2, H))
    return '<svg %s width="%d" height="%d" viewBox="0 0 %d %d" preserveAspectRatio="none">%s</svg>' % (NS, W, H, W, H, ''.join(out))


def tartan():
    W = 96
    def band(vert):
        s = []
        for pos, w, c, o in [(0, 28, '#0F4A2A', .85), (34, 6, '#0A0A0A', .9), (46, 14, '#0F4A2A', .6), (66, 2, '#D9B84A', .9), (84, 4, '#0A0A0A', .7)]:
            s.append('<rect %s="%d" %s="%d" %s="%d" %s="%d" fill="%s" fill-opacity="%.2f"/>' % (
                'x' if vert else 'y', pos, 'y' if vert else 'x', 0, 'width' if vert else 'height', w, 'height' if vert else 'width', W, c, o))
        return ''.join(s)
    return '<svg %s width="%d" height="%d" viewBox="0 0 %d %d"><rect width="96" height="96" fill="#8A1B22"/>%s%s</svg>' % (NS, W, W, W, W, band(True), band(False))


def night():
    W = 200
    rnd = random.Random(21)
    o = ['<defs><linearGradient id="n" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0A1838"/><stop offset="1" stop-color="#14305E"/></linearGradient></defs><rect width="200" height="200" fill="url(#n)"/>']
    for _ in range(46):
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fff" fill-opacity="%.2f"/>' % (rnd.uniform(4, 196), rnd.uniform(4, 196), rnd.uniform(.4, 1.3), rnd.uniform(.35, .9)))
    for cx, cy, r in [(40, 50, 9), (140, 38, 7), (100, 120, 11), (165, 160, 8), (36, 150, 7)]:
        arms = ''.join('<path d="M0 -%d V%d" stroke="#CFE3FF" stroke-width="1.2" stroke-linecap="round" transform="rotate(%d)"/>' % (r, r, a) for a in (0, 60, 120))
        ticks = ''.join('<path d="M0 -%.1f l-2.4 -2.4 M0 -%.1f l2.4 -2.4" stroke="#CFE3FF" stroke-width=".9" transform="rotate(%d)"/>' % (r * .65, r * .65, a) for a in range(0, 360, 60))
        o.append('<g transform="translate(%d %d)" opacity=".55">%s%s</g>' % (cx, cy, arms, ticks))
    return '<svg %s width="200" height="200" viewBox="0 0 200 200">%s</svg>' % (NS, ''.join(o))


def plaster():
    rnd = random.Random(3)
    o = ['<rect width="200" height="200" fill="#CDB48E"/>']
    for _ in range(14):
        o.append('<ellipse cx="%.0f" cy="%.0f" rx="%.0f" ry="%.0f" fill="%s" fill-opacity=".10"/>' % (
            rnd.uniform(0, 200), rnd.uniform(0, 200), rnd.uniform(30, 70), rnd.uniform(20, 50), rnd.choice(['#fff', '#8A6B3E', '#E8D5B0'])))
    for _ in range(90):
        o.append('<circle cx="%.1f" cy="%.1f" r=".7" fill="#5A4426" fill-opacity=".18"/>' % (rnd.uniform(0, 200), rnd.uniform(0, 200)))
    return '<svg %s width="200" height="200" viewBox="0 0 200 200">%s</svg>' % (NS, ''.join(o))


# name -> (generator, CSS background-size, base colour)
WALLS = {
    'fir': (fir, 'auto calc(var(--xm-band) * .55)', '#0E3321'),
    'damask': (damask, 'auto calc(var(--xm-band) * .5)', '#4E0C17'),
    'wood': (wood, 'auto 100%', '#4E301C'),
    'tartan': (tartan, 'auto calc(var(--xm-band) * .45)', '#8A1B22'),
    'night': (night, 'auto calc(var(--xm-band) * .9)', '#0A1838'),
    'plaster': (plaster, 'auto calc(var(--xm-band) * .9)', '#CDB48E'),
}


def aurora():
    """Static northern-lights ribbons for the top of the night wall (no filters: layered translucent paths)."""
    def rib(y, amp, col, op, h):
        top = 'M0 %g C200 %g 350 %g 600 %g S1000 %g 1200 %g' % (y, y - amp, y + amp, y - amp / 2, y + amp, y)
        return ('<path d="%s V%g C1000 %g 800 %g 600 %g S200 %g 0 %gZ" fill="url(#%s)" opacity="%g"/>'
                % (top, y + h, y + h + amp, y + h - amp, y + h, y + h + amp, y + h, col, op))
    return ('<svg %s viewBox="0 0 1200 300" preserveAspectRatio="none">'
            '<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3EE6A0" stop-opacity=".55"/><stop offset="1" stop-color="#3EE6A0" stop-opacity="0"/></linearGradient>'
            '<linearGradient id="t" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#34C8D8" stop-opacity=".45"/><stop offset="1" stop-color="#34C8D8" stop-opacity="0"/></linearGradient>'
            '<linearGradient id="v" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9B6BFF" stop-opacity=".38"/><stop offset="1" stop-color="#9B6BFF" stop-opacity="0"/></linearGradient></defs>'
            '%s%s%s</svg>' % (NS, rib(20, 40, 'v', .9, 150), rib(40, 55, 't', .9, 170), rib(60, 45, 'g', 1, 190)))


def garland():
    """Tile of hanging paper stars on strings, 360 wide; repeats horizontally."""
    import math
    def star(cx, cy, r, fill):
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            rr = r if i % 2 == 0 else r * .42
            pts.append('%.1f,%.1f' % (cx + rr * math.cos(a), cy + rr * math.sin(a)))
        return '<polygon points="%s" fill="%s" stroke="#000" stroke-opacity=".25" stroke-width=".6" stroke-linejoin="round"/>' % (' '.join(pts), fill)
    items = [(30, 70, 13, '#F1D77A'), (80, 120, 10, '#E8EEF7'), (135, 55, 11, '#F1D77A'), (190, 140, 14, '#F1D77A'),
             (245, 85, 10, '#E8EEF7'), (295, 125, 12, '#F1D77A'), (335, 60, 9, '#E8EEF7')]
    o = []
    for cx, cy, r, f in items:
        o.append('<path d="M%d 0 L%d %.1f" stroke="#CFC7B0" stroke-opacity=".7" stroke-width="1"/>' % (cx, cx, cy - r))
        o.append(star(cx, cy, r, f))
    return '<svg %s width="360" height="170" viewBox="0 0 360 170">%s</svg>' % (NS, ''.join(o))
