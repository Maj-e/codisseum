"""Genera el laberinto de los Aljibes de la Alcazaba (secur0 CTF).

Una sola ánfora cumple: tamaño 53 bytes Y propietario alcaide.
Señuelos: ánforas de 53 bytes de otros custodios, y ánforas del alcaide con otro tamaño.
"""
import os
import random
import sys

FLAG = "flag{4lj1b3s_d3_m4l4k4_ssh}"
root = sys.argv[1]
rng = random.Random(29001)

owners = ["navegante", "escriba", "centinela", "mercader", "alfarero", "root"]
words = "purpura garum aceite vino cedro sal ambar cobre plata arcilla cal estela".split()
TARGET_SIZE = 53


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
        d = os.path.join(root, f"galeria{g:02d}", f"boveda{c}")
        if rng.random() < 0.3:
            d = os.path.join(d, rng.choice(["hornacina", "arco", "pozo", "pasadizo"]))
        for v in range(1, rng.randint(4, 12)):
            paths.append(os.path.join(d, f"anfora{v}.txt"))

rng.shuffle(paths)
target = paths.pop()
target_content = "Sello oficial Alcaide:   " + FLAG + "\n"
assert len(target_content.encode()) == TARGET_SIZE, len(target_content.encode())
write(target, target_content, "alcaide")

for i, p in enumerate(paths):
    r = rng.random()
    if r < 0.06:      # señuelo: 53 bytes, custodio equivocado
        write(p, filler(TARGET_SIZE), rng.choice(owners))
    elif r < 0.12:    # señuelo: del alcaide, peso equivocado
        size = rng.choice([s for s in range(20, 95) if s != TARGET_SIZE])
        write(p, filler(size), "alcaide")
    else:
        size = rng.choice([s for s in range(10, 400) if s != TARGET_SIZE])
        write(p, filler(size), rng.choice(owners))

for dirpath, _, _ in os.walk(root):
    os.chmod(dirpath, 0o555)

print(f"{len(paths) + 1} anforas generadas")
