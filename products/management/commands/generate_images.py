"""Детерминированная генерация SVG-изображений товаров (галерея: 3 варианта).

Палитра и мотив выбираются по хэшу названия; по ключевым словам в названии
(бабочка, ёлочка, берёзка, бусы, веточка, виноград, цветок, звезда,
сердце, птица, гриб, лист, солнце, луна, рыбка) рисуется подходящий мотив.

Файлы: static/products/p<id>/v1..v3.svg
Поля модели: image = products/p<id>/v1.svg, images = [v1, v2, v3] (относительно STATIC_ROOT).
"""

import zlib

from django.core.management.base import BaseCommand
from django.db.models import F

from products.models import Product


# --- Палитры: (фон, основной, вторичный, акцент-золото) ---------------------
PALETTES = [
    ("#fdf6ec", "#8a5a2b", "#c9975c", "#d9b45b"),
    ("#eef4ea", "#4a7a4f", "#7fae84", "#d9b45b"),
    ("#f3eef7", "#6b4f8a", "#9b7fc0", "#d9b45b"),
    ("#fdeef2", "#a04a5e", "#c97f92", "#d9b45b"),
    ("#eef2f7", "#3f5f8a", "#7f9fc9", "#d9b45b"),
    ("#fdf0e0", "#b57a2e", "#d9a05b", "#c9975c"),
]


def _qpoint(t, p0, p1, p2):
    x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
    y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
    return (round(x, 1), round(y, 1))


def _motif_butterfly(c1, c2, accent):
    s = [
        '<ellipse rx="46" ry="30" transform="translate(-42 -22) rotate(-25)" fill="%s" opacity="0.92"/>' % c1,
        '<ellipse rx="46" ry="30" transform="translate(42 -22) rotate(25)" fill="%s" opacity="0.92"/>' % c1,
        '<ellipse rx="34" ry="23" transform="translate(-36 26) rotate(18)" fill="%s" opacity="0.85"/>' % c2,
        '<ellipse rx="34" ry="23" transform="translate(36 26) rotate(-18)" fill="%s" opacity="0.85"/>' % c2,
        '<circle cx="-42" cy="-22" r="8" fill="#ffffff" opacity="0.55"/>',
        '<circle cx="42" cy="-22" r="8" fill="#ffffff" opacity="0.55"/>',
        '<ellipse rx="10" ry="46" fill="%s"/>' % c2,
        '<circle cy="-54" r="9" fill="%s"/>' % c2,
        '<path d="M-5 -60 Q-18 -78 -26 -80" stroke="%s" stroke-width="2.5" fill="none" stroke-linecap="round"/>' % c2,
        '<path d="M5 -60 Q18 -78 26 -80" stroke="%s" stroke-width="2.5" fill="none" stroke-linecap="round"/>' % c2,
        '<circle cx="-27" cy="-81" r="3" fill="%s"/>' % c2,
        '<circle cx="27" cy="-81" r="3" fill="%s"/>' % c2,
    ]
    return "".join(s)


def _motif_pine(c1, c2, accent):
    return "".join([
        '<rect x="-9" y="56" width="18" height="30" rx="4" fill="#8a5a2b"/>',
        '<path d="M0 -30 L88 86 L-88 86 Z" fill="%s" opacity="0.85"/>' % c1,
        '<path d="M0 -64 L74 46 L-74 46 Z" fill="%s" opacity="0.93"/>' % c1,
        '<path d="M0 -96 L58 8 L-58 8 Z" fill="%s"/>' % c2,
        '<circle cy="-96" r="6" fill="%s"/>' % accent,
    ])


