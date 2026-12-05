"""100 000 líneas de registros mercantiles en latín; una sola contiene la flag."""
import random
from pathlib import Path

FLAG = "flag{gr3p_3l_c3ns0_d3_m4l4c4}"
WORDS = ("malaca portus navis amphora garum oleum vinum argentum ferrum lex municipium "
         "senatus mercator mare alboran pharus murus theatrum arx tabula sigillum vectigal "
         "flagellum flamma flagrans custos nauta colonia pactum honor civitas").split()
LINES = 100_000


def build(out_dir: Path):
    rng = random.Random(9)
    pos = rng.randint(LINES // 3, LINES - 1000)
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "censo_portuario.txt", "w") as f:
        for i in range(LINES):
            line = " ".join(rng.choice(WORDS) for _ in range(rng.randint(6, 16)))
            if i == pos:
                line += " " + FLAG + " " + " ".join(rng.choice(WORDS) for _ in range(5))
            f.write(f"{line.capitalize()}.\n")
