"""Invitación a los Juegos Píticos, compartida por dos retos:
  - Velo de la Invitación: flag escrita en un color casi idéntico al fondo.
  - Sombra del Autor: flag en los metadatos (EXIF Artist + texto PNG Author).

Si existe assets/invitacion_base.png (el diseño original), se usa como fondo.
"""
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, PngImagePlugin

FLAG_COLOR = "flag{1nv1s1ble}"
FLAG_META = "flag{D0_N0t_Trust_Th3_G0d_0f_D3c3pt10n}"
HERE = Path(__file__).parent
NAME = "invitacion_juegos_piticos.png"
BG = (24, 18, 40)


def make_base() -> Image.Image:
    img = Image.new("RGB", (1080, 1350), BG)
    d = ImageDraw.Draw(img)
    gold = (222, 180, 90)
    d.rectangle((40, 40, 1040, 1310), outline=gold, width=6)
    d.rectangle((60, 60, 1020, 1290), outline=gold, width=2)
    d.text((540, 230), "CODISSEUM", fill=gold, font=ImageFont.load_default(size=120), anchor="mm")
    d.text((540, 340), "Los Juegos Píticos de Simia IV", fill=(240, 230, 210),
           font=ImageFont.load_default(size=44), anchor="mm")
    body = ("Las deidades os convocan.\n\nOlympus, Void y Hades\nse disputan el favor de Apolo.\n\n"
            "Elegid vuestra liga, reunid a vuestro equipo\ny entrad en la arena.")
    d.multiline_text((540, 700), body, fill=(240, 230, 210), font=ImageFont.load_default(size=40),
                     anchor="mm", align="center", spacing=14)
    d.text((540, 1180), "Que el oráculo os sea favorable", fill=gold,
           font=ImageFont.load_default(size=36), anchor="mm")
    return img


def build(out_dir: Path):
    base = HERE / "assets" / "invitacion_base.png"
    img = Image.open(base).convert("RGB") if base.exists() else make_base()
    d = ImageDraw.Draw(img)
    x, y = img.width // 2, int(img.height * 0.93)
    bg = img.getpixel((x, y))
    ghost = tuple(min(255, c + 3) for c in bg)  # +3 por canal: invisible a simple vista
    d.text((x, y), FLAG_COLOR, fill=ghost, font=ImageFont.load_default(size=34), anchor="mm")

    exif = img.getexif()
    exif[0x013B] = FLAG_META                     # Artist
    exif[0x8298] = "Apolo, dios del engaño"      # Copyright
    exif[0x010E] = "Invitación a los Juegos Píticos"  # ImageDescription
    info = PngImagePlugin.PngInfo()
    info.add_text("Author", FLAG_META)
    info.add_text("Title", "Invitación a los Juegos Píticos")

    out_dir.mkdir(parents=True, exist_ok=True)
    img.save(out_dir / NAME, pnginfo=info, exif=exif)
    other = HERE.parent / "sombra-del-autor" / "dist"
    other.mkdir(parents=True, exist_ok=True)
    shutil.copy(out_dir / NAME, other / NAME)
