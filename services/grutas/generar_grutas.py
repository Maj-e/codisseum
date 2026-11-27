"""Genera el laberinto de las Grutas de la Fócida.

Una sola vasija cumple: tamaño 42 bytes Y propietario sacerdotisa.
Señuelos: vasijas de 42 bytes de otros dueños, y vasijas de la sacerdotisa con otro tamaño.
"""
import os
import random
import sys

FLAG = "flag{f1nd_th3_pyth1an_v4p0rs}"
root = sys.argv[1]
rng = random.Random(4242)

owners = ["sacerdote", "pitia", "oraculo", "guardian", "peregrino", "root"]
words = "vapor ceniza laurel ofrenda aceite trigo vino miel sal polvo agua humo".split()


def uid(name):
    import pwd
    return pwd.getpwnam(name).pw_uid


def write(path, content, owner):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(content)
    os.chown(path, uid(owner), uid(owner))
    os.chmod(path, 0o444)


def filler(size):
    s = ""
    while len(s) < size:
        s += rng.choice(words) + " "
    return s[: size - 1] + "\n"


paths = []
for g in range(1, 101):
    for c in range(1, rng.randint(3, 8)):
        d = os.path.join(root, f"gruta{g:02d}", f"camara{c}")
        if rng.random() < 0.3:
            d = os.path.join(d, rng.choice(["nicho", "altar", "pozo", "grieta"]))
        for v in range(1, rng.randint(4, 12)):
            paths.append(os.path.join(d, f"vasija{v}.txt"))

rng.shuffle(paths)
target = paths.pop()
target_content = "Tu destino: " + FLAG + "\n"
assert len(target_content.encode()) == 42, len(target_content.encode())
write(target, target_content, "sacerdotisa")

for i, p in enumerate(paths):
    r = rng.random()
    if r < 0.06:      # señuelo: 42 bytes, dueño equivocado
        write(p, filler(42), rng.choice(owners))
    elif r < 0.12:    # señuelo: de la sacerdotisa, peso equivocado
        size = rng.choice([s for s in range(20, 90) if s != 42])
        write(p, filler(size), "sacerdotisa")
    else:
        size = rng.choice([s for s in range(10, 400) if s != 42])
        write(p, filler(size), rng.choice(owners))

for dirpath, _, _ in os.walk(root):
    os.chmod(dirpath, 0o555)

print(f"{len(paths) + 1} vasijas generadas")
