# Mel Muebles: propuesta de web

## Verla
Desde la carpeta `Mel Muebles`:

```powershell
python -m http.server 8124 --bind 127.0.0.1 --directory mel-muebles/sitio
```

y abrir http://localhost:8124. Para publicarla alcanza con subir la carpeta `sitio/` a cualquier hosting estático.

`?revision` al final de una dirección (por ejemplo `nosotros.html?revision`) muestra en rojo lo que falta confirmar con el negocio. Sin eso, el visitante no lo ve.

## Páginas
Inicio, Muebles (14, en 5 categorías), una ficha por mueble, Proyectos (11), Nosotros con preguntas frecuentes, Presupuesto con contacto, y 404.

## De dónde sale cada dato
Todo viene del Instagram público @melmuebles_montevideo (consultado el 24/11/2026):

- Muebles y trabajos de carpintería a medida. Presupuestos sin cargo.
- Se puede pagar con Mercado Pago.
- WhatsApp 093 582 517. El enlace wa.link del perfil lleva a +598 93 582 517.
- Rubros de las historias destacadas: placares, escritorios, bajo mesada, tocadores, baños, organizadores.
- Fotos: las 12 publicaciones que Instagram deja ver sin iniciar sesión.

Los nombres y descripciones de los muebles los escribí mirando las fotos: dicen "tono madera", no un material concreto, porque el negocio no lo publica.

## Falta confirmar con el negocio
- Precios y medidas (no hay ninguno publicado).
- Materiales, marcas y garantía.
- Plazos, seña y otras formas de pago.
- Envíos, zonas e instalación.
- Historia del negocio, quiénes lo integran, dirección u horarios.
- Que las piezas del salón de uñas (mostrador, mesas, estantes, tarima) sean todas del negocio. Los sillones no se atribuyen.
- Permiso para mostrar el local con el cartel de su cliente.
- Permiso para usar las fotos (la propuesta es del 24/11/2026 y todavía no está publicada).
- Logo original en buena calidad. El sello está redibujado sobre la foto de perfil (150 px).
- Colores: el sello usa el gris real del logo (#C6C6C6); el resto de la web es beige a pedido.

## Modificar
- Textos y muebles: `contenido/*.json`, después `python generar.py`.
- Fotos: agregar el original en `fotos-originales/`, anotarlo en `procesar_fotos.py`, correr `python procesar_fotos.py nombre` y después `generar.py`. Necesita Pillow y numpy.
- Colores: las variables de `:root` en `sitio/css/estilos.css`.

## Enlace para el cliente
https://mel-muebles-montevideo.vercel.app (proyecto `mel-muebles-montevideo` en Vercel, publicado el 30/11/2026).
Está oculta para los buscadores (`noindex`). Para subir cambios: `python generar.py` y doble clic en `publicar-vercel.cmd`.

## Antes de publicar del todo
En `contenido/negocio.json`: poner el `dominio` (activa direcciones canónicas y sitemap) y `"es_propuesta": false` (hoy los buscadores tienen prohibido indexarla).

## Fotos
Se corrigieron luz, temperatura y nitidez, y se recortaron bordes (personas, desorden). No se borró ni agregó nada a los muebles. La cocina de azulejos y la barra curva están en baja resolución en Instagram: conviene pedir los originales.
