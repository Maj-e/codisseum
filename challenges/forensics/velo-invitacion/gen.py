"""Convocatoria de secur0 Málaga, compartida por dos retos:
  - Tinta Invisible en la Convocatoria: flag escrita en un color casi idéntico al fondo.
  - La Huella del Escriba: flag en los metadatos (EXIF Artist + texto PNG Author).

Si existe assets/convocatoria_base.png (un diseño propio), se usa como fondo.
"""
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, PngImagePlugin

FLAG_COLOR = "flag{t1nt4_d3_purpur4_t1r14}"
FLAG_META = "flag{m3t4d4t0s_d3l_4rch1v3r0_s3cur0}"
HERE = Path(__file__).parent
NAME = "convocatoria_secur0.png"
BG = (16, 22, 36)


def make_base() -> Image.Image:
    img = Image.new("RGB", (1080, 1350), BG)
    d = ImageDraw.Draw(img)
    gold = (212, 175, 95)
    cyan = (90, 200, 235)
    d.rectangle((40, 40, 1040, 1310), outline=gold, width=6)
    d.rectangle((60, 60, 1020, 1290), outline=cyan, width=2)
    d.text((540, 220), "secur0 CTF", fill=cyan, font=ImageFont.load_default(size=110), anchor="mm")
    d.text((540, 335), "OPERACIÓN MALAKA // MÁLAGA", fill=gold,
           font=ImageFont.load_default(size=42), anchor="mm")
    body = ("Tres mil años de historia descansan\nbajo las murallas de nuestra costa.\n\n"
            "Desde las factorías fenicias hasta la Alcazaba,\nalguien ha reactivado un protocolo ancestral.\n\n"
            "Formad vuestra célula de análisis,\ndesplegad vuestras herramientas y entrad en la red.")
    d.multiline_text((540, 710), body, fill=(235, 235, 240), font=ImageFont.load_default(size=36),
                     anchor="mm", align="center", spacing=14)
    d.text((540, 1180), "secur0 Málaga — Comunidad de Ciberseguridad", fill=gold,
           font=ImageFont.load_default(size=32), anchor="mm")
    return img


def build(out_dir: Path):
    base = HERE / "assets" / "convocatoria_base.png"
    img = Image.open(base).convert("RGB") if base.exists() else make_base()
    d = ImageDraw.Draw(img)
    x, y = img.width // 2, int(img.height * 0.93)
    bg = img.getpixel((x, y))
    ghost = tuple(min(255, c + 3) for c in bg)  # +3 por canal: invisible a simple vista
    d.text((x, y), FLAG_COLOR, fill=ghost, font=ImageFont.load_default(size=34), anchor="mm")

    exif = img.getexif()
    exif[0x013B] = FLAG_META                                  # Artist
    exif[0x8298] = "secur0 Málaga — Archivo Histórico"        # Copyright
    exif[0x010E] = "Convocatoria Oficial Operación Malaka"    # ImageDescription
    info = PngImagePlugin.PngInfo()
    info.add_text("Author", FLAG_META)
    info.add_text("Title", "Convocatoria Oficial Operación Malaka")

    out_dir.mkdir(parents=True, exist_ok=True)
    img.save(out_dir / NAME, pnginfo=info, exif=exif)
    other = HERE.parent / "sombra-del-autor" / "dist"
    other.mkdir(parents=True, exist_ok=True)
    shutil.copy(out_dir / NAME, other / NAME)