def _motif_birch(c1, c2, accent):
    dashes = "".join(
        '<rect x="%s" y="%s" width="%s" height="6" rx="3" fill="#3a3a3a"/>' % (x, y, w)
        for x, y, w in [(-8, 2, 10), (2, 22, 8), (-9, 44, 9), (1, 66, 7), (-8, 84, 8)]
    )
    return "".join([
        '<circle cx="-30" cy="-40" r="27" fill="%s" opacity="0.9"/>' % c1,
        '<circle cx="30" cy="-44" r="27" fill="%s" opacity="0.9"/>' % c2,
        '<circle cy="-68" r="27" fill="%s"/>' % c1,
        '<rect x="-11" y="-24" width="22" height="112" rx="10" fill="#fdfdfb" stroke="#d8cbb8" stroke-width="2"/>',
        dashes,
    ])


def _motif_beads(c1, c2, accent):
    p0, p1, p2 = (-85, -28), (0, 34), (85, -28)
    s = ['<path d="M-85 -28 Q0 34 85 -28" stroke="%s" stroke-width="3" fill="none"/>' % accent]
    colors = [c1, c2, accent]
    for i, t in enumerate([0.06, 0.2, 0.34, 0.5, 0.66, 0.8, 0.94]):
        x, y = _qpoint(t, p0, p1, p2)
        s.append('<circle cx="%.1f" cy="%.1f" r="15" fill="%s" stroke="%s" stroke-width="1.5"/>' % (x, y, colors[i % 3], "#ffffff"))
        s.append('<circle cx="%.1f" cy="%.1f" r="4" fill="#ffffff" opacity="0.6" transform="translate(-4 -5)"/>' % (x, y))
    return "".join(s)


def _motif_branch(c1, c2, accent):
    p0, p1, p2 = (-82, 42), (0, -12), (82, -52)
    s = ['<path d="M-82 42 Q0 -12 82 -52" stroke="#6b4a2a" stroke-width="5" fill="none" stroke-linecap="round"/>']
    for i, t in enumerate([0.14, 0.3, 0.46, 0.62, 0.78, 0.92]):
        x, y = _qpoint(t, p0, p1, p2)
        ang = -28 + (i % 2) * 56
        off = -16 if i % 2 == 0 else 16
        s.append('<ellipse rx="22" ry="11" transform="translate(%.1f %.1f) rotate(%s)" fill="%s" opacity="0.9"/>'
                 % (x, y + off * 0.35, ang, c1 if i % 2 == 0 else c2))
    s.append('<circle cx="82" cy="-52" r="7" fill="%s"/>' % accent)
    return "".join(s)


def _motif_grape(c1, c2, accent):
    s = [
        '<line x1="0" y1="-58" x2="0" y2="-30" stroke="#6b4a2a" stroke-width="4"/>',
        '<ellipse cx="-24" cy="-58" rx="22" ry="12" transform="rotate(-20 -24 -58)" fill="%s"/>' % c1,
        '<ellipse cx="24" cy="-60" rx="22" ry="12" transform="rotate(20 24 -60)" fill="%s"/>' % c2,
    ]
    rows = [(-38, 3), (-14, 4), (10, 3), (34, 2), (58, 1)]
    i = 0
    for y, n in rows:
        for j in range(n):
            x = (j - (n - 1) / 2) * 27
            s.append('<circle cx="%.1f" cy="%.1f" r="14" fill="%s" stroke="#ffffff" stroke-width="1.5"/>'
                     % (x, y, c1 if i % 2 == 0 else c2))
            s.append('<circle cx="%.1f" cy="%.1f" r="3.5" fill="#ffffff" opacity="0.6" transform="translate(-4 -5)"/>' % (x, y))
            i += 1
    return "".join(s)


def _motif_flower(c1, c2, accent):
    s = []
    for i in range(6):
        s.append('<ellipse rx="25" ry="45" cy="-46" transform="rotate(%s)" fill="%s" opacity="0.9"/>' % (i * 60, c1 if i % 2 == 0 else c2))
    s.append('<circle r="21" fill="%s"/>' % accent)
    s.append('<circle r="21" fill="none" stroke="#ffffff" stroke-width="2" opacity="0.5"/>')
    return "".join(s)


