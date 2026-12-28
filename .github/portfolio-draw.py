"""Draws the pictures of the profile page into assets/page. Run it by hand after a change in portfolio.json.

    python3 .github/portfolio-draw.py FONTS

FONTS is a folder with InterVariable.ttf (Inter 4.1) and Archivo.ttf (the variable font that also has a width axis).
Both are free fonts under the Open Font License. The script needs numpy, fonttools and uharfbuzz.

A picture in a README can't load a font, so all text is drawn as outlines. Every picture is written four times: for a
computer and for a phone, each for a dark and a light page.
"""
import io
import json
import math
import re
import sys
from functools import cache
from pathlib import Path
from xml.etree import ElementTree
from xml.sax.saxutils import escape

import numpy as np
import uharfbuzz as hb
from fontTools import subset
from fontTools.pens.basePen import BasePen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "assets" / "page"
PAGE = json.loads((HERE / "portfolio.json").read_text())
FILES = {"inter": "InterVariable.ttf", "archivo": "Archivo.ttf"}

WIDE, NARROW = 846, 308  # how wide GitHub shows a README on a computer and on a phone
DARK = dict(page="#0d1117", ink="#f2f4f7", dim="#8d96a0", faint="#363e48", rule="#2b323b", hot="#ff5c1f")
LIGHT = dict(page="#ffffff", ink="#101216", dim="#626b75", faint="#cdd2d8", rule="#d9dde2", hot="#f4480a")


# ---- small helpers

def num(value, digits=2):
    text = f"{value:.{digits}f}".rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def mix(a, b, share):
    pairs = ((int(a[k:k + 2], 16), int(b[k:k + 2], 16)) for k in (1, 3, 5))
    return "#" + "".join(f"{round(x * (1 - share) + y * share):02x}" for x, y in pairs)


def svg(width, height, body, label, css=""):
    size = f'viewBox="0 0 {num(width)} {num(height)}" width="{num(width)}" height="{num(height)}"'
    style = f"<style>{css}</style>" if css else ""
    label = escape(label, {'"': "&quot;"})
    return f'<svg xmlns="http://www.w3.org/2000/svg" {size} role="img" aria-label="{label}">{style}{body}</svg>'


# ---- text as outlines

class Edges(BasePen):
    """Turns an outline into straight edges (x0, y0, x1, y1)."""

    def __init__(self, glyphs, scale, dx, dy):
        super().__init__(glyphs)
        self.edges, self.scale, self.dx, self.dy = [], scale, dx, dy

    def place(self, p):
        return p[0] * self.scale + self.dx, self.dy - p[1] * self.scale

    def run(self, points):
        for p in points:
            self.edges.append((*self.at, *p))
            self.at = p

    def _moveTo(self, p):
        self.start = self.at = self.place(p)

    def _lineTo(self, p):
        self.run([self.place(p)])

    def _qCurveToOne(self, c, p):
        a, c, p = self.at, self.place(c), self.place(p)
        self.run([tuple((1 - t) ** 2 * a[k] + 2 * t * (1 - t) * c[k] + t * t * p[k] for k in (0, 1))
                  for t in np.linspace(0, 1, 9)[1:]])

    def _curveToOne(self, c, d, p):
        a, c, d, p = self.at, self.place(c), self.place(d), self.place(p)
        self.run([tuple((1 - t) ** 3 * a[k] + 3 * t * (1 - t) ** 2 * c[k] + 3 * t * t * (1 - t) * d[k] + t ** 3 * p[k]
                        for k in (0, 1)) for t in np.linspace(0, 1, 11)[1:]])

    def _closePath(self):
        if self.start != self.at:
            self.run([self.start])


@cache
def small_font(name):
    """A font with only the letters of this page. That makes the cuts below many times faster."""
    font, data = TTFont(Path(sys.argv[1]) / FILES[name]), io.BytesIO()
    subsetter = subset.Subsetter(subset.Options(layout_features=["*"]))
    subsetter.populate(text=json.dumps(PAGE, ensure_ascii=False) + "satyı soon")
    subsetter.subset(font)
    font.save(data)
    return data.getvalue()


