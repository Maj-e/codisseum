"""Configura CTFd (asistente /setup) e importa/actualiza retos y páginas.

Idempotente: un reto que ya existe (mismo nombre) se actualiza en sitio, así que
las resoluciones de los jugadores se conservan. Lee challenges/*/*/challenge.yml
(formato compatible con ctfcli) y pages/*.md.
"""
import os
import re
import sys
import time
from pathlib import Path

import requests
import yaml

ROOT = Path(__file__).resolve().parent.parent
URL = os.environ.get("CTFD_URL", "http://localhost:8000").rstrip("/")
ENV = os.environ


def die(msg):
    print(f"✗ {msg}", file=sys.stderr)
    sys.exit(1)


def wait_up(s):
    for _ in range(90):
        try:
            if s.get(URL + "/healthcheck", timeout=3).ok:
                return
        except requests.RequestException:
            pass
        time.sleep(2)
    die(f"CTFd no responde en {URL}")


def form_nonce(html):
    m = re.search(r'name="nonce"[^>]*value="([^"]+)"', html) or re.search(r'value="([^"]+)"[^>]*name="nonce"', html)
    return m.group(1) if m else None


def setup_or_login(s):
    r = s.get(URL + "/setup")
    if r.url.rstrip("/").endswith("/setup") and "ctf_name" in r.text:
        print("→ Primera ejecución: asistente de configuración")
        data = {
            "ctf_name": ENV.get("CTF_NAME", "secur0 CTF"),
            "ctf_description": ENV.get("CTF_DESCRIPTION", ""),
            "user_mode": "users",  # individual: sin equipos
            "challenge_visibility": "private",
            "account_visibility": "public",
            "score_visibility": "public",
            "registration_visibility": "public",
            "verify_emails": "false",
            "name": ENV["ADMIN_NAME"],
            "email": ENV["ADMIN_EMAIL"],
            "password": ENV["ADMIN_PASSWORD"],
            "ctf_theme": "core",
            "theme_color": "",
            "start": "",
            "end": "",
            "nonce": form_nonce(r.text),
            "_submit": "Finish",
        }
        r = s.post(URL + "/setup", data=data)
        if r.url.rstrip("/").endswith("/setup"):
            die("el /setup de CTFd ha fallado (revisa ./deploy.sh logs)")
    s.cookies.clear()
    r = s.get(URL + "/login")
    r = s.post(URL + "/login", data={"name": ENV["ADMIN_NAME"], "password": ENV["ADMIN_PASSWORD"],
                                     "nonce": form_nonce(r.text), "_submit": "Submit"})
    r = s.get(URL + "/admin/challenges")
    m = re.search(r'csrfNonce[\'"]?\s*:\s*"([^"]+)"', r.text)
    if not r.url.endswith("/admin/challenges") or not m:
        die("login de admin fallido (¿has cambiado ADMIN_PASSWORD después del primer despliegue?)")
    # Token API de corta duración: con Authorization CTFd no exige CSRF.
    r = s.post(URL + "/api/v1/tokens", headers={"CSRF-Token": m.group(1)},
               json={"description": "deploy.sh", "expiration": time.strftime("%Y-%m-%d", time.gmtime(time.time() + 86400))})
    if not r.ok:
        die(f"no se pudo crear el token API: {r.status_code} {r.text[:200]}")
    s.cookies.clear()
    s.headers["Authorization"] = "Token " + r.json()["data"]["value"]
    s.headers["Content-Type"] = "application/json"  # CTFd sólo acepta el token con JSON (o subida de ficheros)


def ensure_user_mode(s):
    """Fuerza el modo individual también en despliegues creados antes en modo equipos."""
    cfg = api(s, "GET", "/configs/user_mode") or {}
    if cfg.get("value") != "users":
        api(s, "PATCH", "/configs", json={"user_mode": "users"})
        print("→ Modo de juego cambiado a individual (users).")
        print("  ⚠ Si ya había equipos o resoluciones de prueba, haz ./deploy.sh reset y vuelve a desplegar.")