def _motif_star(c1, c2, accent):
    pts = []
    import math
    for i in range(10):
        r = 88 if i % 2 == 0 else 38
        a = math.pi / 2 * -1 + i * math.pi / 5
        pts.append("%.1f,%.1f" % (r * math.cos(a), r * math.sin(a)))
    return (
        '<polygon points="%s" fill="%s" stroke="%s" stroke-width="3" stroke-linejoin="round"/>'
        % (" ".join(pts), c1, accent)
    ) + '<circle r="26" fill="%s" opacity="0.85"/>' % c2 + '<circle r="9" fill="%s"/>' % accent


def _motif_heart(c1, c2, accent):
    return (
        '<path d="M 0 66 C -84 10 -60 -74 0 -30 C 60 -74 84 10 0 66 Z" fill="%s"/>' % c1
    ) + (
        '<path d="M 0 66 C -84 10 -60 -74 0 -30 C 60 -74 84 10 0 66 Z" fill="none" stroke="%s" stroke-width="3"/>' % c2
    ) + '<ellipse cx="-26" cy="-22" rx="14" ry="22" transform="rotate(-28 -26 -22)" fill="#ffffff" opacity="0.35"/>'


def _motif_bird(c1, c2, accent):
    return "".join([
        '<path d="M-40 6 L-84 -12 L-78 22 Z" fill="%s"/>' % c2,
        '<path d="M-38 18 L-86 34 L-72 46 Z" fill="%s" opacity="0.85"/>' % c2,
        '<ellipse cx="0" cy="12" rx="46" ry="35" fill="%s"/>' % c1,
        '<circle cx="40" cy="-28" r="21" fill="%s"/>' % c1,
        '<polygon points="58,-32 80,-24 58,-16" fill="%s"/>' % accent,
        '<circle cx="46" cy="-33" r="4" fill="#26201a"/>',
        '<circle cx="47.5" cy="-34.5" r="1.4" fill="#ffffff"/>',
        '<ellipse rx="30" ry="18" transform="translate(-8 2) rotate(-22)" fill="%s"/>' % c2,
        '<line x1="-16" y1="48" x2="18" y2="48" stroke="#6b4a2a" stroke-width="4" stroke-linecap="round"/>',
        '<line x1="-10" y1="44" x2="-10" y2="49" stroke="#6b4a2a" stroke-width="3"/>',
        '<line x1="10" y1="44" x2="10" y2="49" stroke="#6b4a2a" stroke-width="3"/>',
    ])


def _motif_mushroom(c1, c2, accent):
    dots = "".join(
        '<circle cx="%s" cy="%s" r="%s" fill="#ffffff" opacity="0.75"/>' % (x, y, r)
        for x, y, r in [(-34, -42, 9), (6, -60, 8), (36, -40, 7), (-12, -28, 5), (24, -24, 5)]
    )
    return "".join([
        '<rect x="-21" y="-10" width="42" height="66" rx="13" fill="#f5ede0" stroke="#d8cbb8" stroke-width="2"/>',
        '<path d="M -74 -10 Q 0 -98 74 -10 Q 0 10 -74 -10 Z" fill="%s"/>' % c1,
        '<path d="M -74 -10 Q 0 -98 74 -10 Q 0 10 -74 -10 Z" fill="none" stroke="%s" stroke-width="3"/>' % c2,
        dots,
    ])