@cache
def cut(name, axes):
    """One cut of a variable font, for example a certain weight and width."""
    font, axes, data = TTFont(io.BytesIO(small_font(name))), dict(axes), io.BytesIO()
    limits = {a.axisTag: min(max(axes.get(a.axisTag, a.defaultValue), a.minValue), a.maxValue) for a in font["fvar"].axes}
    instantiateVariableFont(font, limits).save(data)
    font = TTFont(io.BytesIO(data.getvalue()))
    return font, font.getGlyphSet(), font.getGlyphOrder(), hb.Font(hb.Face(hb.Blob(data.getvalue())))


class Type:
    """A cut of a font at one size. track is extra space between letters, in thousandths of the size."""

    def __init__(self, name, size, track=0, **axes):
        self.font, self.glyphs, self.order, self.shaper = cut(name, tuple(sorted(axes.items())))
        self.size, self.scale = size, size / self.font["head"].unitsPerEm
        self.track, self.x_height = track * size / 1000, self.font["OS/2"].sxHeight * self.scale

    def shape(self, text):
        """The glyphs of a text: name, step to the next one, and small shifts."""
        buffer = hb.Buffer()
        buffer.add_str(text)
        buffer.guess_segment_properties()
        hb.shape(self.shaper, buffer, {"kern": True, "liga": self.track == 0})
        s = self.scale
        return [(self.order[i.codepoint], p.x_advance * s + self.track, p.x_offset * s, p.y_offset * s)
                for i, p in zip(buffer.glyph_infos, buffer.glyph_positions)]

    def width(self, text):
        return sum(step for _, step, _, _ in self.shape(text)) - self.track

    def draw(self, text, x, y, fill, end=False):
        """The text with its left side on x, or its right side when end is set."""
        if end:
            x -= self.width(text)
        out = []
        for name, step, dx, dy in self.shape(text):
            pen = SVGPathPen(self.glyphs, ntos=num)
            self.glyphs[name].draw(TransformPen(pen, (self.scale, 0, 0, -self.scale, x + dx, y - dy)))
            out.append(pen.getCommands())
            x += step
        return f'<path fill="{fill}" d="{"".join(out)}"/>'

    def draw_flush(self, text, x, y, fill):
        """Like draw, but the ink of the first letter starts exactly on x. Large text needs that to line up."""
        return self.draw(text, x - self.letters(text[0])[0][:, [0, 2]].min(), y, fill)

    def letters(self, text):
        """The edges of every letter that has ink, in order."""
        out, x = [], 0
        for name, step, dx, dy in self.shape(text):
            pen = Edges(self.glyphs, self.scale, x + dx, -dy)
            self.glyphs[name].draw(pen)
            x += step
            if pen.edges:
                out.append(np.array(pen.edges))
        return out

    def box(self, text):
        edges = np.concatenate(self.letters(text))
        xs, ys = edges[:, [0, 2]], edges[:, [1, 3]]
        return xs.min(), ys.min(), xs.max(), ys.max()


def inter(size, weight=500, track=0):
    return Type("inter", size, track, wght=weight, opsz=32 if size > 24 else 14 + max(0, size - 14))


def inter_to_fit(text, width, weight, track):
    return inter(width / inter(100, weight, track).width(text) * 100, weight, track)


# ---- the name: its letters are made of dots that never rest, only the dot on the i stands still

LEVELS = 5  # sizes of dot, from the edge of a letter to its middle
MOMENTS = 16  # points in the wave a dot can start from
WAVE = 5.12  # seconds from one swell to the next


def dots(cells):
    """Grid cells as path data. With round ends and the dash pattern "0 1", every whole step of a line is one dot."""
    rows, out = {}, []
    for i, j in cells:
        rows.setdefault(j, set()).add(i)
    for j in sorted(rows):
        xs = sorted(rows[j])
        first = xs[0]
        for x, following in zip(xs, xs[1:] + [None]):
            if following != x + 1:
                out.append(f"M{first} {j}h{x - first or ''}.1")
                first = following
    return "".join(out)


