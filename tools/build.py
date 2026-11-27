"""Ejecuta el gen.py de cada reto para producir sus ficheros en dist/."""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
only = sys.argv[1:]

for gen in sorted(ROOT.glob("challenges/*/*/gen.py")):
    chal = gen.parent
    if only and chal.name not in only:
        continue
    spec = importlib.util.spec_from_file_location(f"gen_{chal.name.replace('-', '_')}", gen)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.build(chal / "dist")
    print(f"  ✓ {chal.relative_to(ROOT)}")
