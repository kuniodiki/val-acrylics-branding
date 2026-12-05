# -*- coding: utf-8 -*-
"""
VAL ACRYLICS - NAIL STUDIO
Exportacion de mapas de bits (PNG / JPG / ICO) y PDF de imprenta a partir de los SVG maestros.

Requisitos:  pip install pillow cairosvg pypdf fonttools uharfbuzz
Uso:         python generate_vectors.py   (si cambiaste la geometria / textos)
             python build_assets.py

Tipografias: generate_vectors.py convierte todo el texto a trazados con las fuentes
oficiales de 00_Fuentes/ (Cormorant Garamond + Montserrat), asi que el render es identico
en cualquier equipo y los PDF de imprenta no necesitan fuentes incrustadas.
"""
import base64
from html import escape
import io
from pathlib import Path

import cairosvg
from PIL import Image
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject

from generate_vectors import BLEED_MM, CONTACT, PRINT_SPECS, SLOGAN, SLUG_MM

ROOT = Path(__file__).resolve().parent
VEC = ROOT / "01_Logos" / "Vectorial"
PNG_DIR = ROOT / "01_Logos" / "PNG_Transparente"
JPG_DIR = ROOT / "01_Logos" / "JPG_Fondos"
MONO_DIR = ROOT / "01_Logos" / "Monogramas"

NOIR, BLUSH, CREAM, CHAMP = "#1A1A1A", "#FCE4EC", "#FAF7F5", "#D8B4A6"
DPI = 300
SIZES = (2000, 1080, 512)


# ---------------------------------------------------------------- render
def check_outlined(svg_text, path):
    """Los SVG deben llevar el texto convertido a trazados (sin dependencia de fuentes)."""
    if "<text" in svg_text:
        raise RuntimeError(f"{path} contiene <text> sin convertir: ejecuta python generate_vectors.py")


def prepare(svg_text, recolor=None):
    out = svg_text
    if recolor:
        for a, b in recolor.items():
            out = out.replace(a, b)
    return out.encode("utf-8")


def render(svg_path, width=None, height=None, recolor=None):
    raw = Path(svg_path).read_text(encoding="utf-8")
    check_outlined(raw, svg_path)
    data = prepare(raw, recolor)
    png = cairosvg.svg2png(bytestring=data, output_width=width, output_height=height)
    return Image.open(io.BytesIO(png)).convert("RGBA")


def save_png(img, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, dpi=(DPI, DPI), optimize=True)
    log(path)


def save_jpg(img, path, bg):
    canvas = Image.new("RGB", img.size, bg)
    canvas.paste(img, mask=img.split()[3])
    canvas.save(path, quality=95, dpi=(DPI, DPI), subsampling=0)
    log(path)


