# -*- coding: utf-8 -*-
"""
VAL ACRYLICS - NAIL STUDIO
Generador de archivos vectoriales maestros (SVG) + membrete HTML.

- Todas las piezas comparten una sola geometria del monograma "VA" (funcion `mono`).
- Todo el texto se convierte a trazados con las fuentes oficiales de 00_Fuentes/
  (Cormorant Garamond + Montserrat) via brand_text.py: los archivos no dependen de
  las fuentes instaladas en ningun equipo ni en la imprenta.
- Las piezas de imprenta se generan tambien con 3 mm de sangrado y marcas de corte
  en <carpeta>/Imprenta_Con_Sangrado/.

Datos de contacto y precios: editar CONTACT y PRICES (unica fuente de verdad; build_assets.py
los importa para la firma de correo).

Uso:  python download_fonts.py   (solo la primera vez)
      python generate_vectors.py
      python build_assets.py
"""
import math
from html import escape
from pathlib import Path

from brand_text import font_file, text_path

ROOT = Path(__file__).resolve().parent

# ---------------------------------------------------------------- paleta
BLUSH = "#FCE4EC"      # Blush Rose
BLUSH_DEEP = "#F8C8DC" # centro del degradado "Aura"
NOIR = "#1A1A1A"       # Pure Noir
CREAM = "#FAF7F5"      # Soft Cream
CHAMP = "#D8B4A6"      # Rose Champagne

# Pilas CSS (solo para los HTML; los SVG llevan el texto ya convertido a trazados)
SERIF = "'Cormorant Garamond', 'Bodoni MT', Didot, Georgia, serif"
SANS = "Montserrat, 'Century Gothic', 'Helvetica Neue', Arial, sans-serif"

# ---------------------------------------------------------------- datos del negocio
# Canales oficiales de atencion: WhatsApp + Instagram (sin correo ni direccion fisica).
CONTACT = {
    "nombre": "Valeria",
    "cargo": "Nail Artist & Founder",
    "whatsapp": "+52 782 123 6048",
    "whatsapp_link": "https://wa.me/527821236048",
    "instagram": "@val.acrylics",
    "instagram_link": "https://www.instagram.com/val.acrylics/",
    "ubicacion": "Poza Rica, Ver.",
}
# (servicio, precio o None si aun no se define, prefijo)
PRICES = [
    ("Set Acrílico Escultural", None, ""),
    ("Baño de Acrílico (uña natural)", None, ""),
    ("Retoque / Mantenimiento", None, ""),
    ("Manicura Rusa / Gel Semi", None, ""),
    ("Retiro Seguro", None, ""),
    ("Nail Art (por uña / nivel)", None, "Desde "),
]
SLOGAN = "El arte de la precisión en tus manos"

# ---------------------------------------------------------------- imprenta
BLEED_MM = 3      # sangrado por lado
SLUG_MM = 9       # margen exterior para marcas de corte e informacion
MARK_LEN_MM = 5   # largo de las marcas de corte
# (carpeta, archivo, ancho_mm, alto_mm, version con sangrado)
PRINT_SPECS = [
    ("03_Papeleria", "tarjeta_presentacion_frente", 90, 50, True),
    ("03_Papeleria", "tarjeta_presentacion_vuelta", 90, 50, True),
    ("03_Papeleria", "tarjeta_lealtad_10_citas", 90, 50, True),
    ("03_Papeleria", "hoja_membretada", 215.9, 279.4, False),
    ("03_Papeleria", "hoja_membretada_A4", 210, 297, False),
    ("05_Packaging", "etiqueta_gotero_cuticula", 40, 25, True),
    ("05_Packaging", "tarjeta_aftercare_cuidados", 100, 100, True),
    ("05_Packaging", "sticker_circular_50mm", 50, 50, False),  # troquel circular: sin sangrado rectangular
]
_SPEC = {name: (folder, w, h, bleed) for folder, name, w, h, bleed in PRINT_SPECS}


