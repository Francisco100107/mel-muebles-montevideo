"""Publica la carpeta sitio/ en Vercel para mostrarle la propuesta al cliente.
La web sigue oculta para los buscadores (noindex) mientras sea una propuesta.
No necesita instalar nada.

  python publicar.py            publica (pide el token, no se guarda ni se ve)
  python publicar.py --simular  solo muestra qué subiría

El token se crea en https://vercel.com/account/settings/tokens
"""
import getpass
import hashlib
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PROYECTO = "mel-muebles-montevideo"
SITIO = Path(__file__).resolve().parent / "sitio"
API = "https://api.vercel.com"


def pedir(metodo, ruta, token, cuerpo=None, cabeceras=None):
    datos = cuerpo if isinstance(cuerpo, bytes) or cuerpo is None else json.dumps(cuerpo).encode()
    tipo = "application/octet-stream" if isinstance(cuerpo, bytes) else "application/json"
    for intento in range(4):
        r = urllib.request.Request(API + ruta, data=datos, method=metodo, headers={
            "Authorization": f"Bearer {token}", "Content-Type": tipo, "User-Agent": "publicar.py", **(cabeceras or {})})
        try:
            with urllib.request.urlopen(r, timeout=120) as resp:
                return json.loads(resp.read() or b"{}")
        except urllib.error.HTTPError as err:
            if err.code in (429, 500, 502, 503) and intento < 3:
                time.sleep(3 * (intento + 1))
                continue
            try:
                msj = json.loads(err.read())["error"]["message"]
            except Exception:
                msj = str(err)
            raise SystemExit(f"Vercel respondió {err.code}: {msj}")
        except (urllib.error.URLError, TimeoutError):
            if intento == 3:
                raise SystemExit("No hay conexión con Vercel. Probá de nuevo.")
            time.sleep(3 * (intento + 1))


def main():
    archivos = []
    for f in sorted(SITIO.rglob("*")):
        if f.is_file() and not any(p.startswith(".") for p in f.relative_to(SITIO).parts):
            b = f.read_bytes()
            archivos.append((f.relative_to(SITIO).as_posix(), b, hashlib.sha1(b).hexdigest()))
    peso = sum(len(b) for _, b, _ in archivos)
    print(f"{len(archivos)} archivos, {peso / 1e6:.1f} MB, proyecto {PROYECTO}")
    if "--simular" in sys.argv:
        return

    token = getpass.getpass("Pegá el token de Vercel y presioná Enter (no se ve al pegarlo): ").strip()
    if not token:
        raise SystemExit("No se ingresó ningún token.")
    usuario = pedir("GET", "/v2/user", token)["user"]
    equipo = usuario.get("defaultTeamId")
    q = "?" + urllib.parse.urlencode({"teamId": equipo}) if equipo else ""
    print(f"Cuenta: {usuario.get('username')}")

    hechos = 0

    def subir(a):
        _, b, sha = a
        pedir("POST", "/v2/files" + q, token, b, {"x-vercel-digest": sha, "Content-Length": str(len(b))})

    with ThreadPoolExecutor(6) as grupo:
        for _ in grupo.map(subir, archivos):
            hechos += 1
            print(f"\rSubiendo {hechos}/{len(archivos)}", end="", flush=True)
    print()

    extra = ("&" if q else "?") + "skipAutoDetectionConfirmation=1"
    d = pedir("POST", "/v13/deployments" + q + extra, token, {
        "name": PROYECTO, "target": "production",
        "files": [{"file": n, "sha": s, "size": len(b)} for n, b, s in archivos],
        "projectSettings": {"framework": None, "buildCommand": None, "installCommand": None, "outputDirectory": None}})
    print("Publicando", end="", flush=True)
    fin = time.time() + 300
    while time.time() < fin:
        d = pedir("GET", f"/v13/deployments/{d['id']}{q}", token)
        if d["readyState"] in ("ERROR", "CANCELED"):
            raise SystemExit(f"\nLa publicación terminó en {d['readyState']}: {d.get('errorMessage', '')}")
        if d["readyState"] == "READY" and d.get("aliasAssigned"):
            alias = sorted(d.get("alias") or [d["url"]], key=len)
            print("\nListo: https://" + alias[0])
            return
        print(".", end="", flush=True)
        time.sleep(2)
    raise SystemExit("\nTardó más de lo esperado. Revisá el estado en vercel.com.")


if __name__ == "__main__":
    main()
