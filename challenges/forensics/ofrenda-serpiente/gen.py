"""Un .zip disfrazado de .jpg."""
import zipfile
from pathlib import Path

FLAG = "flag{tr0jan_h0rs3_byt3s}"


def build(out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_dir / "ofrenda_piton.jpg", "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("ofrenda/ultimo_aliento.txt",
                   "Mortal, has visto mas alla del velo.\n"
                   "Pitón no entregó una imagen, sino su esencia:\n\n" + FLAG + "\n")
