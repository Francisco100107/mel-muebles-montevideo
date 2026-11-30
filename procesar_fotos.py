"""
Prepara las fotos reales del Instagram para la web.

Qué hace: endereza (EXIF), pasa a sRGB, recorta, corrige suavemente luz y
temperatura de color, agrega nitidez y exporta WebP en varios anchos.
Qué NO hace: no borra, agrega ni redibuja nada de los muebles.

Uso:  python procesar_fotos.py            (procesa todo)
      python procesar_fotos.py living-1   (solo las que se nombren)
"""
import io, json, pathlib, sys
import numpy as np
from PIL import Image, ImageCms, ImageFilter, ImageOps

BASE = pathlib.Path(__file__).parent
ORIG, OUT = BASE / "fotos-originales", BASE / "sitio" / "img"
OUT.mkdir(parents=True, exist_ok=True)
ANCHOS = (480, 900, 1500, 2200)
SRGB = ImageCms.createProfile("sRGB")

# nombre: (archivo, recorte (izq, arriba, der, abajo) en fracciones, ajustes)
# ajustes: luz = gamma (<1 aclara) · temp = calidez (-/+) · esc = agrandado
F = {
    # Portada
    "portada":          ("DaEPfl0jgXb_01", (0, .415, .85, .885), {}),
    "portada-vertical": ("DaEPfl0jgXb_01", (.1, 0, .84, 1), {}),
    "detalle":          ("DZqvSkVDM0G_03", (0, .3, 1, .86), dict(temp=-.02)),
    # Mueble de TV con biblioteca
    "living-1": ("DZqvSkVDM0G_01", None, dict(temp=-.02)),
    "living-2": ("DZqvSkVDM0G_02", None, dict(temp=-.02)),
    "living-3": ("DZqvSkVDM0G_03", None, dict(temp=-.02)),
    # Placard ranurado
    "ranurado-1": ("DaEPfl0jgXb_01", (0, 0, .86, 1), {}),
    "ranurado-2": ("DaEPfl0jgXb_09", (0, 0, .78, 1), {}),
    "ranurado-3": ("DaEPfl0jgXb_07", (0, 0, .91, 1), {}),
    "ranurado-4": ("DaEPfl0jgXb_05", (0, 0, .5, 1), {}),
    "ranurado-5": ("DaEPfl0jgXb_08", (0, 0, .83, 1), {}),
    "ranurado-6": ("DaEPfl0jgXb_06", (0, .25, .94, 1), {}),
    # Cocina con estantes iluminados
    "cocina-luz-1": ("DbNtSIRjoH6_05", None, {}),
    "cocina-luz-2": ("DbNtSIRjoH6_03", None, {}),
    "cocina-luz-3": ("DbNtSIRjoH6_08", (0, 0, .86, 1), {}),
    "cocina-luz-4": ("DbNtSIRjoH6_01", None, {}),
    "cocina-luz-5": ("DbNtSIRjoH6_04", None, {}),
    "cocina-luz-6": ("DbNtSIRjoH6_06", (.0, .1, 1, 1), {}),
    # Cocina tono madera y azulejo
    "cocina-azulejo-1": ("DXaaqPGjFMJ_01", None, dict(esc=1.7)),
    "cocina-azulejo-2": ("DXaaqPGjFMJ_02", None, dict(esc=1.7)),
    "cocina-azulejo-3": ("DXaaqPGjFMJ_04", None, dict(esc=1.7)),
    "cocina-azulejo-4": ("DXaaqPGjFMJ_05", None, dict(esc=1.7)),
    "cocina-azulejo-5": ("DXaaqPGjFMJ_06", None, dict(esc=1.7)),
    # Barra curva
    "barra-1": ("DXaaqPGjFMJ_09", (.12, .05, 1, 1), dict(esc=2)),
    "barra-2": ("DXaaqPGjFMJ_08", None, dict(esc=2)),
    "barra-3": ("DXaaqPGjFMJ_10", None, dict(esc=2)),
    # Placard corredizo con espejo
    "espejo-1": ("DbyNbX6Dnp5_01", None, {}),
    "espejo-2": ("DbyNbX6Dnp5_10", None, {}),
    "espejo-3": ("DbyNbX6Dnp5_05", (0, 0, 1, 1), {}),
    "espejo-4": ("DbyNbX6Dnp5_09", None, {}),
    "espejo-5": ("DbyNbX6Dnp5_03", None, {}),
    # Placard con cajonera central
    "cajonera-1": ("DWMFjIgjjS0_01", None, dict(temp=-.015)),
    "cajonera-2": ("DWMFjIgjjS0_03", None, dict(temp=-.015)),
    "cajonera-3": ("DWMFjIgjjS0_06", None, dict(temp=-.015)),
    "cajonera-4": ("DWMFjIgjjS0_02", None, {}),
    "cajonera-5": ("DWMFjIgjjS0_08", None, dict(temp=-.015)),
    # Placard de frentes lisos
    "liso-1": ("DXNoMSfDPsQ_05", None, {}),
    "liso-2": ("DXNoMSfDPsQ_04", None, {}),
    "liso-3": ("DXNoMSfDPsQ_03", None, {}),
    "liso-4": ("DXNoMSfDPsQ_02", None, {}),
    # Placard en esquina
    "esquina-1": ("DZSYK0sjk3F_01", (0, 0, .97, .97), {}),
    "esquina-2": ("DZSYK0sjk3F_04", None, {}),
    "esquina-3": ("DZSYK0sjk3F_03", None, {}),
    "esquina-4": ("DZSYK0sjk3F_06", None, {}),
    # Vanitory suspendido
    "vanitory-1": ("DaEO63XjiaI_01", None, {}),
    "vanitory-2": ("DaEO63XjiaI_05", (0, 0, 1, 1), {}),
    "vanitory-3": ("DaEO63XjiaI_03", (0, 0, 1, .95), {}),
    "vanitory-4": ("DaEO63XjiaI_02", None, {}),
    # Columna de baño
    "columna-1": ("DaEO63XjiaI_09", None, {}),
    "columna-2": ("DaEO63XjiaI_08", (0, 0, .97, 1), {}),
    "columna-3": ("DaEO63XjiaI_07", (.1, .05, 1, 1), {}),
    # Local comercial
    "local-1": ("DeC90VRlOhR_01", None, {}),
    "local-2": ("DeC90VRlOhR_04", None, {}),
    "local-3": ("DeC90VRlOhR_02", None, {}),
    "local-4": ("DeC90VRlOhR_03", None, {}),
    # Salón de belleza
    "salon-1": ("DXLDMgqjK3v_03", None, {}),
    "salon-2": ("DXLDMgqjK3v_01", None, {}),
    "salon-3": ("DXLDMgqjK3v_02", None, {}),
    "salon-4": ("DXLACHUjEbx_01", None, {}),
}


