"""Arma la web de Mel Muebles en sitio/ a partir de contenido/*.json.   Uso: python generar.py"""
import json, pathlib
from html import escape as e
from urllib.parse import quote

BASE = pathlib.Path(__file__).parent
SITIO = BASE / "sitio"
leer = lambda n: json.loads((BASE / "contenido" / n).read_text("utf8"))
N, D, PREG, MED = leer("negocio.json"), leer("muebles.json"), leer("preguntas.json"), leer("fotos-medidas.json")
MU = {m["slug"]: m for m in D["muebles"]}
CAT = {c["id"]: c for c in D["categorias"]}
ALT = {f: a for m in D["muebles"] for f, a in m["fotos"]}
TIPO = {"placares": "Placard", "cocinas": "Cocina o bajo mesada", "living": "Mueble de living", "banos": "Mueble de baño", "locales": "Equipamiento para local"}
TIPOS = ["Placard", "Cocina o bajo mesada", "Mueble de baño", "Mueble de living", "Escritorio", "Tocador", "Organizador", "Equipamiento para local", "Otro"]
wa = lambda t: f"https://wa.me/{N['whatsapp']}?text={quote(t)}"
WA_GRAL = wa("Hola Mel Muebles, vi su web y me gustaría saber más sobre los muebles a medida.")
IG = f"https://www.instagram.com/{N['instagram']}/"

LOGO = """<svg viewBox="0 0 200 200" role="img" aria-label="Mel Muebles, trabajos a medida" font-family="Montserrat, sans-serif" text-anchor="middle">
<circle cx="100" cy="100" r="100" fill="#c6c6c6"/>
<g fill="none" stroke="#fff"><ellipse cx="100" cy="100" rx="93" ry="94" stroke-width="1.5"/><ellipse cx="101" cy="99" rx="94" ry="91.5" stroke-width="1.3" transform="rotate(28 100 100)"/><ellipse cx="99.2" cy="101" rx="91.5" ry="94" stroke-width="1.8" transform="rotate(-16 100 100)"/><ellipse cx="100.5" cy="100.3" rx="95" ry="92.6" stroke-width=".8" transform="rotate(64 100 100)"/></g>
<g fill="#111" font-size="21.5" font-weight="600" letter-spacing="2.6"><text x="101" y="62">MEL</text><text x="101" y="92">MUEBLES</text></g>
<path d="M41 111h119" stroke="#111" stroke-width="2.2" stroke-dasharray=".1 4" stroke-linecap="round"/>
<g fill="#fff" font-size="14" font-weight="400" letter-spacing="1.6"><text x="101" y="142">TRABAJOS</text><text x="101" y="161">A MEDIDA</text></g></svg>"""
IG_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.4" cy="6.6" r=".9" fill="currentColor" stroke="none"/></svg>'
WA_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M12 2a9.9 9.9 0 0 0-8.5 15L2 22l5.2-1.4A9.9 9.9 0 1 0 12 2Zm0 1.8a8.1 8.1 0 1 1-4.3 15l-.3-.2-3 .8.8-2.9-.2-.3A8.1 8.1 0 0 1 12 3.800Zm-3.500 4.200c-.2 0-.5.100-.7.400-.3.300-.9.900-.9 2.100s.9 2.400 1 2.600c.1.200 1.800 2.800 4.400 3.800 2.200.900 2.600.700 3.100.600.500 0 1.500-.600 1.700-1.200.2-.600.2-1.100.1-1.200l-.5-.3-1.700-.8c-.2-.1-.4-.1-.6.1l-.8 1c-.1.200-.3.200-.5.100-.3-.1-1.100-.4-2-1.200-.8-.7-1.300-1.500-1.400-1.800-.1-.2 0-.4.1-.5l.4-.5.3-.4v-.4l-.8-1.900c-.2-.5-.4-.5-.6-.5h-.6Z"/></svg>'


def img(n, pre, sizes, alt=None, ansioso=False, pos=None):
    m = MED[n]
    src = [f"{pre}img/{n}-{a}.webp {a}w" for a in m["anchos"]]
    medio = m["anchos"][min(1, len(m["anchos"]) - 1)]
    carga = 'fetchpriority="high"' if ansioso else 'loading="lazy"'
    st = f' style="object-position:{pos}"' if pos else ""
    return (f'<img src="{pre}img/{n}-{medio}.webp" srcset="{", ".join(src)}" sizes="{sizes}" width="{m["w"]}" height="{m["h"]}" '
            f'alt="{e(ALT.get(n, "") if alt is None else alt)}" {carga} decoding="async"{st}>')