def cover(edges, cols, rows, fine=6):
    """How much of each cell the shape covers, 0 to 1."""
    offsets = (np.arange(fine) + .5) / fine
    xs, ys = ((np.arange(n)[:, None] + offsets).ravel() for n in (cols, rows))
    winding = np.zeros((len(ys), len(xs)), int)
    for x0, y0, x1, y1 in edges:
        if y0 == y1:
            continue
        low, high, way = (y0, y1, 1) if y0 < y1 else (y1, y0, -1)
        hit = np.where((ys >= low) & (ys < high))[0]
        if len(hit):
            cross = x0 + (ys[hit] - y0) / (y1 - y0) * (x1 - x0)
            winding[hit] += way * (xs[None, :] < cross[:, None])
    return (winding != 0).reshape(rows, fine, cols, fine).mean((1, 3))


def crisp(font, text, x, y, cols, rows):
    """cover for a text. Every letter moves by less than half a cell, so that its stems land on whole dots."""
    out = np.zeros((rows, cols))
    for edges in font.letters(text):
        edges = edges + [x, y, x, y]
        left = max(0, int(edges[:, [0, 2]].min()) - 2)
        n = min(cols, int(edges[:, [0, 2]].max()) + 3) - left
        tries = [cover(edges - [left - s, 0, left - s, 0], n, rows) for s in np.linspace(-.45, .45, 10)]
        out[:, left:left + n] = np.maximum(out[:, left:left + n], min(tries, key=lambda c: (c * (1 - c)).sum()))
    return out


def widen(text, size, weight, cells):
    """The cut of Archivo, from narrow to wide, that makes the text that many cells wide."""
    def make(width):
        return Type("archivo", size, wght=weight, wdth=width)

    def span(font):
        left, _, right, _ = font.box(text)
        return right - left

    low, high = 62, 125
    while high - low > 1:
        middle = (low + high) // 2
        low, high = (middle, high) if span(make(middle)) < cells else (low, middle)
    return min((make(low), make(high)), key=lambda font: abs(span(font) - cells))


def dot_size(level, moment):
    return (.3 + .62 * level / LEVELS) * (.75 + .25 * math.cos(2 * math.pi * moment / MOMENTS))


def wave_css(steps):
    """The dots swell and shrink in place, a little later the further they are from the calm dot.

    From one moment to the next they change in a few steps, all at once. Every step is work for the browser.
    """
    css = f".w{{animation:{WAVE:g}s steps({steps}) calc(var(--q)*{-WAVE / MOMENTS:g}s) infinite}}"
    for level in range(1, LEVELS + 1):
        frames = (f"{100 * k / MOMENTS:g}%{{stroke-width:{dot_size(level, k):.3f}}}" for k in range(MOMENTS + 1))
        css += f".w{level}{{animation-name:w{level}}}@keyframes w{level}{{{''.join(frames)}}}"
    return css + "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def dotted_name(c, width, cells, x_height, wavelength, share):
    """The word satyi as a drawing and its height. It takes a share of the width, small dots fill the rest."""
    cols = round(cells / share)
    font = widen("satyı", 100 * x_height / Type("archivo", 100, wght=760, wdth=100).x_height, 760, cells - 1.7)
    left, top, _, bottom = font.box("satyı")
    shift = .45 - left
    # the round dot, taken from the real i
    dot = np.concatenate(font.letters("satyi"))
    dot = dot[(dot[:, 1] < -x_height * 1.06) & (dot[:, 0] > font.width("saty"))]
    x0, x1, y0, y1 = dot[:, 0].min(), dot[:, 0].max(), dot[:, 1].min(), dot[:, 1].max()
    radius = (x1 - x0) / 2 * 1.12
    base = math.ceil(max(-top, radius - (y0 + y1) / 2) + 1.4)
    rows = math.ceil(base + bottom + .4)
    cx, cy = (x0 + x1) / 2 + shift, (y0 + y1) / 2 + base
    levels = np.round(crisp(font, "satyı", shift, base, cols, rows) ** .8 * LEVELS).astype(int)

    background, letters = [], {}
    for j in range(rows):
        for i in range(cols):
            away = math.hypot(i + .5 - cx, j + .5 - cy)
            if away < radius + .62:
                continue
            if levels[j, i]:
                letters.setdefault((levels[j, i], int(-away / wavelength % 1 * MOMENTS)), []).append((i, j))
            else:
                background.append((i, j))

    size = width / cols
    body = (f'<g transform="translate(0 0) scale({size:.5g}) translate(.5 .5)" fill="none" stroke-linecap="round">'
            f'<path stroke="{c["faint"]}" stroke-width="0.200" stroke-dasharray="0 1" d="{dots(background)}"/>')
    for (level, moment), at in sorted(letters.items()):
        body += (f'<path class="w w{level}" stroke="{mix(c["faint"], c["ink"], .25 + .75 * level / LEVELS)}" '
                 f'style="--q:{moment}" stroke-width="{dot_size(level, moment):.2f}" stroke-dasharray="0 1" d="{dots(at)}"/>')
    body += f'<circle cx="{num(cx - .5)}" cy="{num(cy - .5)}" r="{num(radius)}" fill="{c["hot"]}"/></g>'
    return body, rows * size


