"""
engine.py — a small typographic/layout engine for the Persian RTL roadmap PDF.

Why this exists: the PDF is built from vector shapes + MuPDF's HTML text engine
(which performs Arabic/Persian shaping and bidi correctly). Text is measured
with HarfBuzz so cards, chips and centred labels get exact optical widths.
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pymupdf
import uharfbuzz as hb

# --------------------------------------------------------------------------- #
# page + paths
# --------------------------------------------------------------------------- #
PW, PH = 595.276, 841.890            # A4
ML, MR = 46.0, 46.0                  # side margins
MT, MB = 40.0, 46.0
CW = PW - ML - MR                    # content width  (503.28)
X_R = PW - MR                        # right edge of the content column (RTL anchor)
X_L = ML                             # left edge

FONT_DIR = Path(__file__).resolve().parent / "assets" / "fonts"
ARCHIVE = pymupdf.Archive(str(FONT_DIR))

# --------------------------------------------------------------------------- #
# palette
# --------------------------------------------------------------------------- #
INK        = "#08111F"   # deepest navy (dark pages)
INK_2      = "#0C1B31"
INK_3      = "#122744"
WHITE      = "#FFFFFF"

TEXT       = "#111C2B"   # body copy on light pages
HEAD       = "#0A1524"   # headings
MUTED      = "#56677F"
FAINT      = "#8A99AC"
LINE       = "#E3EAF3"
LINE_2     = "#CFD9E8"
SURF       = "#F5F8FC"
SURF_2     = "#EDF2F9"

CYAN       = "#0EA5BF"
CYAN_L     = "#22D3EE"
MINT       = "#0FA774"
SKY        = "#2E7FE8"
INDIGO     = "#5B5BD6"
VIOLET     = "#8B5CF6"
AMBER      = "#DF8B08"
ROSE       = "#DE3F5B"

# phase colours (1..5)
PHASE_COLOR = {1: "#2E7FE8", 2: "#5B5BD6", 3: "#0EA5BF", 4: "#8B5CF6", 5: "#0FA774"}
PHASE_TINT  = {1: "#EDF4FE", 2: "#EFEFFC", 3: "#E8F7FA", 4: "#F3EEFE", 5: "#E9F8F2"}

TRACK_COLOR = {"blue": "#2E7FE8", "red": "#DE3F5B", "appsec": "#8B5CF6"}

def col(c):
    """PyMuPDF 2.x wants float tuples; keep the palette readable as hex."""
    if c is None:
        return None
    if isinstance(c, str):
        h = c.lstrip("#")
        if len(h) == 3:
            h = "".join(ch * 2 for ch in h)
        return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return c


# --------------------------------------------------------------------------- #
# fonts
# --------------------------------------------------------------------------- #
FAMILIES = {
    "r":  ("vaz",    "Vazirmatn-Regular.ttf"),
    "m":  ("vaz-m",  "Vazirmatn-Medium.ttf"),
    "sb": ("vaz-sb", "Vazirmatn-SemiBold.ttf"),
    "b":  ("vaz-b",  "Vazirmatn-Bold.ttf"),
    "bl": ("vaz-bl", "Vazirmatn-Black.ttf"),
    "mono":  ("mono",  "JetBrainsMono-Regular.ttf"),
    "monob": ("monob", "JetBrainsMono-Bold.ttf"),
}

BASE_CSS = """
@font-face { font-family: vaz;    src: url(Vazirmatn-Regular.ttf); }
@font-face { font-family: vaz-m;  src: url(Vazirmatn-Medium.ttf); }
@font-face { font-family: vaz-sb; src: url(Vazirmatn-SemiBold.ttf); }
@font-face { font-family: vaz-b;  src: url(Vazirmatn-Bold.ttf); }
@font-face { font-family: vaz-bl; src: url(Vazirmatn-Black.ttf); }
@font-face { font-family: mono;   src: url(JetBrainsMono-Regular.ttf); }
@font-face { font-family: monob;  src: url(JetBrainsMono-Bold.ttf); }
.en   { direction: ltr; unicode-bidi: embed; }
.num  { font-feature-settings: "ss01"; }
"""

# --------------------------------------------------------------------------- #
# measuring
# --------------------------------------------------------------------------- #
_hb_cache: dict[str, tuple[hb.Face, hb.Font]] = {}


def _hb_font(key: str):
    if key not in _hb_cache:
        path = FONT_DIR / FAMILIES[key][1]
        data = path.read_bytes()
        face = hb.Face(data)
        _hb_cache[key] = (face, hb.Font(face))
    return _hb_cache[key]


def _pick_w(text: str, w: str) -> str:
    """Mono faces have no Persian glyphs; MuPDF falls back to Vazirmatn, so
    measurements must use the same face the renderer will end up using."""
    if w in ("mono", "monob") and any(ord(ch) > 127 for ch in text):
        return "m" if w == "mono" else "sb"
    return w


def width_of(text: str, size: float, w: str = "r") -> float:
    """Advance width (pt) of a single line, shaped exactly as it will be drawn."""
    w = _pick_w(text, w)
    face, font = _hb_font(w)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, {})
    total = sum(p.x_advance for p in buf.glyph_positions)
    return total / face.upem * size


# --------------------------------------------------------------------------- #
# text primitives
# --------------------------------------------------------------------------- #
_scratch = pymupdf.open()


def _css(size, color, align, lh, w, rtl=True, extra=""):
    fam = FAMILIES[w][0]
    direction = "rtl" if rtl else "ltr"
    return BASE_CSS + extra + f"""
    * {{ margin: 0; padding: 0; font-family: {fam}; direction: {direction};
         line-height: {lh:.3f}; font-size: {size:.3f}pt; color: {color};
         text-align: {align}; }}
    b, strong {{ font-family: vaz-b; }}
    i, em {{ font-family: vaz-m; font-style: normal; }}
    code {{ font-family: mono; font-size: {size*0.94:.3f}pt; direction: ltr;
            unicode-bidi: embed; }}
    .c {{ color: {color}; }}
    """


def put(page, rect, html, *, size=9.5, color=TEXT, align="right", lh=1.85,
        w="r", rtl=True, opacity=1, extra_css=""):
    """Draw rich text into `rect`. Returns the leftover height (may be < 0)."""
    w = _pick_w(html, w)
    # MuPDF resolves text-align logically, not physically: in an RTL block
    # "left" means "the inline start", i.e. the visual right edge. Swap so the
    # public API can keep using visual terms.
    rect = pymupdf.Rect(rect)
    rect.normalize()          # tolerate Rect(x1, y0, x0, y1) call order
    if rect.x1 <= rect.x0 or rect.y1 <= rect.y0:
        raise ValueError(f"put(): bad rect {rect}")
    css_align = align
    if rtl and align == "right":
        css_align = "left"
    elif rtl and align == "left":
        css_align = "right"
    css = _css(size, color, css_align, lh, w, rtl, extra_css)
    direction = "rtl" if rtl else "ltr"
    spare, _scale = page.insert_htmlbox(
        pymupdf.Rect(rect), f'<div dir="{direction}">{html}</div>',
        css=css, archive=ARCHIVE, scale_low=0, opacity=opacity,
    )
    return spare


def height_of(html, width, **kw):
    """Measure the height `put` would need for `html` at `width`."""
    page = _scratch.new_page(width=width, height=2000)
    kw.setdefault("lh", 1.85)
    spare = put(page, pymupdf.Rect(0, 0, width, 2000), html, **kw)
    return 2000 - spare


def block(page, x_right, y, width, html, *, gap=0, **kw):
    """Paragraph starting at `y`; returns the y coordinate just below it."""
    h = height_of(html, width, **kw)
    put(page, pymupdf.Rect(x_right - width, y, x_right, y + h + 1), html, **kw)
    return y + h + gap


def line(page, x_anchor, cy, text, *, size=9.0, color=TEXT, w="r",
         align="right", rtl=True, opacity=1):
    """A single measured line, optically centred on `cy` (no wrapping)."""
    wd = width_of(text, size, w) + 2.0
    top = cy - 0.62 * size
    if align == "right":
        r = pymupdf.Rect(x_anchor - wd, top, x_anchor, top + 1.75 * size)
    elif align == "center":
        r = pymupdf.Rect(x_anchor - wd / 2, top, x_anchor + wd / 2, top + 1.75 * size)
    else:
        r = pymupdf.Rect(x_anchor, top, x_anchor + wd, top + 1.75 * size)
    put(page, r, text, size=size, color=color, align="right" if align != "center" else "center",
        lh=1.0, w=w, rtl=rtl, opacity=opacity)
    return wd


# --------------------------------------------------------------------------- #
# vector primitives
# --------------------------------------------------------------------------- #
def rrect(page, rect, r=8, fill=None, stroke=None, width=0.7, fill_opacity=1,
          stroke_opacity=1, dashes=None):
    rect = pymupdf.Rect(rect)
    radius = None
    if r:
        small = max(0.4, min(rect.width, rect.height))
        radius = max(0.02, min(0.5, r / small))   # API takes a fraction of the short side
    page.draw_rect(rect, color=col(stroke), fill=col(fill), width=width,
                   radius=radius, dashes=dashes,
                   fill_opacity=fill_opacity, stroke_opacity=stroke_opacity)


def hline(page, x0, x1, y, color=LINE, width=0.7, opacity=1, dashes=None):
    shape = page.new_shape()
    shape.draw_line(pymupdf.Point(x0, y), pymupdf.Point(x1, y))
    shape.finish(color=col(color), width=width, stroke_opacity=opacity, dashes=dashes)
    shape.commit()


def vline(page, x, y0, y1, color=LINE, width=0.7, opacity=1, dashes=None):
    shape = page.new_shape()
    shape.draw_line(pymupdf.Point(x, y0), pymupdf.Point(x, y1))
    shape.finish(color=col(color), width=width, stroke_opacity=opacity, dashes=dashes)
    shape.commit()


def dot(page, cx, cy, r, color, opacity=1):
    shape = page.new_shape()
    shape.draw_circle(pymupdf.Point(cx, cy), r)
    shape.finish(color=None, fill=col(color), fill_opacity=opacity, width=0)
    shape.commit()


def ring(page, cx, cy, r, color, width=0.9, opacity=1, dashes=None):
    shape = page.new_shape()
    shape.draw_circle(pymupdf.Point(cx, cy), r)
    shape.finish(color=col(color), width=width, stroke_opacity=opacity, dashes=dashes)
    shape.commit()


def arc(page, cx, cy, r, a0, a1, color, width=1.0, opacity=1):
    """Circular arc approximated by a polyline (angles in degrees, y-down)."""
    steps = max(8, int(abs(a1 - a0) / 5))
    pts = []
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    shape = page.new_shape()
    shape.draw_polyline([pymupdf.Point(*p) for p in pts])
    shape.finish(color=col(color), width=width, stroke_opacity=opacity,
                 closePath=False, lineCap=1)
    shape.commit()


def poly(page, pts, color, width=1.0, fill=None, opacity=1, close=False):
    shape = page.new_shape()
    shape.draw_polyline([pymupdf.Point(*p) for p in pts])
    shape.finish(color=col(color), width=width, fill=col(fill), stroke_opacity=opacity,
                 fill_opacity=opacity, closePath=close)
    shape.commit()


# --------------------------------------------------------------------------- #
# backgrounds
# --------------------------------------------------------------------------- #
def _raster(w, h, base_fn, glows=(), dpi_scale=0.42):
    """Build a smooth raster background and return a Pixmap."""
    iw, ih = max(64, int(w * dpi_scale)), max(64, int(h * dpi_scale))
    X, Y = np.meshgrid(np.linspace(0, 1, iw), np.linspace(0, 1, ih))
    img = base_fn(X, Y).astype(np.float32)
    for cx, cy, r, col, strength in glows:
        d = np.sqrt((X - cx) ** 2 + ((Y - cy) * (h / w)) ** 2) / r
        g = np.exp(-(d ** 2) * 1.5) * strength
        img = img + g[:, :, None] * np.array(col, dtype=np.float32)
    samples = np.clip(img, 0, 255).astype(np.uint8).tobytes()
    return pymupdf.Pixmap(pymupdf.csRGB, iw, ih, samples, False)


def hex_rgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def dark_bg(page, glows=None, top=INK, bottom=INK_2, angle=1.0, grid=False):
    c0, c1 = np.array(hex_rgb(top), dtype=np.float32), np.array(hex_rgb(bottom), dtype=np.float32)

    def base(X, Y):
        t = (Y * 0.85 + (1 - X) * 0.15 * angle)
        return c0 + (c1 - c0) * t[:, :, None]

    pix = _raster(PW, PH, base, glows or [])
    page.insert_image(pymupdf.Rect(-2, -2, PW + 2, PH + 2), pixmap=pix)
    if grid:
        for i in range(0, 26):
            x = PW * i / 25
            vline(page, x, 0, PH, "#7FD8E8", 0.35, 0.05)
        for j in range(0, 38):
            y = PH * j / 37
            hline(page, 0, PW, y, "#7FD8E8", 0.35, 0.05)


def light_bg(page, tint=None):
    page.draw_rect(pymupdf.Rect(-2, -2, PW + 2, PH + 2), color=None, fill=col(WHITE), width=0)
    if tint:
        pix = _raster(PW, 300, lambda X, Y: np.full(X.shape + (3,), 255, np.float32),
                      [(0.15, 0.0, 0.85, hex_rgb(tint), 0.14), (0.9, 0.1, 0.9, hex_rgb(CYAN_L), 0.05)])
        page.insert_image(pymupdf.Rect(0, -10, PW, 290), pixmap=pix)


# --------------------------------------------------------------------------- #
# icons (line-art, drawn with vectors)
# --------------------------------------------------------------------------- #
def icon(page, name, cx, cy, s=14.0, color=CYAN, w=1.1, opacity=1):
    """Minimal stroke icons; `s` is the nominal side length."""
    h = s / 2
    if name == "shield":
        shape = page.new_shape()
        shape.draw_polyline([pymupdf.Point(cx - h * 0.78, cy - h * 0.66),
                             pymupdf.Point(cx + h * 0.78, cy - h * 0.66)])
        shape.draw_bezier(pymupdf.Point(cx + h * 0.78, cy - h * 0.66),
                          pymupdf.Point(cx + h * 0.80, cy + h * 0.10),
                          pymupdf.Point(cx + h * 0.42, cy + h * 0.74),
                          pymupdf.Point(cx, cy + h))
        shape.draw_bezier(pymupdf.Point(cx, cy + h),
                          pymupdf.Point(cx - h * 0.42, cy + h * 0.74),
                          pymupdf.Point(cx - h * 0.80, cy + h * 0.10),
                          pymupdf.Point(cx - h * 0.78, cy - h * 0.66))
        shape.finish(color=col(color), width=w, stroke_opacity=opacity, closePath=True,
                     lineJoin=1)
        shape.commit()
    elif name == "lock":
        rrect(page, pymupdf.Rect(cx - h * 0.78, cy - h * 0.15, cx + h * 0.78, cy + h),
              r=1.6, stroke=color, width=w, stroke_opacity=opacity)
        arc(page, cx, cy - h * 0.15, h * 0.42, 180, 360, color, w, opacity)
    elif name == "terminal":
        rrect(page, pymupdf.Rect(cx - h, cy - h * 0.8, cx + h, cy + h * 0.8),
              r=2.4, stroke=color, width=w, stroke_opacity=opacity)
        poly(page, [(cx - h * 0.5, cy - h * 0.22), (cx - h * 0.16, cy + h * 0.06),
                    (cx - h * 0.5, cy + h * 0.34)], color, w, opacity=opacity)
        hline(page, cx + h * 0.12, cx + h * 0.52, cy + h * 0.32, color, w, opacity)
    elif name == "net":
        for dx, dy in ((0, -h * 0.86), (-h * 0.86, h * 0.6), (h * 0.86, h * 0.6)):
            dot(page, cx + dx, cy + dy, s * 0.10, color, opacity)
        for a, b in ((0, 1), (0, 2), (1, 2)):
            p = [(0, -h * 0.86), (-h * 0.86, h * 0.6), (h * 0.86, h * 0.6)]
            poly(page, [p[a], p[b]], color, w * 0.8, opacity=opacity * 0.8)
    elif name == "cpu":
        rrect(page, pymupdf.Rect(cx - h * 0.62, cy - h * 0.62, cx + h * 0.62, cy + h * 0.62),
              r=1.4, stroke=color, width=w, stroke_opacity=opacity)
        rrect(page, pymupdf.Rect(cx - h * 0.26, cy - h * 0.26, cx + h * 0.26, cy + h * 0.26),
              r=0.8, stroke=color, width=w * 0.8, stroke_opacity=opacity)
        for d in (-0.62, 0, 0.62):
            vline(page, cx + d * h, cy - h, cy - h * 0.62, color, w * 0.8, opacity)
            vline(page, cx + d * h, cy + h * 0.62, cy + h, color, w * 0.8, opacity)
    elif name == "chart":
        poly(page, [(cx - h, cy + h), (cx + h, cy + h)], color, w, opacity=opacity)
        poly(page, [(cx - h * 0.6, cy + h), (cx - h * 0.6, cy - h * 0.1)], color, w * 1.5, opacity)
        poly(page, [(cx, cy + h), (cx, cy - h * 0.5)], color, w * 1.5, opacity)
        poly(page, [(cx + h * 0.6, cy + h), (cx + h * 0.6, cy - h * 0.9)], color, w * 1.5, opacity)
    elif name == "doc":
        poly(page, [(cx - h * 0.7, cy - h), (cx + h * 0.3, cy - h), (cx + h * 0.7, cy - h * 0.55),
                    (cx + h * 0.7, cy + h), (cx - h * 0.7, cy + h)], color, w, opacity, close=True)
        for i, dy in enumerate((-0.25, 0.2, 0.58)):
            hline(page, cx - h * 0.35, cx + h * (0.35 - 0.12 * (i == 2)), cy + h * dy, color, w * 0.8, opacity)
    elif name == "radar":
        for r in (h * 0.45, h * 0.78, h):
            arc(page, cx, cy, r, 180, 360, color, w * 0.85, opacity * 0.85)
        poly(page, [(cx, cy), (cx + h * 0.72, cy - h * 0.72)], color, w, opacity)
        dot(page, cx - h * 0.35, cy - h * 0.42, s * 0.065, color, opacity)
    elif name == "target":
        for r in (h, h * 0.6, h * 0.22):
            ring(page, cx, cy, r, color, w, opacity)
    elif name == "key":
        ring(page, cx - h * 0.42, cy, h * 0.42, color, w, opacity)
        poly(page, [(cx - h * 0.02, cy), (cx + h, cy)], color, w, opacity)
        poly(page, [(cx + h * 0.55, cy), (cx + h * 0.55, cy + h * 0.32)], color, w, opacity)
        poly(page, [(cx + h * 0.82, cy), (cx + h * 0.82, cy + h * 0.24)], color, w, opacity)
    elif name == "bug":
        rrect(page, pymupdf.Rect(cx - h * 0.5, cy - h * 0.35, cx + h * 0.5, cy + h * 0.85),
              r=h * 0.45, stroke=color, width=w, stroke_opacity=opacity)
        arc(page, cx, cy - h * 0.4, h * 0.42, 180, 360, color, w, opacity)
        for dy in (-0.1, 0.3, 0.7):
            hline(page, cx + h * 0.5, cx + h, cy + h * dy, color, w * 0.8, opacity)
            hline(page, cx - h, cx - h * 0.5, cy + h * dy, color, w * 0.8, opacity)
    elif name == "cloud":
        shape = page.new_shape()
        shape.draw_bezier(pymupdf.Point(cx - h * 0.9, cy + h * 0.45),
                          pymupdf.Point(cx - h * 0.95, cy - h * 0.55),
                          pymupdf.Point(cx - h * 0.05, cy - h * 0.95),
                          pymupdf.Point(cx + h * 0.12, cy - h * 0.25))
        shape.draw_bezier(pymupdf.Point(cx + h * 0.12, cy - h * 0.25),
                          pymupdf.Point(cx + h * 0.95, cy - h * 0.7),
                          pymupdf.Point(cx + h * 1.0, cy + h * 0.5),
                          pymupdf.Point(cx + h * 0.55, cy + h * 0.45))
        shape.draw_line(pymupdf.Point(cx + h * 0.55, cy + h * 0.45),
                        pymupdf.Point(cx - h * 0.9, cy + h * 0.45))
        shape.finish(color=col(color), width=w, stroke_opacity=opacity)
        shape.commit()
    elif name == "check":
        poly(page, [(cx - h * 0.6, cy + h * 0.05), (cx - h * 0.15, cy + h * 0.5),
                    (cx + h * 0.65, cy - h * 0.45)], color, w * 1.3, opacity)
    elif name == "arrow-left":
        poly(page, [(cx + h * 0.7, cy), (cx - h * 0.6, cy)], color, w, opacity)
        poly(page, [(cx - h * 0.15, cy - h * 0.42), (cx - h * 0.6, cy),
                    (cx - h * 0.15, cy + h * 0.42)], color, w, opacity)
    elif name == "book":
        poly(page, [(cx, cy - h * 0.55), (cx - h, cy - h * 0.85), (cx - h, cy + h * 0.6),
                    (cx, cy + h * 0.9), (cx + h, cy + h * 0.6), (cx + h, cy - h * 0.85)],
             color, w, opacity, close=True)
        vline(page, cx, cy - h * 0.55, cy + h * 0.9, color, w * 0.8, opacity)
    elif name == "flag":
        vline(page, cx - h * 0.7, cy - h, cy + h, color, w, opacity)
        poly(page, [(cx - h * 0.7, cy - h), (cx + h * 0.8, cy - h * 0.62),
                    (cx - h * 0.7, cy - h * 0.1)], color, w, opacity, close=True)
    elif name == "layers":
        for dy in (-0.5, 0.15, 0.8):
            poly(page, [(cx, cy + h * dy - h * 0.42), (cx + h, cy + h * dy),
                        (cx, cy + h * dy + h * 0.42), (cx - h, cy + h * dy)],
                 color, w * 0.85, opacity, close=True)
    else:
        raise ValueError(f"unknown icon {name}")


# --------------------------------------------------------------------------- #
# components
# --------------------------------------------------------------------------- #
def chip(page, x, cy, text, *, size=7.4, color=CYAN, fill=None, w="mono",
         padx=6.5, h=14.5, align="right", border=None, r=7.2, opacity=1):
    """
    Pill with centred text. `x` is the right edge when align='right'.
    Returns the chip width so callers can flow chips in RTL rows.
    """
    tw = width_of(text, size, w)
    cw = tw + 2 * padx
    x1 = x if align == "right" else x + cw
    x0 = x1 - cw
    rrect(page, pymupdf.Rect(x0, cy - h / 2, x1, cy + h / 2), r=r,
          fill=fill, stroke=border, width=0.6, fill_opacity=opacity)
    put(page, pymupdf.Rect(x0 - 1, cy - 0.62 * size, x1 + 1, cy + 1.1 * size), text,
        size=size, color=color, align="center", lh=1.0, w=w)
    return cw


def chips(page, x_right, y, items, *, gap=5, row_gap=5, maxw=None, size=7.4,
          color=CYAN, fill=SURF_2, w="mono", h=14.5, padx=6.5):
    """Flow chips right-to-left, wrapping. Returns the y below the last row."""
    maxw = maxw or CW
    cx, cy = x_right, y + h / 2
    for it in items:
        cw = width_of(it, size, w) + 2 * padx
        if cx - cw < x_right - maxw:
            cx = x_right
            cy += h + row_gap
        chip(page, cx, cy, it, size=size, color=color, fill=fill, w=w, h=h, padx=padx)
        cx -= cw + gap
    return cy + h / 2 + 2


def bullets(page, x_right, y, width, items, *, size=9.3, lh=1.8, color=TEXT,
            marker_color=CYAN, marker="dot", gap=6, indent=11, w="r"):
    """RTL bullet list. Returns the y below the list."""
    for it in items:
        tw = width - indent
        h = height_of(it, tw, size=size, lh=lh, color=color, w=w)
        if marker == "dot":
            dot(page, x_right - 3.4, y + 0.55 * size, 1.5, marker_color)
        elif marker == "square":
            rrect(page, pymupdf.Rect(x_right - 5.2, y + 0.42 * size, x_right - 1.6,
                                     y + 0.42 * size + 3.6), r=1, fill=marker_color)
        elif marker == "chevron":
            poly(page, [(x_right - 4.6, y + 0.3 * size), (x_right - 1.4, y + 0.55 * size),
                        (x_right - 4.6, y + 0.8 * size)], marker_color, 1.0)
        put(page, pymupdf.Rect(x_right - tw, y, x_right - indent, y + h + 1), it,
            size=size, color=color, lh=lh, w=w)
        y += h + gap
    return y - gap


def card(page, rect, *, fill=WHITE, stroke=LINE, r=9, accent=None, accent_side="right",
         accent_w=3.0, shadow=True, accent_opacity=1):
    if shadow:
        rrect(page, pymupdf.Rect(rect.x0 + 0.6, rect.y0 + 1.9, rect.x1 + 0.6, rect.y1 + 1.9),
              r=r, fill="#0A1524", fill_opacity=0.045, stroke=None, width=0)
    rrect(page, rect, r=r, fill=fill, stroke=stroke, width=0.65)
    if accent:
        if accent_side == "right":
            rrect(page, pymupdf.Rect(rect.x1 - r - 0.2, rect.y0 + 0.6, rect.x1 - 0.6, rect.y1 - 0.6),
                  r=r * 0.8, fill=accent, stroke=None, fill_opacity=accent_opacity)
            rrect(page, pymupdf.Rect(rect.x1 - r - accent_w - 4, rect.y0 + 0.6,
                                     rect.x1 - 0.6, rect.y1 - 0.6),
                  r=1.2, fill=accent, stroke=None, fill_opacity=accent_opacity)
        else:
            rrect(page, pymupdf.Rect(rect.x0 + 0.8, rect.y0 + 0.6, rect.x0 + accent_w + 0.8,
                                     rect.y1 - 0.6), r=1.2, fill=accent, stroke=None,
                  fill_opacity=accent_opacity)


def badge(page, cx, cy, r, color, text=None, *, size=11, fill=None, text_color=WHITE,
          ring_color=None):
    if fill:
        dot(page, cx, cy, r, fill)
    if ring_color:
        ring(page, cx, cy, r, ring_color, 1.0)
    if text:
        line(page, cx, cy, text, size=size, color=text_color, w="sb", align="center")


# --------------------------------------------------------------------------- #
# page chrome
# --------------------------------------------------------------------------- #
LEGAL = "تمام تمرین‌ها و تست‌ها فقط در محیط آزمایشگاهی شخصی یا با مجوز کتبی و صریح انجام شود."


def header(page, eyebrow, section_right=None):
    line(page, X_R, 40, eyebrow.upper(), size=6.9, color=CYAN, w="mono")
    if section_right:
        put(page, pymupdf.Rect(X_L, 33, X_L + 220, 50), section_right, size=6.9,
            color=FAINT, align="left", lh=1.0, w="mono", rtl=False)
    hline(page, X_L, X_R, 54, LINE, 0.7)


def footer(page, num, total, dark=False):
    c = "#7C8DA6" if dark else FAINT
    lc = "#2B4059" if dark else LINE
    hline(page, X_L, X_R, PH - 46, lc, 0.7)
    put(page, pymupdf.Rect(X_R - 400, PH - 40, X_R, PH - 26), LEGAL, size=6.6,
        color=c, lh=1.2)
    # page number: circled digit on the left
    label = f"{to_fa(num)} / {to_fa(total)}"
    put(page, pymupdf.Rect(X_L, PH - 40, X_L + 90, PH - 26), label, size=7.0,
        color=c, align="left", lh=1.2, w="mono" if False else "m", rtl=False)


FA_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def to_fa(n) -> str:
    return str(n).translate(FA_DIGITS)


def title_block(page, title, deck=None, accent=CYAN, y=70, size=21.5, width=None):
    """Page title + optional deck; returns y below."""
    width = width or CW
    h = height_of(title, width, size=size, lh=1.45, color=HEAD, w="b")
    put(page, pymupdf.Rect(X_R - width, y, X_R, y + h + 2), title, size=size,
        color=HEAD, lh=1.45, w="b")
    y += h + 6
    rrect(page, pymupdf.Rect(X_R - 46, y, X_R, y + 3), r=1.5, fill=accent, stroke=None)
    y += 9
    if deck:
        y = block(page, X_R, y, width, deck, size=10.2, color=MUTED, lh=1.95)
    return y + 6