def grande(n, pre):
    a = [x for x in MED[n]["anchos"] if x <= 1700]
    return f"{pre}img/{n}-{a[-1]}.webp"


def boton_foto(n, pre, sizes, ansioso=False):
    return f'<button class="foto" type="button" data-grande="{grande(n, pre)}" aria-label="Ampliar: {e(ALT[n])}">{img(n, pre, sizes, ansioso=ansioso)}</button>'


def pieza(slug, pre, sizes, foto=None, pos=None, h="h3", estilo="", nota=True, ansioso=False):
    m = MU[slug]; f = foto or m["fotos"][0][0]
    return (f'<a class="pieza ver" href="{pre}muebles/{slug}.html"><div class="pieza__foto"{estilo}>{img(f, pre, sizes, pos=pos, ansioso=ansioso)}</div>'
            f'<div class="pieza__pie"><div class="cota" aria-hidden="true"></div><{h} class="t-s">{e(m["nombre"])}</{h}>'
            + (f'<p class="nota">{e(m["bajada"])}</p>' if nota else "") + "</div></a>")


def pagina(ruta, titulo, desc, cuerpo, actual="", clase="interior", extra="", preload=""):
    pre = "../" * ruta.count("/")
    nav = "".join(f'<a href="{pre}{h}"{" aria-current=page" if k == actual else ""}>{t}</a>' for k, h, t in
                  [("muebles", "muebles.html", "Muebles"), ("proyectos", "proyectos.html", "Proyectos"), ("nosotros", "nosotros.html", "Nosotros"), ("presupuesto", "presupuesto.html", "Presupuesto"), ("contacto", "presupuesto.html#contacto", "Contacto")])
    dom = N["dominio"].rstrip("/")
    abs_ = lambda p: f"{dom}/{p}" if dom else f"{pre}{p}"
    meta = f'<link rel="canonical" href="{dom}/{"" if ruta == "index.html" else ruta}">' if dom else ""
    robots = '<meta name="robots" content="noindex">' if N["es_propuesta"] or ruta == "404.html" else ""
    html = f"""<!doctype html>
<html lang="es-UY">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(titulo)}</title>
<meta name="description" content="{e(desc)}">
{robots}{meta}
<meta property="og:type" content="website"><meta property="og:locale" content="es_UY"><meta property="og:site_name" content="{N['nombre']}">
<meta property="og:title" content="{e(titulo)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{abs_('img/compartir.jpg')}">
<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#f8f3ea">
<link rel="icon" href="{pre}img/icono-64.png"><link rel="apple-touch-icon" href="{pre}img/icono-180.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600&amp;family=Tenor+Sans&amp;display=swap">
<link rel="stylesheet" href="{pre}css/estilos.css">
{preload}<script>document.documentElement.classList.add('js')</script>
{extra}
</head>
<body class="{clase}">
<a class="saltar" href="#contenido">Ir al contenido</a>
<header class="cab{'' if clase == 'inicio' else ' cab--fija'}">
<a class="cab__logo" href="{pre}index.html" aria-label="Mel Muebles, inicio">{LOGO}</a>
<button class="cab__menu" type="button" aria-expanded="false" aria-controls="nav">Menú</button>
<nav class="cab__nav" id="nav" aria-label="Principal">{nav}</nav>
</header>
<main id="contenido">
{cuerpo}
</main>
<footer class="pie caja">
<div class="pie__grilla">
<div class="pie__logo">{LOGO}</div>
<ul><li><a href="{pre}muebles.html">Muebles</a></li><li><a href="{pre}proyectos.html">Proyectos</a></li><li><a href="{pre}nosotros.html">Nosotros</a></li><li><a href="{pre}nosotros.html#preguntas">Preguntas frecuentes</a></li><li><a href="{pre}presupuesto.html">Presupuesto</a></li></ul>
<ul><li><a href="{WA_GRAL}" target="_blank" rel="noopener">WhatsApp {N['whatsapp_visible']}</a></li><li><a href="{IG}" target="_blank" rel="noopener">Instagram @{N['instagram']}</a></li><li>{N['ciudad']}, Uruguay</li></ul>
</div>
<p class="pie__fin"><span>Mel Muebles. Trabajos a medida.</span><span>Presupuestos sin cargo. Se puede pagar con Mercado Pago.</span></p>
</footer>
<div class="flota{' flota--oculta' if clase == 'inicio' else ''}"><a href="{IG}" target="_blank" rel="noopener" aria-label="Ver Mel Muebles en Instagram">{IG_SVG}</a><a href="{WA_GRAL}" target="_blank" rel="noopener" aria-label="Consultar por WhatsApp">{WA_SVG}</a></div>
<dialog class="visor" aria-label="Fotos ampliadas"><div class="visor__img"><img alt=""></div><div class="visor__pie"><p aria-live="polite"></p><div><button type="button" data-v="ant">Anterior</button><button type="button" data-v="sig">Siguiente</button><button type="button" data-v="cerrar">Cerrar</button></div></div></dialog>
<script src="{pre}js/sitio.js" defer></script>
</body>
</html>"""
    f = SITIO / ruta; f.parent.mkdir(exist_ok=True, parents=True); f.write_text(html, "utf8")


