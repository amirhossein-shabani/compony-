"""
fix_tounicode.py — repairs the text layer of the generated PDF.

Why this exists
---------------
The Persian text is inserted through MuPDF's HTML/story path, which writes one
subset font per weight and a /ToUnicode CMap per font. MuPDF builds that CMap by
reverse-looking-up glyph ids in the font's `cmap` table. Vazirmatn reaches its
shaped forms (initial / medial / final / "long" variants) through GSUB, so many of
the glyphs actually drawn have no `cmap` entry at all. For those, MuPDF falls back
to "looks similar" codepoints — Persian ت came out as Cyrillic ң, ی as ѫ, ب as ҝ,
پ as У. Text extracted, copied or searched from the PDF was therefore garbage for
some of the most common letters.

What it does
------------
For every Type0 font in the PDF (whose subset keeps the original glyph order) this
module rebuilds /ToUnicode from two authority sources:

1. the source TTF's `cmap`: presentation forms (U+FB50–U+FEFF) are NFKC-normalised
   back to base letters, base Arabic letters map to themselves;
2. HarfBuzz shaping of every Arabic letter in isolated / initial / medial / final
   context (plus the lam-alef ligatures), which recovers the GSUB-only glyphs that
   `cmap` cannot see.

Rendering is untouched — only the invisible text layer changes.
"""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import pikepdf
import pymupdf
import uharfbuzz as hb
from fontTools.ttLib import TTFont

FONT_DIR = Path(__file__).resolve().parent / "assets" / "fonts"

HEX = r"(?:[0-9A-Fa-f]{2})+"
ARABIC_RANGES = (
    (0x0600, 0x06FF),
    (0x0750, 0x077F),
    (0x08A0, 0x08FF),
    (0xFB50, 0xFDFF),
    (0xFE70, 0xFEFF),
)

_tables: dict[str, dict[int, str]] = {}


def _in_arabic(cp: int) -> bool:
    return any(a <= cp <= b for a, b in ARABIC_RANGES)


def _hb_map(ttf: Path) -> dict[int, str]:
    """Recover GSUB-only glyph ids by shaping each letter in four contexts."""
    face = hb.Face(ttf.read_bytes())
    font = hb.Font(face)

    def shape(text: str) -> list[int]:
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(font, buf)
        return [gi.codepoint for gi in buf.glyph_infos]

    out: dict[int, str] = {}

    def add(gid: int, ch: str) -> None:
        if gid and gid not in out:
            out[gid] = ch

    letters = [chr(cp) for cp in range(0x0621, 0x0700) if cp != 0x0640]
    for L in letters:
        g = shape(L)
        if len(g) == 1:
            add(g[0], L)
        # RTL shaping returns glyphs in visual (left-to-right) order
        g = shape(L + "\u0627")           # L joins forward -> initial form
        if len(g) == 2:
            add(g[1], L)
        g = shape("\u0627" + L)           # L joins backward -> final form
        if len(g) == 2:
            add(g[0], L)
        g = shape("\u0627" + L + "\u0627")  # medial form
        if len(g) == 3:
            add(g[1], L)
    for lam in ("\u0644\u0622", "\u0644\u0623", "\u0644\u0625", "\u0644\u0627"):
        g = shape(lam)
        if len(g) == 1:
            add(g[0], lam)
    return out


def _cmap_map(ttf: Path) -> dict[int, str]:
    """glyph id -> base letters, straight from the font's unicode cmap."""
    font = TTFont(str(ttf), lazy=True)
    order = font.getGlyphOrder()
    base: dict[int, str] = {}
    soft: dict[int, str] = {}
    for cp, gname in font.getBestCmap().items():
        if not _in_arabic(cp):
            continue
        try:
            gid = order.index(gname)
        except ValueError:
            continue
        txt = unicodedata.normalize("NFKC", chr(cp))
        if txt and txt != "\ufffd":
            if 0x0600 <= cp <= 0x06FF or 0x0750 <= cp <= 0x077F:
                base.setdefault(gid, txt)
            else:
                soft.setdefault(gid, txt)
    font.close()
    for gid, txt in soft.items():
        base.setdefault(gid, txt)
    return base