# ---------------------------------------------------------------- monograma
def mono(fill=NOIR, tx=0.0, ty=0.0, s=1.0, swash=None, opacity=None):
    """Monograma VA en caja de 200x200 centrada en (100,100).
    V de asta gruesa + asta fina compartida con la A (ligadura) + pierna de la A,
    remates finos (didone) y barra caligrafica de la A."""
    sw = swash or fill
    op = f' opacity="{opacity}"' if opacity is not None else ""
    return f'''<g transform="translate({tx:g} {ty:g}) scale({s:g})"{op}>
  <g transform="translate(-9 -3.5)" fill="{fill}">
    <polygon points="34,38 58,38 98.4,136.8 88,170"/>
    <polygon points="88,170 93.5,170 135.5,36 130,36"/>
    <polygon points="130,36 135.5,36 182,170 158,170"/>
    <rect x="24" y="37" width="44" height="2.6"/>
    <rect x="146" y="168.4" width="48" height="2.6"/>
    <path d="M 70 136 C 92 142, 112 118, 132 117 C 150 116, 164 121, 178 112 C 186 106, 184 96, 176 98"
          fill="none" stroke="{sw}" stroke-width="2.4" stroke-linecap="round"/>
  </g>
</g>'''


def text(x, y, s, size, family=SERIF, fill=NOIR, ls=0, anchor="middle", weight=None, style=None, extra=""):
    """Texto como trazado vectorial. Serif por defecto en Medium (mejor lectura en impresion pequena)."""
    serif = family is SERIF
    italic = style == "italic"
    w = weight or (500 if serif and not italic else 400)
    d, _ = text_path(s, x, y, size, font_file(serif, w, italic), ls=ls, anchor=anchor)
    return f'<path aria-label="{escape(s)}" fill="{fill}"{extra} d="{d}"/>'


def text_width(s, size, family=SERIF, ls=0, weight=None, style=None):
    serif = family is SERIF
    italic = style == "italic"
    w = weight or (500 if serif and not italic else 400)
    return text_path(s, 0, 0, size, font_file(serif, w, italic), ls=ls)[1]


def svg(w, h, body, title, unit="", defs=""):
    """unit='mm' => w/h en mm reales con viewBox a 0.1 mm por unidad."""
    if unit == "mm":
        size = f'width="{w:g}mm" height="{h:g}mm" viewBox="0 0 {w*10:g} {h*10:g}"'
    else:
        size = f'width="{w}" height="{h}" viewBox="0 0 {w} {h}"'
    d = f"<defs>{defs}</defs>\n" if defs else ""
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" {size}>\n'
            f'<title>{escape(title)}</title>\n{d}{body}\n</svg>\n')


def aura(id_="aura", cx="50%", cy="45%"):
    return (f'<radialGradient id="{id_}" cx="{cx}" cy="{cy}" r="70%">'
            f'<stop offset="0%" stop-color="{BLUSH_DEEP}"/><stop offset="60%" stop-color="{BLUSH}"/>'
            f'<stop offset="100%" stop-color="{CREAM}"/></radialGradient>')


def write(rel, content):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    print("  +", rel)


def price_label(value, prefix=""):
    return f"{prefix}$ {value:,.0f}" if value is not None else f"{prefix}$ ___"


# ---------------------------------------------------------------- piezas de imprenta
def bleed_svg(name, W, H, bg, body, marks):
    """Version con sangrado: el fondo se extiende BLEED_MM por lado.
    marks=True agrega margen exterior con marcas de corte e informacion del archivo."""
    b = BLEED_MM * 10
    o = (BLEED_MM + (SLUG_MM if marks else 0)) * 10
    PW, PH = W * 10 + 2 * o, H * 10 + 2 * o
    parts = []
    if marks:
        parts.append(f'<rect width="{PW:g}" height="{PH:g}" fill="#FFFFFF"/>')
    parts.append(f'<rect x="{o - b:g}" y="{o - b:g}" width="{W * 10 + 2 * b:g}" height="{H * 10 + 2 * b:g}" fill="{bg}"/>')
    parts.append(f'<g transform="translate({o:g} {o:g})">\n{body}\n</g>')
    if marks:
        L = MARK_LEN_MM * 10
        x0, x1, y0, y1 = o, o + W * 10, o, o + H * 10
        lines = []
        for cx, sx in ((x0, -1), (x1, 1)):
            for cy, sy in ((y0, -1), (y1, 1)):
                # horizontal (sobre la linea de corte, fuera del sangrado)
                lines.append(f'<line x1="{cx + sx * b:g}" y1="{cy:g}" x2="{cx + sx * (b + L):g}" y2="{cy:g}"/>')
                # vertical
                lines.append(f'<line x1="{cx:g}" y1="{cy + sy * b:g}" x2="{cx:g}" y2="{cy + sy * (b + L):g}"/>')
        parts.append('<g stroke="#000000" stroke-width="0.9" fill="none">' + "".join(lines) + "</g>")
        info = f"VAL ACRYLICS · {name} · corte {W:g}×{H:g} mm · sangrado {BLEED_MM} mm"
        avail = W * 10 - 2 * 40
        size = min(16, 16 * avail / text_width(info, 16, SANS))
        parts.append(text(o + 40, o - b - 25, info, size, SANS, "#666666", anchor="start"))
        title = f"{name} - imprenta con sangrado y marcas de corte"
        w_mm, h_mm = PW / 10, PH / 10
    else:
        title = f"{name} - con sangrado de {BLEED_MM} mm"
        w_mm, h_mm = W + 2 * BLEED_MM, H + 2 * BLEED_MM
    return svg(w_mm, h_mm, "\n".join(parts), title, "mm")