def _motif_leaf(c1, c2, accent):
    veins = [
        '<line x1="0" y1="0" x2="-26" y2="-26" stroke="%s" stroke-width="2"/>',
        '<line x1="0" y1="-24" x2="26" y2="-44" stroke="%s" stroke-width="2"/>',
        '<line x1="0" y1="16" x2="-24" y2="40" stroke="%s" stroke-width="2"/>',
        '<line x1="0" y1="-44" x2="24" y2="-64" stroke="%s" stroke-width="2"/>',
    ]
    return (
        '<path d="M 0 -82 C 62 -42 62 42 0 82 C -62 42 -62 -42 0 -82 Z" fill="%s"/>' % c1
    ) + (
        '<path d="M 0 -82 C 62 -42 62 42 0 82 C -62 42 -62 -42 0 -82 Z" fill="none" stroke="%s" stroke-width="3"/>' % c2
    ) + '<line x1="0" y1="-72" x2="0" y2="72" stroke="%s" stroke-width="3"/>' % c2 + "".join(v % c2 for v in veins)


def _motif_sun(c1, c2, accent):
    rays = []
    import math
    for i in range(12):
        a = i * math.pi / 6
        x1, y1 = 58 * math.cos(a), 58 * math.sin(a)
        x2, y2 = 90 * math.cos(a), 90 * math.sin(a)
        rays.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="6" stroke-linecap="round"/>'
                    % (x1, y1, x2, y2, accent if i % 2 == 0 else c2))
    return ''.join(rays) + '<circle r="46" fill="%s"/>' % c1 + '<circle r="30" fill="%s"/>' % c2 + '<circle r="11" fill="%s"/>' % accent


def _motif_moon(c1, c2, accent):
    return (
        '<mask id="mc"><rect x="-110" y="-110" width="220" height="220" fill="#ffffff"/>'
        '<circle cx="34" cy="-26" r="72" fill="#000000"/></mask>'
    ) + '<circle r="78" fill="%s" mask="url(#mc)"/>' % c1 + (
        '<circle cx="-52" cy="-52" r="5" fill="%s"/><circle cx="-70" cy="6" r="4" fill="%s"/><circle cx="-44" cy="40" r="3.5" fill="%s"/>'
        % (accent, accent, accent)
    )


def _motif_fish(c1, c2, accent):
    return "".join([
        '<path d="M-52 0 L-94 -32 L-86 0 L-94 32 Z" fill="%s"/>' % c2,
        '<ellipse rx="56" ry="34" fill="%s"/>' % c1,
        '<path d="M-8 -30 Q 8 0 -8 30" stroke="%s" stroke-width="2.5" fill="none" opacity="0.7"/>' % c2,
        '<path d="M14 -33 Q 30 0 14 33" stroke="%s" stroke-width="2.5" fill="none" opacity="0.7"/>' % c2,
        '<circle cx="34" cy="-8" r="5" fill="#26201a"/>',
        '<circle cx="35.5" cy="-9.5" r="1.6" fill="#ffffff"/>',
        '<path d="M56 -4 Q 62 0 56 5" stroke="#26201a" stroke-width="2.5" fill="none" stroke-linecap="round"/>',
        '<circle cx="76" cy="-44" r="5" fill="%s" opacity="0.6"/>' % accent,
        '<circle cx="90" cy="-58" r="3.5" fill="%s" opacity="0.6"/>' % accent,
    ])


MOTIFS = {
    'butterfly': _motif_butterfly, 'pine': _motif_pine, 'birch': _motif_birch,
    'beads': _motif_beads, 'branch': _motif_branch, 'grape': _motif_grape,
    'flower': _motif_flower, 'star': _motif_star, 'heart': _motif_heart,
    'bird': _motif_bird, 'mushroom': _motif_mushroom, 'leaf': _motif_leaf,
    'sun': _motif_sun, 'moon': _motif_moon, 'fish': _motif_fish,
}