ld = lambda o: f'<script type="application/ld+json">{json.dumps(o, ensure_ascii=False)}</script>'
NEG = {"@context": "https://schema.org", "@type": "FurnitureStore", "name": N["nombre"], "slogan": N["lema"], "telephone": "+" + N["whatsapp"],
       "address": {"@type": "PostalAddress", "addressLocality": N["ciudad"], "addressCountry": "UY"}, "sameAs": [IG]}
if N["dominio"]: NEG |= {"url": N["dominio"], "image": N["dominio"].rstrip("/") + "/img/compartir.jpg"}

# ---------- inicio
srcset = lambda n: ", ".join(f"img/{n}-{a}.webp {a}w" for a in MED[n]["anchos"])
alt_portada = "Placard a medida con frentes blancos ranurados, tiradores circulares naranjas y cajones en tono madera"
dest = [("d1", "mueble-de-tv-con-biblioteca", "living-1", "(max-width:760px) 100vw, 58vw", "50% 78%"),
        ("d2", "vanitory-suspendido", "vanitory-1", "(max-width:760px) 80vw, 33vw", "40% 70%"),
        ("d3", "cocina-con-estantes-iluminados", "cocina-luz-3", "(max-width:760px) 80vw, 33vw", None),
        ("d4", "mesas-y-tarima-para-salon", "salon-3", "(max-width:760px) 100vw, 50vw", "50% 70%"),
        ("d5", "exhibidores-para-local", "local-1", "100vw", "50% 45%")]