def print_piece(name, bg, body, title):
    folder, W, H, bleed = _SPEC[name]
    write(f"{folder}/{name}.svg", svg(W, H, body, title, "mm"))
    if bleed:
        write(f"{folder}/Imprenta_Con_Sangrado/{name}_sangrado.svg", bleed_svg(name, W, H, bg, body, marks=False))
        write(f"{folder}/Imprenta_Con_Sangrado/{name}_sangrado_marcas.svg", bleed_svg(name, W, H, bg, body, marks=True))


# ---------------------------------------------------------------- 01 logos
def stacked_logo(color, bg_circle=None, bg_square=None):
    """Isologo vertical en lienzo 1000x1000."""
    parts = []
    if bg_square:
        parts.append(f'<rect width="1000" height="1000" fill="{bg_square}"/>')
    if bg_circle:
        parts.append(f'<circle cx="500" cy="500" r="480" fill="{bg_circle}"/>')
    parts.append(mono(color, 280, 178, 2.2))
    parts.append(text(500, 670, "VAL ACRYLICS", 82, SERIF, color, ls=11, weight=600))
    parts.append(f'<line x1="455" y1="700" x2="545" y2="700" stroke="{color}" stroke-width="1.6"/>')
    parts.append(text(500, 750, "NAIL STUDIO", 27, SANS, color, ls=14, weight=500))
    return "\n".join(parts)


def horizontal_logo(color):
    return "\n".join([
        mono(color, 40, 40, 1.6),
        f'<line x1="372" y1="110" x2="372" y2="290" stroke="{color}" stroke-width="1.6"/>',
        text(412, 216, "VAL ACRYLICS", 96, SERIF, color, ls=11, anchor="start", weight=600),
        text(416, 276, "NAIL STUDIO", 31, SANS, color, ls=20, anchor="start", weight=500),
    ])


def build_logos():
    v = "01_Logos/Vectorial/"
    write(v + "logo_principal_blush.svg",
          svg(1000, 1000, stacked_logo(NOIR, bg_circle=BLUSH), "VAL ACRYLICS - Isologo principal Blush"))
    write(v + "logo_principal_transparente.svg",
          svg(1000, 1000, stacked_logo(NOIR), "VAL ACRYLICS - Isologo principal transparente"))
    write(v + "logo_horizontal.svg",
          svg(1400, 400, horizontal_logo(NOIR), "VAL ACRYLICS - Logo horizontal"))
    write(v + "logo_monograma_va.svg",
          svg(200, 200, mono(NOIR), "VAL ACRYLICS - Monograma VA"))
    write(v + "logo_version_negativa_oro.svg",
          svg(1000, 1000, stacked_logo(CHAMP, bg_square=NOIR), "VAL ACRYLICS - Negativo Rose Champagne"))
    for name, col in (("noir", NOIR), ("champagne", CHAMP), ("cream", CREAM), ("blush", BLUSH)):
        write(f"01_Logos/Monogramas/monograma_va_{name}.svg",
              svg(200, 200, mono(col), f"Monograma VA - {name}"))
    write("01_Logos/Monogramas/monograma_va_sello_circular.svg",
          svg(200, 200, f'<circle cx="100" cy="100" r="96" fill="{BLUSH}"/>'
                        f'<circle cx="100" cy="100" r="88" fill="none" stroke="{NOIR}" stroke-width="0.8"/>'
              + mono(NOIR, 18, 14, 0.82), "Monograma VA - sello circular"))


