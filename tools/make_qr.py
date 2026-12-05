"""QR para registrarse en el CTF: ./deploy.sh qr <url-de-registro>"""
import sys
from pathlib import Path

import qrcode

url = sys.argv[1]
out = Path(sys.argv[2] if len(sys.argv) > 2 else "out/qr-registro.png")
out.parent.mkdir(parents=True, exist_ok=True)
img = qrcode.make(url, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=12, border=4)
img.save(out)
print(f"QR -> {out}  ({url})")