# ---- the pictures, first for a computer, then for a phone

FIRST, BUSY, CALM = PAGE["headline"]
TOP_LABEL = f"satyi. {FIRST} {BUSY} {CALM} {PAGE['about']}"


def top_wide(c):
    body, height = dotted_name(c, WIDE, 90, 18, 27, .65)
    before, y = f"{FIRST} {BUSY} ", height + 60
    font = inter_to_fit(before + CALM, WIDE + 2, 600, -28)
    body += font.draw_flush(before, 0, y, c["ink"])
    body += font.draw(CALM, font.width(before + CALM[0]) - font.width(CALM[0]) - 2, y, c["hot"])
    body += inter(19).draw(PAGE["about"], 0, y + 40, c["dim"])
    return svg(WIDE, y + 78, body, TOP_LABEL, wave_css(4))


def top_narrow(c):
    # a phone does not show the "about" line, there it is only in the alt text
    body, height = dotted_name(c, NARROW, 60, 12, 18, .72)
    before = f"{BUSY} "
    font = inter_to_fit(before + CALM, NARROW - 2, 600, -28)
    y1, y2 = height + 8 + font.size, height + 8 + font.size * 2.02
    body += font.draw_flush(FIRST, 0, y1, c["ink"]) + font.draw_flush(before, 0, y2, c["ink"])
    x = font.width(before + CALM[0]) - font.width(CALM[0]) - font.size * .04
    # the dots are smaller on a phone, so half as many steps still look as small as on a computer
    return svg(NARROW, y2 + 34, body + font.draw(CALM, x, y2, c["hot"]), TOP_LABEL, wave_css(2))


def arrow(x, y, size, color, stroke):
    a, b = num(size * .22), num(size * .78)
    return (f'<path fill="none" stroke="{color}" stroke-width="{stroke}" stroke-linecap="square" '
            f'd="M{x} {y}l{size} -{size}M{num(x + size * .22)} {num(y - size)}h{b}v{b}"/>')


def row_wide(c, name, summary, soon):
    body = f'<path stroke="{c["rule"]}" d="M0 .5h{WIDE}"/>'
    body += inter(31, 600, -18).draw(name, -1, 43, c["dim"] if soon else c["ink"])
    body += inter(17, 480).draw(summary, 246, 42, c["dim"])
    body += inter(15).draw("soon", WIDE, 41.5, c["dim"], end=True) if soon else arrow(WIDE - 17, 42, 15, c["hot"], 2.6)
    return svg(WIDE, 65, body, row_label(name, summary, soon))


def row_narrow(c, name, summary, soon):
    small = inter(13.1, 480, -6)
    if small.width(summary) > NARROW:
        sys.exit(f"{name}: the summary is {small.width(summary) - NARROW:.0f} pixels too long for a phone")
    body = f'<path stroke="{c["rule"]}" d="M0 .5h{NARROW}"/>'
    body += inter(24, 600, -15).draw(name, -1, 32, c["dim"] if soon else c["ink"]) + small.draw(summary, 0, 54, c["dim"])
    body += inter(13.5).draw("soon", NARROW, 31, c["dim"], end=True) if soon else arrow(NARROW - 14, 31, 12.5, c["hot"], 2.3)
    return svg(NARROW, 71, body, row_label(name, summary, soon))