# ---------------------------------------------------------------- 03 papeleria (unidades 0.1 mm)
def build_stationery():
    c = CONTACT
    front = "\n".join([
        f'<rect width="900" height="500" fill="{NOIR}"/>',
        mono(CHAMP, 450 - 100 * 1.15, 40, 1.15),
        text(450, 347, "VAL ACRYLICS", 50, SERIF, CHAMP, ls=7, weight=600),
        f'<line x1="425" y1="368" x2="475" y2="368" stroke="{CHAMP}" stroke-width="1.2"/>',
        text(450, 400, "NAIL STUDIO", 16, SANS, CHAMP, ls=9, weight=500),
    ])
    print_piece("tarjeta_presentacion_frente", NOIR, front, "Tarjeta de presentacion - frente (90x50 mm)")

    back = "\n".join([
        f'<rect width="900" height="500" fill="{BLUSH}"/>',
        f'<rect x="40" y="40" width="820" height="420" fill="none" stroke="{CHAMP}" stroke-width="1.2"/>',
        text(90, 150, c["nombre"].upper(), 42, SERIF, NOIR, ls=6, anchor="start", weight=600),
        text(90, 186, c["cargo"].upper(), 14, SANS, NOIR, ls=4, anchor="start", weight=500),
        f'<line x1="90" y1="212" x2="170" y2="212" stroke="{CHAMP}" stroke-width="2"/>',
        text(90, 272, "WhatsApp   " + c["whatsapp"], 19, SANS, NOIR, ls=0.6, anchor="start"),
        text(90, 308, "Instagram   " + c["instagram"], 19, SANS, NOIR, ls=0.6, anchor="start"),
        text(90, 344, c["ubicacion"], 19, SANS, NOIR, ls=0.6, anchor="start"),
        text(90, 420, SLOGAN, 22, SERIF, NOIR, ls=0.5, anchor="start", style="italic"),
        mono(NOIR, 640, 110, 1.0),
        text(740, 345, "SOLO CON CITA", 13, SANS, NOIR, ls=6, weight=500),
    ])
    print_piece("tarjeta_presentacion_vuelta", BLUSH, back, "Tarjeta de presentacion - vuelta (90x50 mm)")

    cells = []
    r, x0, y0, gap = 38, 240, 225, 105
    for i in range(10):
        cx, cy = x0 + (i % 5) * gap, y0 + (i // 5) * 100
        last = i == 9
        cells.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{BLUSH if last else "none"}" '
                     f'stroke="{NOIR if last else CHAMP}" stroke-width="{1.6 if last else 1.4}"/>')
        if last:
            cells.append(text(cx, cy - 1, "10", 26, SERIF, NOIR, weight=600))
            cells.append(text(cx, cy + 19, "REGALO", 9, SANS, NOIR, ls=2, weight=600))
        else:
            cells.append(text(cx, cy + 9, str(i + 1), 26, SERIF, CHAMP, weight=600))
    loyalty = "\n".join([
        f'<rect width="900" height="500" fill="{CREAM}"/>',
        mono(NOIR, 50, 30, 0.55),
        text(175, 80, "VAL ACRYLICS", 34, SERIF, NOIR, ls=5, anchor="start", weight=600),
        text(176, 108, "TARJETA DE LEALTAD · 10 CITAS", 13, SANS, NOIR, ls=4, anchor="start", weight=500),
        text(560, 108, "Nombre: ______________________", 15, SANS, NOIR, anchor="start"),
        f'<line x1="60" y1="140" x2="840" y2="140" stroke="{CHAMP}" stroke-width="1.2"/>',
        *cells,
        text(450, 418, "Completa 10 citas y recibe un Nail Art de cortesía", 21, SERIF, NOIR, style="italic"),
        text(450, 452, "O 15% DE DESCUENTO EN TU SIGUIENTE SET · VÁLIDA 12 MESES", 11, SANS, NOIR, ls=2.5,
             weight=500),
    ])
    print_piece("tarjeta_lealtad_10_citas", CREAM, loyalty, "Tarjeta de lealtad 10 citas (90x50 mm)")

    for name, label in (("hoja_membretada", "Carta"), ("hoja_membretada_A4", "A4")):
        _, W, H, _ = _SPEC[name]
        w, h = W * 10, H * 10
        body = "\n".join([
            f'<rect width="{w:g}" height="{h:g}" fill="#FFFFFF"/>',
            f'<g transform="translate(200 150) scale(0.5)">{horizontal_logo(NOIR)}</g>',
            text(w - 200, 205, "WhatsApp " + c["whatsapp"], 26, SANS, NOIR, anchor="end"),
            text(w - 200, 245, "Instagram " + c["instagram"], 26, SANS, NOIR, anchor="end"),
            text(w - 200, 285, c["ubicacion"], 26, SANS, "#9a7466", anchor="end", weight=500),
            f'<line x1="200" y1="370" x2="{w - 200:g}" y2="370" stroke="{CHAMP}" stroke-width="2"/>',
            mono(NOIR, w - 1050, h - 1150, 4.5, opacity=0.04),
            f'<rect x="0" y="{h - 160:g}" width="{w:g}" height="160" fill="{BLUSH}"/>',
            text(w / 2, h - 88, SLOGAN, 34, SERIF, NOIR, ls=0.5, style="italic"),
            text(w / 2, h - 46, c["ubicacion"].upper(), 18, SANS, NOIR, ls=4, weight=500),
        ])
        print_piece(name, "#FFFFFF", body, f"Hoja membretada {label}")