portadas_cat = {"placares": "espejo-1", "cocinas": "cocina-luz-2", "living": "living-2", "banos": "vanitory-3", "locales": "salon-1"}
tira = [(p["nombre"], p["mueble"], f) for p, f in zip(D["proyectos"], ["ranurado-2", "living-3", None, "cocina-luz-1", "salon-4", "columna-3", "espejo-2", "barra-3", "cajonera-3", "esquina-2", None]) if f]
cuenta = {c: sum(m["cat"] == c for m in D["muebles"]) for c in CAT}
pagina("index.html", "Mel Muebles | Muebles a medida en Montevideo",
       "Placares, cocinas, muebles de baño, living y equipamiento para locales, hechos a medida en Montevideo. Presupuestos sin cargo por WhatsApp.", f"""
<section class="portada" aria-label="Portada">
<div class="portada__foto"><picture><source media="(max-aspect-ratio: 1/1)" srcset="{srcset('portada-vertical')}" sizes="100vw"><img src="img/portada-1500.webp" srcset="{srcset('portada')}" sizes="100vw" width="{MED['portada']['w']}" height="{MED['portada']['h']}" alt="{alt_portada}" fetchpriority="high"></picture></div>
<div class="portada__texto"><h1 class="t-xl">Muebles a medida</h1><p>Carpintería en Montevideo.</p><a class="boton boton--claro" href="muebles.html">Explorar los muebles</a></div>
<div class="portada__velo"></div>
</section>
<div class="tras">
<section class="presenta caja">
<h2 class="t-l">Placares, cocinas, baños y locales, pensados para el lugar donde van a estar.</h2>
<div><p>Mel Muebles hace trabajos de carpintería a medida. Contás qué necesitás y las medidas del lugar, y te arman el presupuesto sin cargo.</p><a class="enlace" href="nosotros.html">Cómo trabajamos</a></div>
</section>
<section class="caja" aria-label="Muebles destacados"><div class="destacados">
{"".join(f'<div class="{c}">{pieza(s, "", z, f, p, "h2")}</div>' for c, s, f, z, p in dest)}
</div></section>
<section class="indice caja" aria-label="Categorías">
<ul class="indice__lista">{"".join(f'<li><a href="muebles.html#{c}">{e(CAT[c]["nombre"])} <small>{cuenta[c]} {"trabajo" if cuenta[c] == 1 else "trabajos"}</small></a></li>' for c in CAT)}</ul>
<div class="indice__foto" aria-hidden="true">{"".join(img(portadas_cat[c], "", "33vw", alt="").replace("<img ", f'<img class="{"on" if i == 0 else ""}" ') for i, c in enumerate(CAT))}</div>
<p class="indice__tambien nota">También {", ".join(t.lower() for t in D["tambien"][:-1])} y {D["tambien"][-1].lower()}. <a class="enlace" href="presupuesto.html">Pedí el tuyo</a></p>
</section>
<section class="tira" aria-labelledby="tira-t">
<div class="tira__cab caja"><h2 class="t-l" id="tira-t">Proyectos realizados</h2><a class="enlace" href="proyectos.html">Ver todos los proyectos</a></div>
<div class="tira__pista" tabindex="0" role="region" aria-label="Galería de proyectos, desplazable">
{"".join(f'<a href="muebles/{s}.html">{img(f, "", "(max-width:760px) 70vw, 34vw")}<span>{e(n)}</span></a>' for n, s, f in tira)}
</div></section>
<section class="sangre">{img("detalle", "", "100vw", alt="Detalle de la veta en la tapa de un mueble de living")}
<div class="sangre__texto"><h2 class="t-l">El presupuesto es sin cargo.</h2><p>Mandá las medidas aproximadas y la terminación que te gusta. Si tenés una foto del lugar, mejor.</p>
<div class="acciones"><a class="boton" href="presupuesto.html">Pedir presupuesto</a><a class="boton boton--linea" href="{WA_GRAL}" target="_blank" rel="noopener">WhatsApp</a><a class="boton boton--linea" href="{IG}" target="_blank" rel="noopener">Instagram</a></div></div></section>
</div>""", clase="inicio", extra=ld(NEG),
       preload=f'<link rel="preload" as="image" type="image/webp" imagesrcset="{srcset("portada")}" imagesizes="100vw" media="(min-aspect-ratio: 1/1)">\n')

# ---------- catálogo
GR = {  # (columnas, proporción, desde, posición)
    "placares": [(7, "7/8", "", None), (5, "5/8", "", "40% 50%"), (4, "3/4", "", None), (4, "3/4", "", None), (4, "3/4", "", None)],
    "cocinas": [(4, "4/5.5", "", None), (8, "8/5.5", "", None), (7, "1.45", "6 / 13", None)],
    "living": [(9, "4/3", "", "50% 72%")],
    "banos": [(7, "7/7.4", "", None), (5, "5/7.4", "", "65% 50%")],
    "locales": [(12, "16/8.8", "", "50% 45%"), (5, "4/5", "", None), (6, "4/5", "7 / 13", "50% 60%")],
}
ALTO = {("placares", 7): ";--h:54vw", ("placares", 5): ";--h:54vw", ("cocinas", 4): ";--h:42vw", ("cocinas", 8): ";--h:42vw", ("banos", 7): ";--h:54vw", ("banos", 5): ";--h:54vw"}  # misma altura por fila
secciones, primera = "", True
for c in CAT.values():
    ms = [m for m in D["muebles"] if m["cat"] == c["id"]]
    li = ""
    for m, (col, ar, desde, pos) in zip(ms, GR[c["id"]], strict=True):
        gc = desde or f"span {col}"
        li += (f'<li style="grid-column:{gc}"{" class=solo" if (c["id"], col) in {("cocinas", 8), ("cocinas", 7), ("banos", 5)} else ""}>'
               + pieza(m["slug"], "", f"(max-width:760px) {'100vw' if m is ms[0] else '50vw'}, {round(col/12*95)}vw", pos=pos, estilo=f' style="aspect-ratio:{ar}{ALTO.get((c["id"], col), "")}"', ansioso=primera and m in ms[:2]) + "</li>")
    secciones += f'<section class="cat" id="{c["id"]}" aria-labelledby="t-{c["id"]}"><div class="cat__cab"><h2 class="t-l" id="t-{c["id"]}">{c["nombre"]}</h2><p class="nota">{e(c["texto"])}</p></div><ul class="cat__grilla">{li}</ul></section>'
    primera = False