def row_label(name, summary, soon):
    return f"{name}. {summary}" + (" Not public yet." if soon else "")


def tools(c, width, left, line, title_size, item_size):
    """A block for each group. left holds the left side of every column."""
    title, item = inter(title_size), inter(item_size, 560)
    body, y = f'<path stroke="{c["rule"]}" d="M0 .5h{width}"/>', 0
    for n, (heading, names) in enumerate(PAGE["tools"].items()):
        x, y = left[n % len(left)], n // len(left) * 118
        body += title.draw(heading, x, y + 32, c["hot"])
        if width == NARROW:  # too long for half a phone
            names = [part for name in names for part in name.replace("Backup Server", "Backup|Server").split("|")]
        for k, name in enumerate(names):
            body += item.draw(name, x, y + 32 + line * (k + 1) + 2, c["ink"])
    label = " ".join(f"{heading} {', '.join(names[:-1])} and {names[-1]}." for heading, names in PAGE["tools"].items())
    return svg(width, y + 32 + line * 3 + 12, body, label)


def tools_wide(c):
    return tools(c, WIDE, [0, 246, 445, 686], 29, 15, 19)


def tools_narrow(c):
    return tools(c, NARROW, [0, 162], 24, 13.5, 16.5)


# ---- the four files of a picture

def add_css(picture, css, body=""):
    if "<style>" not in picture:
        picture = picture.replace('">', '"><style></style>', 1)
    return picture.replace("</style>", f"{css}</style>{body}", 1)


def phone_pair(draw):
    """The dark and the light phone picture.

    GitHub shows these by the theme of the device, which is wrong for a visitor who has picked the other theme on
    GitHub. So both bring their own page color to stay readable. Chrome and Firefox also tell a picture whether the page
    is dark. Then the light one turns dark, and neither needs its page color. Safari always says light.
    """
    dark, light = draw(DARK), draw(LIGHT)
    height = re.search(r'height="([\d.]+)"', dark)[1]
    names = {}
    colors = re.compile("#[0-9a-f]{6}")
    pairs = iter(list(zip(colors.findall(light), colors.findall(dark), strict=True)))
    both = colors.sub(lambda _: f"var(--{names.setdefault(next(pairs), f'c{len(names)}')})", light)

    def values(k):
        return "svg{" + ";".join(f"--{name}:{pair[k]}" for pair, name in names.items()) + "}"

    def page(color):
        return f'<path class="page" fill="{color}" d="M0 0h{NARROW}v{height}H0z"/>'

    on_dark = "@media (prefers-color-scheme:dark){%s.page{display:none}}"
    return (add_css(dark, on_dark % "", page(DARK["page"])),
            add_css(both, values(0) + on_dark % values(1), page(LIGHT["page"])))


def save(name, wide, narrow):
    phone_dark, phone_light = phone_pair(narrow)
    for kind, picture in (("dark", wide(DARK)), ("light", wide(LIGHT)), ("phone-dark", phone_dark), ("phone-light", phone_light)):
        ElementTree.fromstring(picture)  # stops here if a browser couldn't read the picture
        (OUT / f"{name}-{kind}.svg").write_text(picture + "\n")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.svg"):
        old.unlink()
    save("top", top_wide, top_narrow)
    save("tools", tools_wide, tools_narrow)
    for project in PAGE["projects"]:
        # a project that isn't public yet also gets the picture for the day it is
        for soon in (False, True) if project.get("soon") else (False,):
            text = project["name"], project["summary"], soon
            save(project["slug"] + ("-soon" if soon else ""),
                 lambda c: row_wide(c, *text), lambda c: row_narrow(c, *text))
    print(len(list(OUT.glob("*.svg"))), "pictures in", OUT.relative_to(HERE.parent))
