# -*- coding: utf-8 -*-
"""
VAL ACRYLICS - Texto convertido a trazados (outlines) con las fuentes locales de 00_Fuentes/.

Cada texto se compone con HarfBuzz (kerning real de la fuente) y se dibuja como <path>,
de modo que los SVG, PNG y PDF no dependen de las fuentes instaladas en ningun equipo
ni en la imprenta.
"""
from functools import lru_cache
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONT_DIR = Path(__file__).resolve().parent / "00_Fuentes"

SERIF_FILES = {(400, False): "CormorantGaramond-Regular.ttf", (500, False): "CormorantGaramond-Medium.ttf",
               (600, False): "CormorantGaramond-SemiBold.ttf", (700, False): "CormorantGaramond-Bold.ttf",
               (400, True): "CormorantGaramond-Italic.ttf"}
SANS_FILES = {300: "Montserrat-Light.ttf", 400: "Montserrat-Regular.ttf",
              500: "Montserrat-Medium.ttf", 600: "Montserrat-SemiBold.ttf"}


def font_file(serif, weight=None, italic=False):
    w = int(weight or 400)
    if serif:
        return SERIF_FILES[(400, True)] if italic else SERIF_FILES[(w, False)]
    return SANS_FILES[w]


class _Font:
    def __init__(self, filename):
        path = FONT_DIR / filename
        if not path.exists():
            raise FileNotFoundError(f"Falta {path}. Ejecuta primero: python download_fonts.py")
        self.tt = TTFont(path)
        self.upem = self.tt["head"].unitsPerEm
        self.glyph_set = self.tt.getGlyphSet()
        self.order = self.tt.getGlyphOrder()
        self.hb_font = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))


@lru_cache(maxsize=None)
def _load(filename):
    return _Font(filename)


def _fmt(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def text_path(s, x, y, size, filename, ls=0.0, anchor="start"):
    """Devuelve (d, ancho) del texto `s` con la linea base en (x, y)."""
    f = _load(filename)
    buf = hb.Buffer()
    buf.add_str(s)
    buf.guess_segment_properties()
    # con tracking se desactivan las ligaduras (igual que en CSS)
    # lnum: cifras de altura de mayuscula (Cormorant usa cifras elzevirianas por defecto)
    hb.shape(f.hb_font, buf, {"kern": True, "lnum": True, "liga": ls == 0, "clig": ls == 0})
    scale = size / f.upem
    glyphs, cursor = [], 0.0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        if info.codepoint == 0:
            ch = s[info.cluster] if info.cluster < len(s) else "?"
            raise ValueError(f"La fuente {filename} no tiene el caracter {ch!r} (U+{ord(ch):04X}) en {s!r}")
        glyphs.append((f.order[info.codepoint], cursor + pos.x_offset * scale, pos.y_offset * scale))
        cursor += pos.x_advance * scale + ls
    width = cursor - ls if glyphs else 0.0
    x0 = x - width / 2 if anchor == "middle" else x - width if anchor == "end" else x
    parts = []
    for name, gx, gy in glyphs:
        pen = SVGPathPen(f.glyph_set, ntos=_fmt)
        f.glyph_set[name].draw(TransformPen(pen, (scale, 0, 0, -scale, x0 + gx, y - gy)))
        d = pen.getCommands()
        if d:
            parts.append(d)
    return "".join(parts), width