pagina("muebles.html", "Muebles a medida: catálogo | Mel Muebles Montevideo",
       "Placares, cocinas, muebles de baño, living y locales hechos por Mel Muebles. Elegí uno como punto de partida y consultá por WhatsApp.", f"""
<div class="caja">
<div class="titulo"><h1 class="t-xl">Muebles</h1><p>Todos fueron hechos a medida para un lugar. Elegí el que se parece a lo que buscás y consultá por el tuyo.</p></div>
<div class="filtros" role="group" aria-label="Filtrar por categoría"><button type="button" data-cat="todos" aria-pressed="true">Todos</button>{"".join(f'<button type="button" data-cat="{c["id"]}" aria-pressed="false">{c["nombre"]}</button>' for c in CAT.values())}</div>
{secciones}
<section class="tira__cab" style="padding-bottom:var(--aire)"><div><h2 class="t-m">También {", ".join(t.lower() for t in D["tambien"][:-1])} y {D["tambien"][-1].lower()}</h2><p class="nota">Si no ves lo que buscás, contanos la idea.</p></div><a class="boton" href="presupuesto.html">Pedir presupuesto</a></section>
</div>""", "muebles")

# ---------- proyectos
SZ = {"a": ["58vw", "33vw", "42vw", "58vw"], "b": ["66vw", "33vw", "33vw"], "c": ["95vw", "58vw", "42vw"], "d": ["25vw"] * 4, "e": ["50vw", "25vw", "25vw"], "f": ["66vw", "33vw", "75vw"]}
obras = "".join(f'<section class="obra" aria-labelledby="o{i}"><div class="obra__cab ver"><h2 class="t-m" id="o{i}">{e(p["nombre"])}</h2><a class="enlace" href="muebles/{p["mueble"]}.html">Ver el mueble</a></div><div class="obra__fotos f-{p["forma"]} ver">'
                + "".join(boton_foto(f, "", f"(max-width:760px) {'100vw' if j == 0 else '50vw'}, {SZ[p['forma']][j]}", ansioso=i == 0 and j == 0) for j, f in enumerate(p["fotos"])) + "</div></section>" for i, p in enumerate(D["proyectos"]))
pagina("proyectos.html", "Proyectos realizados | Mel Muebles Montevideo", "Galería de muebles a medida hechos por Mel Muebles: placares, cocinas, baños, living y locales comerciales.",
       f'<div class="caja"><div class="titulo"><h1 class="t-xl">Proyectos</h1><p>Trabajos terminados y en colocación. Tocá una foto para verla en grande.</p></div>{obras}</div>', "proyectos")

# ---------- fichas
orden = list(MU)
for i, (s, m) in enumerate(MU.items()):
    c = CAT[m["cat"]]
    otros = [x for x in orden if x != s and MU[x]["cat"] == m["cat"]]
    otros += [x for x in orden[i+1:] + orden[:i] if x not in otros]
    otros = otros[:3]
    fotos = "".join(boton_foto(f, "../", "(max-width:760px) 100vw, 58vw" if j % 3 == 0 else "(max-width:760px) 50vw, 29vw", ansioso=j == 0) for j, (f, _) in enumerate(m["fotos"]))
    dl = "".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in m["detalles"])
    prod = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Muebles"}, {"@type": "ListItem", "position": 2, "name": c["nombre"]}, {"@type": "ListItem", "position": 3, "name": m["nombre"]}]}
    pagina(f"muebles/{s}.html", f"{m['nombre']} a medida | Mel Muebles Montevideo", f"{m['bajada']} Hecho a medida en Montevideo. Presupuesto sin cargo por WhatsApp.", f"""
<div class="caja">
<nav class="migas" aria-label="Ubicación"><a href="../muebles.html">Muebles</a><span aria-hidden="true">/</span><a href="../muebles.html#{c['id']}">{c['nombre']}</a></nav>
<article class="ficha">
<div class="ficha__fotos">{fotos}</div>
<div class="ficha__texto">
<h1 class="t-l">{e(m['nombre'])}</h1>
<p>{e(m['texto'])}</p>
<dl>{dl}<div><dt>Medidas</dt><dd>Se hace según tu espacio<span class="pendiente">Confirmar si se publican las medidas de este mueble.</span></dd></div><div><dt>Precio</dt><dd>Con presupuesto, sin cargo<span class="pendiente">Confirmar si se publica un precio de referencia.</span></dd></div></dl>
<div class="acciones"><a class="boton" href="{e(wa(f"Hola Mel Muebles, vi «{m['nombre']}» en la web y me gustaría consultar por uno a medida."))}" target="_blank" rel="noopener">Consultar por WhatsApp</a><a class="boton boton--linea" href="../presupuesto.html?mueble={s}">Pedir presupuesto</a></div>
<p class="nota"><a class="enlace" href="https://www.instagram.com/p/{m['post']}/" target="_blank" rel="noopener">Ver la publicación en Instagram</a></p>
</div>
</article>
<section class="sigue" aria-labelledby="sigue"><h2 class="t-m" id="sigue">Otros muebles</h2><ul>{"".join("<li>" + pieza(o, "../", "(max-width:760px) 50vw, 32vw", nota=False) + "</li>" for o in otros)}</ul></section>
</div>""", "muebles", extra=ld(prod))