def build_letterhead_html():
    logo = (ROOT / "01_Logos/Vectorial/logo_horizontal.svg").read_text(encoding="utf-8")
    logo = "<svg" + logo.split("<svg", 1)[1].replace('width="1400" height="400"', 'width="100%" height="100%"', 1)
    wm_svg = svg(200, 200, mono(NOIR), "Monograma").split("\n", 1)[1].replace(
        'width="200" height="200"', 'width="100%" height="100%"', 1)
    c = {k: escape(v) for k, v in CONTACT.items()}
    html = f'''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>Hoja membretada - VAL ACRYLICS</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
  /* Fuentes oficiales locales (00_Fuentes) */
  @font-face {{ font-family:'Cormorant Garamond'; font-weight:500; src:url('../00_Fuentes/CormorantGaramond-Medium.ttf'); }}
  @font-face {{ font-family:'Cormorant Garamond'; font-weight:400; font-style:italic; src:url('../00_Fuentes/CormorantGaramond-Italic.ttf'); }}
  @font-face {{ font-family:'Montserrat'; font-weight:400; src:url('../00_Fuentes/Montserrat-Regular.ttf'); }}
  @font-face {{ font-family:'Montserrat'; font-weight:500; src:url('../00_Fuentes/Montserrat-Medium.ttf'); }}
  @font-face {{ font-family:'Montserrat'; font-weight:600; src:url('../00_Fuentes/Montserrat-SemiBold.ttf'); }}
  /* Tamano Carta. Para A4 cambia a: size: A4;  y .page {{ width:210mm; height:297mm }} */
  @page {{ size: letter; margin: 0; }}
  :root {{ --blush:{BLUSH}; --noir:{NOIR}; --cream:{CREAM}; --champ:{CHAMP}; }}
  * {{ box-sizing: border-box; }}
  html, body {{ margin:0; background:#e9e4e1; font-family:{SANS}; color:var(--noir); font-variant-numeric:lining-nums; }}
  .page {{ width:215.9mm; height:279.4mm; margin:10mm auto; background:#fff; position:relative; overflow:hidden;
          box-shadow:0 4px 30px rgba(0,0,0,.12); }}
  header {{ display:flex; justify-content:space-between; align-items:center; padding:15mm 20mm 6mm; }}
  header .logo {{ width:70mm; height:20mm; }}
  header .contact {{ text-align:right; font-size:8.5pt; line-height:1.6; letter-spacing:.02em; }}
  header .contact .web {{ color:#9a7466; font-weight:500; }}
  .rule {{ height:0; border-top:.6pt solid var(--champ); margin:0 20mm; }}
  main {{ padding:12mm 20mm; font-size:10.5pt; line-height:1.6; min-height:180mm; outline:none; position:relative; z-index:1; }}
  main h1 {{ font-family:{SERIF}; font-weight:500; font-size:22pt; letter-spacing:.04em; margin:0 0 6mm; }}
  .wm {{ position:absolute; right:-10mm; bottom:20mm; width:95mm; height:95mm; opacity:.04; }}
  footer {{ position:absolute; left:0; right:0; bottom:0; height:16mm; background:var(--blush); text-align:center; padding-top:3.2mm; }}
  footer .slogan {{ font-family:{SERIF}; font-style:italic; font-size:12pt; }}
  footer .addr {{ font-size:6.5pt; letter-spacing:.3em; text-transform:uppercase; margin-top:.6mm; font-weight:500; }}
  .hint {{ text-align:center; font-size:12px; color:#777; margin:14px 16px 0; }}
  @media print {{ html, body {{ background:#fff; }} .page {{ margin:0; box-shadow:none; }} .hint {{ display:none; }}
                 * {{ -webkit-print-color-adjust:exact; print-color-adjust:exact; }} }}
</style>
</head>
<body>
<p class="hint">Haz clic en el cuerpo de la hoja para escribir. Imprime o guarda como PDF con Ctrl+P (m&aacute;rgenes: ninguno, gr&aacute;ficos de fondo: activado).</p>
<div class="page">
  <header>
    <div class="logo">{logo}</div>
    <div class="contact">WhatsApp {c["whatsapp"]}<br>Instagram {c["instagram"]}<br><span class="web">{c["ubicacion"]}</span></div>
  </header>
  <div class="rule"></div>
  <main contenteditable="true">
    <h1>Asunto del documento</h1>
    <p>Fecha: __ / __ / ____</p>
    <p>Estimada clienta:</p>
    <p>Escribe aqu&iacute; el contenido de tu carta, cotizaci&oacute;n o pol&iacute;tica de servicio.</p>
    <p>Con cari&ntilde;o,<br><strong>{c["nombre"]}</strong><br>{c["cargo"]}</p>
  </main>
  <div class="wm">{wm_svg}</div>
  <footer><div class="slogan">{SLOGAN}</div><div class="addr">{c["ubicacion"]}</div></footer>
</div>
</body>
</html>
'''
    write("03_Papeleria/hoja_membretada.html", html)


