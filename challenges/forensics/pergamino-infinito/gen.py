"""100 000 líneas de cantos en latín; una sola contiene la flag."""
import random
from pathlib import Path

FLAG = "flag{gr3p_th3_muf4s_s0ng}"
WORDS = ("apollo musa carmen lyra delphi oraculum pythia serpens deus dea laurus sol lux "
         "canticum versus aurum arcus sagitta templum parnassus fons castalia vates fatum "
         "flagellum flamma flagrans nox dies aeternus divinus sacer gloria victoria").split()
LINES = 100_000


def build(out_dir: Path):
    rng = random.Random(9)
    pos = rng.randint(LINES // 3, LINES - 1000)
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "pergamino.txt", "w") as f:
        for i in range(LINES):
            line = " ".join(rng.choice(WORDS) for _ in range(rng.randint(6, 16)))
            if i == pos:
                line += " " + FLAG + " " + " ".join(rng.choice(WORDS) for _ in range(5))
            f.write(f"{line.capitalize()}.\n")