# ---------- nosotros
faq = "".join(f'<details{" open" if i == 0 else ""}><summary>{e(q["p"])}</summary><p>{e(q["r"])}</p>' + (f'<span class="pendiente">{e(q["pendiente"])}</span>' if q.get("pendiente") else "") + "</details>" for i, q in enumerate(PREG))
faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q["p"], "acceptedAnswer": {"@type": "Answer", "text": q["r"]}} for q in PREG if not q.get("pendiente")]}
pagina("nosotros.html", "Nosotros y preguntas frecuentes | Mel Muebles Montevideo", "Mel Muebles hace trabajos de carpintería a medida en Montevideo. Cómo trabajamos, formas de consulta y preguntas frecuentes.", f"""
<div class="caja">
<div class="titulo"><h1 class="t-xl">Trabajos a medida</h1><p>Carpintería en Montevideo para casas y para locales.</p></div>
<section class="nos">
<figure>{img("cocina-luz-2", "", "(max-width:760px) 100vw, 58vw", ansioso=True)}</figure>
<div class="nos__texto"><p>Cada trabajo parte de lo que cada persona necesita guardar, mostrar o resolver en su espacio: un placard que ocupa la pared entera, una cocina con luz en los estantes, el mostrador de un local.</p><p>Por eso no hay un catálogo cerrado. Las fotos de esta web son de trabajos ya hechos, y cada uno se puede tomar como referencia para otro.</p><a class="enlace" href="proyectos.html">Ver los proyectos</a><span class="pendiente">Confirmar historia del negocio, quiénes lo integran, años de trabajo y si tienen taller o showroom para visitar.</span></div>
</section>
<section class="pasos"><h2 class="t-l">Cómo trabajamos</h2><ol>
<li><div class="cota" aria-hidden="true"></div><h3 class="t-m">Contás la idea</h3><p>Escribís por WhatsApp o completás el formulario con el mueble, las medidas aproximadas y la terminación.</p></li>
<li><div class="cota" aria-hidden="true"></div><h3 class="t-m">Recibís el presupuesto</h3><p>Se arma para tu caso y no tiene costo.</p></li>
<li><div class="cota" aria-hidden="true"></div><h3 class="t-m">Se hace a medida</h3><p>El mueble se fabrica para ese lugar. Se puede pagar con Mercado Pago.</p></li></ol>
<span class="pendiente">Confirmar los pasos: visita para medir, seña, aprobación del diseño, entrega e instalación.</span></section>
<section class="faq" id="preguntas"><h2 class="t-l">Preguntas frecuentes</h2><div class="faq__lista">{faq}</div></section>
</div>
<section class="contacto caja"><h2 class="t-l">¿Otra pregunta?</h2><ul><li><span>WhatsApp</span><a href="{WA_GRAL}" target="_blank" rel="noopener">{N['whatsapp_visible']}</a></li><li><span>Instagram</span><a href="{IG}" target="_blank" rel="noopener">@{N['instagram']}</a></li></ul><div class="acciones"><a class="boton" href="{WA_GRAL}" target="_blank" rel="noopener">Escribir por WhatsApp</a><a class="boton boton--linea" href="{IG}" target="_blank" rel="noopener">Ver Instagram</a></div></section>
""", "nosotros", extra=ld(faq_ld))