# ---------------------------------------------------------------- 05 packaging
def build_packaging():
    label = "\n".join([
        f'<rect width="400" height="250" fill="{BLUSH}"/>',
        f'<rect x="12" y="12" width="376" height="226" fill="none" stroke="{CHAMP}" stroke-width="1"/>',
        mono(NOIR, 18, 50, 0.72),
        f'<line x1="172" y1="45" x2="172" y2="205" stroke="{NOIR}" stroke-width="0.8"/>',
        text(190, 78, "VAL ACRYLICS", 24, SERIF, NOIR, ls=2, anchor="start", weight=600),
        text(190, 100, "NAIL STUDIO", 9, SANS, NOIR, ls=3.5, anchor="start", weight=500),
        text(190, 140, "Aceite de", 22, SERIF, NOIR, anchor="start", style="italic"),
        text(190, 163, "cutícula", 22, SERIF, NOIR, anchor="start", style="italic"),
        text(190, 190, "JOJOBA · VIT. E · ALMENDRA", 8, SANS, NOIR, ls=1, anchor="start", weight=500),
        text(190, 211, "5 ml · 10 ml   LOTE ______", 8, SANS, NOIR, ls=0.5, anchor="start", weight=500),
    ])
    print_piece("etiqueta_gotero_cuticula", BLUSH, label, "Etiqueta gotero aceite de cuticula (40x25 mm)")

    rules = [
        ("Hidrata a diario", ["Aplica aceite de cutícula mañana y noche;",
                              "mantiene flexible el acrílico y sana la cutícula."]),
        ("Protege tus manos", ["Usa guantes para limpiar y evita acetona,",
                               "cloro y químicos agresivos sobre tus uñas."]),
        ("No son herramientas", ["No abras latas ni despegues etiquetas con",
                                 "ellas: un golpe puede levantar o fracturar."]),
        ("Retoque a tiempo", ["Agenda cada 2–3 semanas. Si algo se levanta,",
                              "no lo arranques: escríbenos y lo resolvemos."]),
    ]
    items = []
    for i, (t, lines) in enumerate(rules):
        y = 300 + i * 150
        items.append(f'<circle cx="150" cy="{y + 12}" r="34" fill="{BLUSH}" stroke="{CHAMP}" stroke-width="1.4"/>')
        items.append(text(150, y + 25, f"0{i + 1}", 34, SERIF, NOIR, weight=600))
        items.append(text(215, y, t.upper(), 21, SANS, NOIR, ls=4, anchor="start", weight=600))
        for j, ln in enumerate(lines):
            items.append(text(215, y + 37 + j * 31, ln, 27, SERIF, NOIR, anchor="start"))
    aftercare = "\n".join([
        f'<rect width="1000" height="1000" fill="{CREAM}"/>',
        f'<rect x="30" y="30" width="940" height="940" fill="none" stroke="{CHAMP}" stroke-width="1.4"/>',
        mono(NOIR, 500 - 45, 60, 0.45),
        text(500, 200, "Cuidados de tus uñas acrílicas", 52, SERIF, NOIR, style="italic"),
        text(500, 240, "AFTERCARE · VAL ACRYLICS NAIL STUDIO", 16, SANS, NOIR, ls=6, weight=500),
        *items,
        f'<line x1="400" y1="880" x2="600" y2="880" stroke="{CHAMP}" stroke-width="1.4"/>',
        text(500, 925, f'WhatsApp {CONTACT["whatsapp"]}  ·  {CONTACT["instagram"]}', 18, SANS, NOIR, ls=2),
    ])
    print_piece("tarjeta_aftercare_cuidados", CREAM, aftercare, "Tarjeta aftercare (100x100 mm)")

    sticker = "\n".join([
        f'<circle cx="250" cy="250" r="250" fill="{BLUSH}"/>',
        f'<circle cx="250" cy="250" r="228" fill="none" stroke="{NOIR}" stroke-width="1.2"/>',
        mono(NOIR, 250 - 100 * 1.15, 50, 1.15),
        text(250, 337, "VAL ACRYLICS", 38, SERIF, NOIR, ls=5, weight=600),
        text(250, 377, "GRACIAS POR CONSENTIRTE", 13, SANS, NOIR, ls=4, weight=500),
    ])
    print_piece("sticker_circular_50mm", BLUSH, sticker, "Sticker circular 50 mm")