def api(s, method, path, **kw):
    r = s.request(method, URL + "/api/v1" + path, **kw)
    if not r.ok:
        die(f"{method} {path} -> {r.status_code} {r.text[:300]}")
    return r.json().get("data") if r.content else None


def render(text):
    return re.sub(r"\{\{(\w+)\}\}", lambda m: ENV.get(m.group(1), m.group(0)), text or "")


def sync_challenge(s, spec, folder, existing):
    body = {
        "name": spec["name"],
        "category": spec.get("category", "Misc"),
        "description": render(spec.get("description", "")),
        "connection_info": render(spec.get("connection_info")) or None,
        "value": spec.get("value", 100),
        "type": spec.get("type", "standard"),
        "state": spec.get("state", "visible"),
    }
    if spec["name"] in existing:
        cid = existing[spec["name"]]
        body.pop("type")
        api(s, "PATCH", f"/challenges/{cid}", json=body)
        for kind in ("flags", "hints", "tags", "files"):
            for item in api(s, "GET", f"/challenges/{cid}/{kind}") or []:
                api(s, "DELETE", f"/{kind}/{item['id']}")
        verb = "actualizado"
    else:
        cid = api(s, "POST", "/challenges", json=body)["id"]
        existing[spec["name"]] = cid
        verb = "creado"

    for f in spec.get("flags", []):
        f = {"content": f} if isinstance(f, str) else f
        api(s, "POST", "/flags", json={"challenge": cid, "content": f["content"],
                                       "type": f.get("type", "static"), "data": f.get("data", "")})
    for h in spec.get("hints", []):
        h = {"content": h, "cost": 0} if isinstance(h, str) else h
        api(s, "POST", "/hints", json={"challenge": cid, "content": h["content"], "cost": h.get("cost", 0)})
    for t in spec.get("tags", []):
        api(s, "POST", "/tags", json={"challenge": cid, "value": t})
    for rel in spec.get("files", []):
        p = folder / rel
        if not p.exists():
            print(f"  ⚠ falta {p.relative_to(ROOT)} (el reto se sube sin ese fichero)")
            continue
        with open(p, "rb") as fh:
            api(s, "POST", "/files", files={"file": (p.name, fh)}, data={"challenge": cid, "type": "challenge"},
                headers={"Content-Type": None})  # que requests ponga el multipart
    print(f"  ✓ [{spec.get('state', 'visible'):7}] {spec['name']} ({verb})")
    return cid


def sync_pages(s):
    pages = {p["route"]: p["id"] for p in api(s, "GET", "/pages") or []}
    for md in sorted((ROOT / "pages").glob("*.md")):
        text = render(md.read_text())
        title = text.splitlines()[0].lstrip("# ").strip()
        body = {"title": title, "route": md.stem, "content": text, "format": "markdown",
                "draft": False, "hidden": False, "auth_required": False}
        if md.stem in pages:
            api(s, "PATCH", f"/pages/{pages[md.stem]}", json=body)
        else:
            api(s, "POST", "/pages", json=body)
        print(f"  ✓ página /{md.stem}")


def main():
    s = requests.Session()
    wait_up(s)
    setup_or_login(s)
    ensure_user_mode(s)

    existing = {c["name"]: c["id"] for c in api(s, "GET", "/challenges?view=admin") or []}
    specs = []
    print("→ Retos")
    for yml in sorted(ROOT.glob("challenges/*/*/challenge.yml")):
        spec = yaml.safe_load(yml.read_text())
        specs.append(spec)
        sync_challenge(s, spec, yml.parent, existing)

    for spec in specs:  # prerrequisitos, cuando ya existen todos
        req = [existing[n] for n in spec.get("requirements", []) if n in existing]
        api(s, "PATCH", f"/challenges/{existing[spec['name']]}",
            json={"requirements": {"prerequisites": req, "anonymize": False} if req else {}})

    print("→ Páginas")
    sync_pages(s)
    print(f"✓ Listo: {len(specs)} retos")


if __name__ == "__main__":
    main()