# ---------- presupuesto y contacto
pagina("presupuesto.html", "Pedir presupuesto y contacto | Mel Muebles Montevideo", "Pedí un presupuesto sin cargo para tu mueble a medida. Completá los datos y se envían por WhatsApp.", f"""
<div class="caja">
<div class="titulo"><h1 class="t-xl">Pedí tu presupuesto</h1><p>Sin cargo. Al enviar se abre WhatsApp con el mensaje listo, y ahí podés sumar fotos.</p></div>
<section class="pedido">
<form id="pedido" data-wa="{N['whatsapp']}" novalidate>
<div class="campo"><label for="nombre">Nombre</label><input id="nombre" name="nombre" autocomplete="name" required aria-describedby="nombre-error"><p class="error" id="nombre-error" data-texto="Escribí tu nombre." role="alert"></p></div>
<div class="campo"><label for="tipo">Tipo de mueble</label><select id="tipo" name="tipo" required aria-describedby="tipo-error"><option value="">Elegí una opción</option>{"".join(f"<option>{t}</option>" for t in TIPOS)}</select><p class="error" id="tipo-error" data-texto="Elegí el tipo de mueble." role="alert"></p></div>
<div class="campo campo--ancho"><label for="ref">Parecido a alguno de la web <span>(opcional)</span></label><select id="ref" name="ref"><option value="">Ninguno</option>{"".join(f'<option value="{s}" data-tipo="{TIPO[m["cat"]]}">{e(m["nombre"])}</option>' for s, m in MU.items())}</select></div>
<div class="campo"><label for="medidas">Medidas aproximadas <span>(opcional)</span></label><input id="medidas" name="medidas" placeholder="Ancho, alto y profundidad"></div>
<div class="campo"><label for="material">Material o terminación <span>(opcional)</span></label><input id="material" name="material" placeholder="Tono madera, blanco, ranurado…"></div>
<div class="campo campo--ancho"><label for="descripcion">Qué necesitás</label><textarea id="descripcion" name="descripcion" required aria-describedby="descripcion-error" placeholder="Para qué ambiente es, cuántos cajones o puertas, qué vas a guardar…"></textarea><p class="error" id="descripcion-error" data-texto="Contanos brevemente qué necesitás." role="alert"></p></div>
<div class="campo campo--ancho"><button class="boton" type="submit">Enviar por WhatsApp</button></div>
</form>
<aside class="previa" aria-label="Vista previa del mensaje"><h2 class="t-s">Así sale tu mensaje</h2><pre></pre><p class="nota">Esta web no guarda tus datos.</p></aside>
</section>
</div>
<section class="contacto caja" id="contacto"><h2 class="t-l">Contacto</h2><ul><li><span>WhatsApp</span><a href="{WA_GRAL}" target="_blank" rel="noopener">{N['whatsapp_visible']}</a></li><li><span>Instagram</span><a href="{IG}" target="_blank" rel="noopener">@{N['instagram']}</a></li><li><span>Ciudad</span><p class="t-m">{N['ciudad']}, Uruguay</p><span class="pendiente">Confirmar dirección y horarios si hay local, taller o showroom.</span></li></ul><div class="acciones"><a class="boton" href="{WA_GRAL}" target="_blank" rel="noopener">Escribir por WhatsApp</a><a class="boton boton--linea" href="{IG}" target="_blank" rel="noopener">Ver Instagram</a></div></section>
""", "presupuesto")

pagina("404.html", "Página no encontrada | Mel Muebles", "La página no existe.", '<div class="caja" style="min-height:60vh"><div class="titulo"><h1 class="t-xl">Esta página no existe</h1><p>Puede que el enlace haya cambiado. <a class="enlace" href="muebles.html">Ver los muebles</a></p></div></div>')
(SITIO / "robots.txt").write_text("User-agent: *\n" + ("Disallow: /\n" if N["es_propuesta"] else "Allow: /\n" + (f"Sitemap: {N['dominio'].rstrip('/')}/sitemap.xml\n" if N["dominio"] else "")), "utf8")
if N["dominio"]:
    d = N["dominio"].rstrip("/")
    urls = ["", "muebles.html", "proyectos.html", "nosotros.html", "presupuesto.html"] + [f"muebles/{s}.html" for s in MU]
    (SITIO / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{d}/{u}</loc></url>" for u in urls) + "</urlset>", "utf8")
print("Listo:", len(list(SITIO.rglob("*.html"))), "páginas")