# ---------------------------------------------------------------- 04 redes / 06 digital
def star_points(cx, cy, ro, ri, n=5):
    pts = []
    for k in range(n * 2):
        r = ro if k % 2 == 0 else ri
        a = -math.pi / 2 + k * math.pi / n
        pts.append(f"{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}")
    return " ".join(pts)


def icons():
    return {
        "precios": ('<path d="M -20 -125 L 115 -125 L 115 10 L -10 135 L -145 0 Z"/>'
                    '<circle cx="65" cy="-75" r="18"/>'
                    + text(-15, 45, "$", 140, SERIF, NOIR, weight=500, extra=' stroke="none"')),
        "citas": ('<rect x="-125" y="-105" width="250" height="230" rx="20"/>'
                  '<line x1="-125" y1="-40" x2="125" y2="-40"/>'
                  '<line x1="-65" y1="-135" x2="-65" y2="-80"/><line x1="65" y1="-135" x2="65" y2="-80"/>'
                  '<polyline points="-55,40 -15,80 60,0"/>'),
        "cuidados": ('<rect x="-28" y="-150" width="56" height="70" rx="28"/>'
                     '<rect x="-50" y="-80" width="100" height="32" rx="6"/>'
                     '<rect x="-85" y="-48" width="170" height="190" rx="32"/>'
                     '<line x1="-45" y1="30" x2="45" y2="30"/><line x1="-45" y1="65" x2="20" y2="65"/>'),
        "resenas": f'<polygon points="{star_points(0, 10, 145, 60)}"/>',
        "ubicacion": ('<path d="M 0 145 C -40 85 -110 25 -110 -35 A 110 110 0 1 1 110 -35 C 110 25 40 85 0 145 Z"/>'
                      '<circle cx="0" cy="-35" r="40"/>'),
    }