def _name_map(ttf: Path) -> dict[int, str]:
    """glyph id -> base letters, parsed from glyph names (uniXXXX.medi.long2 ...)."""
    font = TTFont(str(ttf), lazy=True)
    out: dict[int, str] = {}
    for gid, gname in enumerate(font.getGlyphOrder()):
        base = gname.split(".")[0]
        txt = ""
        if base in LIGATURES:
            txt = LIGATURES[base]
        elif base.startswith("uni") and len(base) >= 7:
            try:
                txt = "".join(
                    chr(int(base[i:i + 4], 16)) for i in range(3, len(base), 4)
                )
            except ValueError:
                txt = ""
        elif base.startswith("u") and 5 <= len(base) <= 7:
            try:
                txt = chr(int(base[1:], 16))
            except ValueError:
                txt = ""
        if txt:
            txt = unicodedata.normalize("NFKC", txt)
            if txt and all(_in_arabic(ord(c)) or c in "\u200c" for c in txt):
                out[gid] = txt
    font.close()
    return out


LIGATURES = {
    "LamAlef": "\u0644\u0627",
    "LamAlefHamzaabove": "\u0644\u0623",
    "LamAlefHamzabelow": "\u0644\u0625",
    "LamAlefMaddaabove": "\u0644\u0622",
    "LamAlefWasla": "\u0644\u0627\u0671",
}


def _table(ttf: Path) -> dict[int, str]:
    key = str(ttf)
    if key not in _tables:
        tbl = _cmap_map(ttf)
        for gid, txt in _name_map(ttf).items():
            tbl.setdefault(gid, txt)
        for gid, txt in _hb_map(ttf).items():
            tbl.setdefault(gid, txt)
        _tables[key] = tbl
    return _tables[key]


def _glyph_sig(glyf, gname):
    try:
        g = glyf[gname]
        coords, endpts, flags = g.getCoordinates(glyf)
        return (g.numberOfContours, tuple((int(x), int(y)) for x, y in coords), tuple(endpts))
    except Exception:
        return None


def _sig_map(ttf: Path) -> dict[tuple, str]:
    """glyph outline signature -> base letters (for glyphs without a cmap entry)."""
    font = TTFont(str(ttf), lazy=True)
    glyf = font["glyf"]
    names = {gid: txt for gid, txt in _table(ttf).items()}
    order = font.getGlyphOrder()
    out: dict[tuple, str] = {}
    for gid, gname in enumerate(order):
        txt = names.get(gid)
        if not txt:
            continue
        sig = _glyph_sig(glyf, gname)
        if sig and sig[0]:
            out.setdefault(sig, txt)
    font.close()
    return out


def _subset_lookup(sub_bytes: bytes, sig_map: dict[tuple, str]) -> dict[int, str]:
    """Match glyph ids of the embedded subset back to their base letters."""
    import io

    font = TTFont(io.BytesIO(sub_bytes), lazy=True)
    glyf = font["glyf"]
    out: dict[int, str] = {}
    for gid, gname in enumerate(font.getGlyphOrder()):
        sig = _glyph_sig(glyf, gname)
        if sig and sig[0]:
            txt = sig_map.get(sig)
            if txt:
                out[gid] = txt
    font.close()
    return out


def _pick_font(base_font: str) -> Path | None:
    name = base_font.split("+")[-1].replace(" ", "").replace("-", "").lower()
    for path in FONT_DIR.glob("*.ttf"):
        if path.stem.replace(" ", "").replace("-", "").lower() == name:
            return path
    return None


def _parse_cmap(data: bytes) -> dict[int, bytes]:
    text = data.decode("latin-1")
    out: dict[int, bytes] = {}
    for block in re.findall(r"beginbfchar(.*?)endbfchar", text, re.S):
        for src, dst in re.findall(r"<([0-9A-Fa-f]{4})>\s*<(" + HEX + r")>", block):
            out[int(src, 16)] = bytes.fromhex(dst)
    for block in re.findall(r"beginbfrange(.*?)endbfrange", text, re.S):
        for lo, hi, dst in re.findall(
            r"<([0-9A-Fa-f]{4})>\s*<([0-9A-Fa-f]{4})>\s*<(" + HEX + r")>", block
        ):
            lo_i, hi_i = int(lo, 16), int(hi, 16)
            base = bytes.fromhex(dst)
            for k in range(hi_i - lo_i + 1):
                b = bytearray(base)
                b[-1] = (b[-1] + k) & 0xFF
                out[lo_i + k] = bytes(b)
    return out


