# -*- coding: utf-8 -*-
"""
VAL ACRYLICS - Descarga de tipografias oficiales (Google Fonts, licencia OFL).

El repositorio oficial github.com/google/fonts publica Cormorant Garamond y Montserrat
como fuentes variables; este script las descarga y genera instancias estaticas .ttf
(una por peso) en 00_Fuentes/, que son las que usan generate_vectors.py y el brandbook.

Uso:  python download_fonts.py
Requisitos:  pip install requests fonttools
"""
from pathlib import Path

import requests
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "00_Fuentes"
VF_DIR = OUT / "_variable"
RAW = "https://raw.githubusercontent.com/google/fonts/main/ofl/{slug}/{file}"

SOURCES = {
    "cormorantgaramond": ["CormorantGaramond[wght].ttf", "CormorantGaramond-Italic[wght].ttf", "OFL.txt"],
    "montserrat": ["Montserrat[wght].ttf", "OFL.txt"],
}

# (archivo variable, familia, estilo, peso, italica)
INSTANCES = [
    ("CormorantGaramond[wght].ttf", "Cormorant Garamond", "Regular", 400, False),
    ("CormorantGaramond[wght].ttf", "Cormorant Garamond", "Medium", 500, False),
    ("CormorantGaramond[wght].ttf", "Cormorant Garamond", "SemiBold", 600, False),
    ("CormorantGaramond[wght].ttf", "Cormorant Garamond", "Bold", 700, False),
    ("CormorantGaramond-Italic[wght].ttf", "Cormorant Garamond", "Italic", 400, True),
    ("Montserrat[wght].ttf", "Montserrat", "Light", 300, False),
    ("Montserrat[wght].ttf", "Montserrat", "Regular", 400, False),
    ("Montserrat[wght].ttf", "Montserrat", "Medium", 500, False),
    ("Montserrat[wght].ttf", "Montserrat", "SemiBold", 600, False),
]


def download():
    VF_DIR.mkdir(parents=True, exist_ok=True)
    for slug, files in SOURCES.items():
        for f in files:
            dest = VF_DIR / (f"OFL_{slug}.txt" if f == "OFL.txt" else f)
            if dest.exists():
                continue
            r = requests.get(RAW.format(slug=slug, file=f), timeout=60)
            r.raise_for_status()
            dest.write_bytes(r.content)
            print(f"  descargado {dest.name} ({len(r.content) // 1024} KB)")


def set_names(font, family, style, weight, italic):
    ribbi = style in ("Regular", "Bold", "Italic")
    legacy_family = family if ribbi else f"{family} {style}"
    legacy_style = style if ribbi else "Regular"
    ps = f"{family.replace(' ', '')}-{style}"
    name = font["name"]
    for nid in (16, 17, 21, 22, 25):
        name.removeNames(nameID=nid)
    for nid, val in ((1, legacy_family), (2, legacy_style), (3, f"{ps};VALACRYLICS"),
                     (4, f"{family} {style}"), (6, ps)):
        name.setName(val, nid, 3, 1, 0x409)
        name.setName(val, nid, 1, 0, 0)
    if not ribbi:
        name.setName(family, 16, 3, 1, 0x409)
        name.setName(style, 17, 3, 1, 0x409)
    os2 = font["OS/2"]
    os2.usWeightClass = weight
    sel = os2.fsSelection & ~0b1100001  # limpia ITALIC(0), BOLD(5), REGULAR(6)
    if italic:
        sel |= 1
    elif style == "Bold":
        sel |= 1 << 5
    else:
        sel |= 1 << 6
    os2.fsSelection = sel
    font["head"].macStyle = (2 if italic else 0) | (1 if style == "Bold" else 0)


def build_statics():
    for vf_name, family, style, weight, italic in INSTANCES:
        dest = OUT / f"{family.replace(' ', '')}-{style}.ttf"
        vf = TTFont(VF_DIR / vf_name)
        static = instantiateVariableFont(vf, {"wght": weight})
        set_names(static, family, style, weight, italic)
        static.save(dest)
        print(f"  + 00_Fuentes/{dest.name}")


if __name__ == "__main__":
    print("Descargando fuentes variables desde github.com/google/fonts ...")
    download()
    print("Generando instancias estaticas ...")
    build_statics()
    print("Listo.")