def abrir(nombre):
    im = Image.open(ORIG / f"{nombre}.jpg")
    icc = im.info.get("icc_profile")
    im = ImageOps.exif_transpose(im).convert("RGB")
    if icc:
        try:
            im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), SRGB, outputMode="RGB")
        except ImageCms.PyCMSError:
            pass
    return im


def mejorar(im, luz=None, temp=0.0, esc=1.0):
    if esc != 1:
        im = im.resize((round(im.width * esc), round(im.height * esc)), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    y = a @ np.array([.2126, .7152, .0722], np.float32)
    lo, hi = np.percentile(y, (.4, 99.4))
    lo, hi = min(lo, .06), max(hi, .88)                     # niveles, con tope
    a = np.clip((a - lo) / (hi - lo), 0, 1)
    if luz is None:                                          # aclara solo lo oscuro
        med = float(np.median(np.clip((y - lo) / (hi - lo), 0, 1)))
        luz = float(np.clip(1 - (.5 - med) * .55, .8, 1.02))
    a = a ** luz
    if temp:
        a *= np.array([1 + temp, 1, 1 - temp], np.float32)
    a = np.clip(a, 0, 1)
    a = a + (a - .5) * .05 * (1 - np.abs(2 * a - 1))         # contraste medio suave
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
    return im


def procesar(nombre):
    arch, rec, aj = F[nombre]
    im = abrir(arch)
    if rec:
        w, h = im.size
        im = im.crop((round(rec[0]*w), round(rec[1]*h), round(rec[2]*w), round(rec[3]*h)))
    im = mejorar(im, **aj)
    anchos = [a for a in ANCHOS if a < im.width * .95]
    if not anchos or (im.width < 2200 and im.width > anchos[-1] * 1.1):
        anchos.append(im.width)
    for a in anchos:
        r = im.resize((a, round(im.height * a / im.width)), Image.LANCZOS) if a != im.width else im
        r = r.filter(ImageFilter.UnsharpMask(radius=.9, percent=55 if aj.get("esc", 1) == 1 else 90, threshold=2))
        r.save(OUT / f"{nombre}-{a}.webp", quality=80 if a < 1500 else 78, method=6)
    return {"w": im.width, "h": im.height, "anchos": anchos}


if __name__ == "__main__":
    m = BASE / "contenido" / "fotos-medidas.json"
    med = json.loads(m.read_text("utf8")) if m.exists() else {}
    for n in (sys.argv[1:] or F):
        for viejo in OUT.glob(f"{n}-*.webp"):
            if viejo.stem[len(n)+1:].isdigit(): viejo.unlink()
        med[n] = procesar(n)
        print(n, med[n], flush=True)
    m.write_text(json.dumps(med, indent=1), "utf8")
    # imagen para compartir en redes
    p = abrir("DaEPfl0jgXb_01"); w, h = p.size; w2 = round(w*.85)
    p = mejorar(p.crop((0, round(h*.43), w2, round(h*.43 + w2*630/1200)))).resize((1200, 630), Image.LANCZOS)
    p.save(OUT / "compartir.jpg", quality=84)
    # icono: logo real del perfil, sin cambios de color
    lg = Image.open(ORIG / "logo-instagram.jpg").convert("RGB")
    lg.resize((180, 180), Image.LANCZOS).save(OUT / "icono-180.png")
    lg.resize((64, 64), Image.LANCZOS).save(OUT / "icono-64.png")
