"""Un .zip disfrazado de .jpg."""
import zipfile
from pathlib import Path

FLAG = "flag{c0ntr4b4nd0_3n_l0s_m4g1c_byt3s}"


def build(out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_dir / "reliquia_alcazaba.jpg", "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("alijo/manifiesto_secreto.txt",
                   "Operador, has mirado más allá del disfraz.\n"
                   "Lo que parecía una fotografía del museo era un contenedor sellado:\n\n" + FLAG + "\n")