def _build_cmap(mapping: dict[int, bytes]) -> bytes:
    items = sorted(mapping.items())
    head = (
        "/CIDInit /ProcSet findresource begin\n12 dict begin\nbegincmap\n"
        "/CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def\n"
        "/CMapName /Adobe-Identity-UCS def\n/CMapType 2 def\n"
        "1 begincodespacerange\n<0000> <FFFF>\nendcodespacerange\n"
    )
    chunks = []
    for i in range(0, len(items), 100):
        part = items[i:i + 100]
        chunks.append(f"{len(part)} beginbfchar\n")
        for src, dst in part:
            chunks.append(f"<{src:04X}> <{dst.hex().upper()}>\n")
        chunks.append("endbfchar\n")
    tail = "endcmap\nCMapName currentdict /CMap defineresource pop\nend\nend\n"
    return (head + "".join(chunks) + tail).encode("latin-1")


def repair(path: str | Path) -> tuple[int, int]:
    """Rewrite every Arabic-capable font's /ToUnicode. Returns (changed, added)."""
    path = str(path)
    pdf = pikepdf.open(path, allow_overwriting_input=True)
    changed = added = 0
    seen: set[tuple[int, int]] = set()
    for obj in pdf.objects:
        if not isinstance(obj, pikepdf.Dictionary):
            continue
        if obj.get("/Type") != "/Font" or obj.get("/Subtype") != "/Type0":
            continue
        if "/ToUnicode" not in obj or obj.objgen in seen:
            continue
        seen.add(obj.objgen)
        src = _pick_font(str(obj.get("/BaseFont", "")))
        if not src:
            continue
        tbl = dict(_table(src))
        try:
            desc = obj["/DescendantFonts"][0].get("/FontDescriptor")
            ff = desc.get("/FontFile2") if desc is not None else None
            if ff is not None:
                for gid, txt in _subset_lookup(ff.read_bytes(), _sig_map(src)).items():
                    tbl.setdefault(gid, txt)
        except Exception as exc:  # subset matching is best-effort
            print("  sig skip:", exc)
        try:
            data = obj["/ToUnicode"].read_bytes()
        except pikepdf.DataDecodingError:
            data = obj["/ToUnicode"].read_raw_bytes()
        old = _parse_cmap(data)
        new = dict(old)
        for gid, txt in tbl.items():
            enc = txt.encode("utf-16-be")
            if gid in old:
                if old[gid] != enc:
                    changed += 1
            else:
                added += 1
            new[gid] = enc
        if changed or added:
            obj["/ToUnicode"].write(_build_cmap(new))
            if "/Filter" in obj["/ToUnicode"].stream_dict:
                del obj["/ToUnicode"].stream_dict["/Filter"]
    if changed or added:
        pdf.save(path)
    pdf.close()
    return changed, added


def audit(path: str | Path) -> dict[str, int]:
    """Count characters that should never appear in a Persian PDF's text layer."""
    doc = pymupdf.open(str(path))
    text = "".join(page.get_text() for page in doc)
    doc.close()
    bad = {
        "cyrillic": sum(1 for c in text if 0x0400 <= ord(c) <= 0x052F),
        "greek": sum(1 for c in text if 0x0370 <= ord(c) <= 0x03FF),
        "boxed": text.count("\ufffd"),
        "chars": len(text),
    }
    return bad


if __name__ == "__main__":
    import sys

    target = sys.argv[1] if len(sys.argv) > 1 else "../cybersecurity-roadmap-v2.pdf"
    print("before:", audit(target))
    ch, ad = repair(target)
    print(f"remapped {ch} entries, added {ad}")
    print("after: ", audit(target))