def on_canvas(img, size, bg, fill=0.8):
    """Centra el logo dentro de un lienzo solido conservando proporcion."""
    W, H = size
    s = min(W * fill / img.width, H * fill / img.height)
    logo = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    canvas = Image.new("RGBA", size, bg)
    canvas.alpha_composite(logo, ((W - logo.width) // 2, (H - logo.height) // 2))
    return canvas


def log(path):
    print("  +", Path(path).relative_to(ROOT))


def mm_px(mm):
    return round(mm / 25.4 * DPI)


# ---------------------------------------------------------------- 01 logos
LOGOS = ["logo_principal_blush", "logo_principal_transparente", "logo_horizontal",
         "logo_monograma_va", "logo_version_negativa_oro"]


def build_logo_pngs():
    for name in LOGOS:
        for px in SIZES:
            img = render(VEC / f"{name}.svg", width=px)  # horizontal: px = ancho
            save_png(img, PNG_DIR / f"{name}_{px}px.png")


def build_logo_jpgs():
    bgs = {"cream": CREAM, "blush": BLUSH, "noir": NOIR}
    light = {NOIR: CREAM}  # sobre Noir los elementos pasan a Soft Cream
    for name, size in (("logo_principal_transparente", (2000, 2000)),
                       ("logo_horizontal", (2400, 1200)),
                       ("logo_monograma_va", (2000, 2000))):
        for bgname, bg in bgs.items():
            img = render(VEC / f"{name}.svg", width=2000, recolor=light if bgname == "noir" else None)
            save_jpg(on_canvas(img, size, bg, 0.82 if name != "logo_monograma_va" else 0.6),
                     JPG_DIR / f"{name}_fondo_{bgname}.jpg", bg)
    for bgname in ("cream", "noir"):
        img = render(VEC / "logo_principal_blush.svg", width=1800)
        save_jpg(on_canvas(img, (2000, 2000), bgs[bgname], 0.9), JPG_DIR / f"logo_principal_blush_fondo_{bgname}.jpg",
                 bgs[bgname])
    img = render(VEC / "logo_version_negativa_oro.svg", width=2000)
    save_jpg(img, JPG_DIR / "logo_version_negativa_oro_fondo_noir.jpg", NOIR)


def build_monograms():
    for svg in sorted(MONO_DIR.glob("*.svg")):
        for px in SIZES:
            save_png(render(svg, width=px), MONO_DIR / f"{svg.stem}_{px}px.png")
    seal = render(MONO_DIR / "monograma_va_sello_circular.svg", width=256)
    seal.save(MONO_DIR / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    log(MONO_DIR / "favicon.ico")


# ---------------------------------------------------------------- 03 / 05 imprenta
PT_PER_MM = 72 / 25.4


def svg_to_pdf(src, pdf, boxes=None):
    raw = src.read_text(encoding="utf-8")
    check_outlined(raw, src)
    cairosvg.svg2pdf(bytestring=raw.encode("utf-8"), write_to=str(pdf))
    if boxes:  # TrimBox / BleedBox para el RIP de la imprenta
        reader, writer = PdfReader(str(pdf)), PdfWriter()
        for page in reader.pages:
            for key, (x, y, w, h) in boxes.items():
                setattr(page, key, RectangleObject([x * PT_PER_MM, y * PT_PER_MM,
                                                    (x + w) * PT_PER_MM, (y + h) * PT_PER_MM]))
            writer.add_page(page)
        writer.add_metadata({"/Title": f"VAL ACRYLICS - {src.stem}", "/Author": "VAL ACRYLICS Nail Studio"})
        with open(pdf, "wb") as fh:
            writer.write(fh)
    log(pdf)


def build_print():
    for folder, name, W, H, bleed in PRINT_SPECS:
        d = ROOT / folder
        svg_to_pdf(d / f"{name}.svg", d / f"{name}.pdf")
        save_png(render(d / f"{name}.svg", width=mm_px(W)), d / f"{name}_300dpi.png")
        if not bleed:
            continue
        bd = d / "Imprenta_Con_Sangrado"
        b, o = BLEED_MM, BLEED_MM + SLUG_MM
        svg_to_pdf(bd / f"{name}_sangrado.svg", bd / f"{name}_sangrado.pdf",
                   {"trimbox": (b, b, W, H), "bleedbox": (0, 0, W + 2 * b, H + 2 * b)})
        svg_to_pdf(bd / f"{name}_sangrado_marcas.svg", bd / f"{name}_sangrado_marcas.pdf",
                   {"trimbox": (o, o, W, H), "bleedbox": (o - b, o - b, W + 2 * b, H + 2 * b)})


# ---------------------------------------------------------------- 04 redes / 06 digital
def build_social():
    d = ROOT / "04_Redes_Sociales"
    for svg in sorted(d.glob("highlight_*.svg")) + [d / "plantilla_historia_precios.svg"]:
        save_png(render(svg, width=1080), d / f"{svg.stem}.png")
    save_png(render(d / "avatar_perfil.svg", width=1080), d / "avatar_perfil_1080.png")
    save_png(render(d / "avatar_perfil.svg", width=512), d / "avatar_whatsapp_business_512.png")
    dd = ROOT / "06_Digital"
    save_png(render(dd / "banner_web_1500x500.svg", width=1500), dd / "banner_web_1500x500.png")
    save_png(render(dd / "banner_web_1500x500.svg", width=3000), dd / "banner_web_1500x500@2x.png")


def build_signature():
    # Gmail/Outlook no muestran SVG: se incrusta PNG base64 (240 px para pantallas retina, se ve a 96 px)
    logo = render(VEC / "logo_principal_blush.svg", width=240)
    buf = io.BytesIO()
    logo.save(buf, "PNG", optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode()
    save_png(logo, ROOT / "06_Digital" / "firma_logo_240px.png")

    c = {k: escape(v) for k, v in CONTACT.items()}
    serif = "Georgia, 'Times New Roman', Times, serif"
    sans = "Arial, Helvetica, sans-serif"
    html = f'''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Firma de correo - VAL ACRYLICS</title>
</head>
<body style="margin:0;padding:24px 16px;background:#ffffff;">
<!--
  COMO INSTALAR
  1. Abre este archivo en Chrome/Edge, selecciona todo el bloque de la firma (desde el logo hasta el aviso) y copia (Ctrl+C).
  2. Gmail: Configuracion > Ver toda la configuracion > Firma > Crear > pegar (Ctrl+V).
     Outlook: Archivo > Opciones > Correo > Firmas > Nueva > pegar.
  3. Algunos clientes bloquean imagenes base64: en ese caso sube 06_Digital/firma_logo_240px.png a tu web o
     a un hosting de imagenes y reemplaza el src="data:..." por la URL publica.
  Los datos salen de CONTACT en generate_vectors.py: editalos alli y vuelve a ejecutar build_assets.py.
-->
<table role="presentation" cellpadding="0" cellspacing="0" border="0" width="100%"
       style="max-width:560px;border-collapse:collapse;font-family:{sans};color:{NOIR};">
  <tr>
    <td width="112" valign="middle" style="padding:0 18px 0 0;width:112px;">
      <a href="{c["instagram_link"]}" style="text-decoration:none;">
        <img src="data:image/png;base64,{b64}" width="96" height="96" alt="VAL ACRYLICS Nail Studio"
             style="display:block;width:96px;height:96px;border:0;border-radius:48px;">
      </a>
    </td>
    <td valign="middle" style="border-left:1px solid {CHAMP};padding:2px 0 2px 18px;">
      <div style="font-family:{serif};font-size:19px;letter-spacing:2px;line-height:24px;color:{NOIR};">{c["nombre"].upper()}</div>
      <div style="font-family:{sans};font-size:10px;letter-spacing:3px;line-height:16px;color:#9a7466;text-transform:uppercase;">{c["cargo"]} &middot; Val Acrylics Nail Studio</div>
      <div style="height:10px;line-height:10px;font-size:0;">&nbsp;</div>
      <div style="font-family:{sans};font-size:12px;line-height:19px;color:{NOIR};">
        <a href="{c["whatsapp_link"]}" style="color:{NOIR};text-decoration:none;"><strong style="color:#9a7466;">WhatsApp</strong>&nbsp; {c["whatsapp"]}</a><br>
        <a href="{c["instagram_link"]}" style="color:{NOIR};text-decoration:none;"><strong style="color:#9a7466;">Instagram</strong>&nbsp; {c["instagram"]}</a><br>
        <span style="color:{NOIR};">{c["ubicacion"]}</span>
      </div>
      <div style="height:10px;line-height:10px;font-size:0;">&nbsp;</div>
      <table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>
        <td style="background:{NOIR};border-radius:14px;padding:6px 14px;">
          <a href="{c["whatsapp_link"]}?text=Hola%20Val%2C%20quiero%20agendar%20una%20cita"
             style="font-family:{sans};font-size:10px;letter-spacing:2px;color:{CREAM};text-decoration:none;font-weight:bold;">AGENDA TU CITA</a>
        </td>
        <td style="padding-left:12px;font-family:{serif};font-style:italic;font-size:13px;color:{NOIR};">{escape(SLOGAN)}</td>
      </tr></table>
    </td>
  </tr>
  <tr><td colspan="2" style="padding-top:14px;">
    <div style="height:3px;line-height:3px;font-size:0;background:{BLUSH};">&nbsp;</div>
    <div style="font-family:{sans};font-size:9px;line-height:14px;color:#8a8a8a;padding-top:8px;">
      Atenci&oacute;n solo con cita previa. Este mensaje y sus anexos son confidenciales y para uso exclusivo de su destinatario.
    </div>
  </td></tr>
</table>
</body>
</html>
'''
    out = ROOT / "06_Digital" / "firma_correo.html"
    out.write_text(html, encoding="utf-8")
    log(out)


if __name__ == "__main__":
    build_logo_pngs()
    build_logo_jpgs()
    build_monograms()
    build_print()
    build_social()
    build_signature()
    print("Listo.")