KEYWORDS = [
    ('бабочк', 'butterfly'),
    ('ёлочк', 'pine'), ('елочк', 'pine'), ('сосн', 'pine'),
    ('берёзк', 'birch'), ('березк', 'birch'),
    ('бус', 'beads'),
    ('веточк', 'branch'), ('ветв', 'branch'),
    ('виноград', 'grape'),
    ('цвет', 'flower'), ('ромашк', 'flower'), ('тюльп', 'flower'), ('орхид', 'flower'), ('пион', 'flower'),
    ('звезд', 'star'), ('звёзд', 'star'),
    ('серд', 'heart'),
    ('птиц', 'bird'), ('сиз', 'bird'), ('голуб', 'bird'), ('вороб', 'bird'),
    ('гриб', 'mushroom'), ('мухомор', 'mushroom'),
    ('лист', 'leaf'),
    ('солнц', 'sun'),
    ('лун', 'moon'),
    ('рыбк', 'fish'), ('рыб', 'fish'),
]

DEFAULT_MOTIFS = ['flower', 'star', 'leaf', 'sun', 'heart', 'butterfly', 'bird', 'mushroom', 'moon', 'fish']


def pick_motif(name):
    low = name.lower()
    for kw, kind in KEYWORDS:
        if kw in low:
            return kind
    return DEFAULT_MOTIFS[zlib.crc32(name.encode("utf-8")) % len(DEFAULT_MOTIFS)]


def build_svg(name, kind, variant):
    h = zlib.crc32(name.encode("utf-8"))
    bg, c1, c2, accent = PALETTES[(h + variant) % len(PALETTES)]
    rot = [0, 14, -12][variant]
    scale = [1.0, 0.92, 0.85][variant]
    motif = MOTIFS[kind](c1, c2, accent)
    dots = "".join(
        '<circle cx="%d" cy="%d" r="5"/>' % (x, y)
        for x, y in [(34, 36), (366, 34), (36, 364), (364, 366), (200, 28), (26, 200)]
    )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400" viewBox="0 0 400 400" role="img" aria-label="{name}">\n'
        '  <rect width="400" height="400" rx="28" fill="{bg}"/>\n'
        '  <g opacity="0.3" fill="{accent}">{dots}</g>\n'
        '  <circle cx="200" cy="188" r="130" fill="#ffffff" opacity="0.55"/>\n'
        '  <circle cx="200" cy="188" r="130" fill="none" stroke="{accent}" stroke-width="6"/>\n'
        '  <circle cx="200" cy="188" r="116" fill="none" stroke="{accent}" stroke-width="2" opacity="0.55"/>\n'
        '  <g transform="translate(200 188) rotate({rot}) scale({scale})">{motif}</g>\n'
        '  <line x1="200" y1="324" x2="200" y2="344" stroke="{accent}" stroke-width="5" stroke-linecap="round"/>\n'
        '  <circle cx="200" cy="350" r="6" fill="{accent}"/>\n'
        '</svg>\n'
    ).format(name=name.replace('"', "'"), bg=bg, accent=accent, dots=dots, rot=rot, scale=scale, motif=motif)


class Command(BaseCommand):
    help = "Генерация SVG-галереи (3 варианта) для каждого товара"

    def add_arguments(self, parser):
        parser.add_argument('--only', type=int, default=None, help="Только товар с этим id")

    def handle(self, *args, **options):
        from pathlib import Path
        qs = Product.objects.order_by("id")
        if options.get("only"):
            qs = qs.filter(pk=options["only"])
        base = Path("static/products")
        base.mkdir(parents=True, exist_ok=True)
        count = 0
        for product in qs:
            kind = pick_motif(product.name)
            folder = base / ("p%d" % product.pk)
            folder.mkdir(parents=True, exist_ok=True)
            paths = []
            for v in range(3):
                rel = "products/p%d/v%d.svg" % (product.pk, v + 1)
                (folder / ("v%d.svg" % (v + 1))).write_text(build_svg(product.name, kind, v), encoding="utf-8")
                paths.append(rel)
            Product.objects.filter(pk=product.pk).update(image=paths[0], images=paths)
            count += 1
            self.stdout.write("  %s -> %s (мотив: %s)" % (product.name, kind, " ".join(paths)))
        self.stdout.write(self.style.SUCCESS("Готово: %d товаров, %d файлов SVG." % (count, count * 3)))