LABELS = {"precios": "PRECIOS", "citas": "CITAS", "cuidados": "CUIDADOS",
          "resenas": "RESEÑAS", "ubicacion": "UBICACIÓN"}


def build_social():
    for key, icon in icons().items():
        body = "\n".join([
            '<rect width="1080" height="1920" fill="url(#aura)"/>',
            mono(NOIR, 540 - 45, 210, 0.45),
            f'<circle cx="540" cy="960" r="330" fill="{CREAM}"/>',
            f'<circle cx="540" cy="960" r="300" fill="none" stroke="{CHAMP}" stroke-width="4"/>',
            f'<g transform="translate(540 960)" fill="none" stroke="{NOIR}" stroke-width="12" '
            f'stroke-linejoin="round" stroke-linecap="round">{icon}</g>',
            text(540, 1440, LABELS[key], 84, SERIF, NOIR, ls=16, weight=600),
            f'<line x1="490" y1="1490" x2="590" y2="1490" stroke="{CHAMP}" stroke-width="3"/>',
            text(540, 1560, "VAL ACRYLICS · NAIL STUDIO", 26, SANS, NOIR, ls=10, weight=500),
        ])
        write(f"04_Redes_Sociales/highlight_{key}.svg",
              svg(1080, 1920, body, f"Highlight Instagram - {LABELS[key]}", defs=aura("aura", cy="50%")))

    write("04_Redes_Sociales/avatar_perfil.svg",
          svg(1000, 1000, f'<rect width="1000" height="1000" fill="{BLUSH}"/>' +
              stacked_logo(NOIR, bg_circle=BLUSH), "Avatar perfil redes"))

    # Plantilla historia: lista de precios (datos en PRICES)
    lines = []
    for i, (n, value, prefix) in enumerate(PRICES):
        y = 760 + i * 130
        lines.append(text(130, y, n, 50, SERIF, NOIR, anchor="start"))
        lines.append(text(950, y, price_label(value, prefix), 38, SANS, NOIR, anchor="end", weight=500))
        lines.append(f'<line x1="130" y1="{y + 42}" x2="950" y2="{y + 42}" stroke="{CHAMP}" stroke-width="2"/>')
    story = "\n".join([
        '<rect width="1080" height="1920" fill="url(#aura)"/>',
        mono(NOIR, 540 - 90, 200, 0.9),
        text(540, 560, "Price List", 120, SERIF, NOIR, style="italic"),
        text(540, 630, "SERVICIOS & PRECIOS 2026", 28, SANS, NOIR, ls=12, weight=500),
        *lines,
        f'<rect x="300" y="1600" width="480" height="110" rx="55" fill="{NOIR}"/>',
        text(540, 1666, "AGENDA TU CITA", 30, SANS, CREAM, ls=8, weight=600),
        text(540, 1790, f'WhatsApp {CONTACT["whatsapp"]}  ·  {CONTACT["instagram"]}', 28, SANS, NOIR, ls=1.5),
    ])
    write("04_Redes_Sociales/plantilla_historia_precios.svg",
          svg(1080, 1920, story, "Plantilla historia - lista de precios", defs=aura()))

    banner = "\n".join([
        '<rect width="1500" height="500" fill="url(#aura)"/>',
        f'<g transform="translate(330 70) scale(0.6)">{horizontal_logo(NOIR)}</g>',
        text(750, 380, SLOGAN, 46, SERIF, NOIR, ls=0.5, style="italic"),
        text(750, 430, "LUXURY ACRYLICS & BESPOKE NAIL STUDIO · " + CONTACT["ubicacion"].upper(), 17, SANS, NOIR,
             ls=7, weight=500),
    ])
    write("06_Digital/banner_web_1500x500.svg",
          svg(1500, 500, banner, "Banner web 1500x500", defs=aura(cy="40%")))


if __name__ == "__main__":
    print("Generando vectores VAL ACRYLICS (texto convertido a trazados) ...")
    build_logos()
    build_stationery()
    build_letterhead_html()
    build_packaging()
    build_social()
    print("Listo.")
