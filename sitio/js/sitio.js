(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const root = document.documentElement;
  const quieto = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const params = new URLSearchParams(location.search);
  if (params.has('revision')) root.classList.add('revision');

  /* encabezado, portada y whatsapp flotante */
  const cab = $('.cab'), portada = $('.portada'), wa = $('.flota');
  const foto = $('.portada__foto'), velo = $('.portada__velo');
  let pidiendo = false;
  const alMover = () => {
    pidiendo = false;
    const y = scrollY;
    if (!portada) return;
    const h = portada.offsetHeight, p = Math.min(y / h, 1);
    cab.classList.toggle('cab--fija', y > h - 90);
    wa.classList.toggle('flota--oculta', y < h * .6);
    if (!quieto) {
      foto.style.transform = `translate3d(0, ${-p * 7}%, 0) scale(${1 + p * .06})`;
      velo.style.opacity = p * .55;
    }
  };
  addEventListener('scroll', () => { if (!pidiendo) { pidiendo = true; requestAnimationFrame(alMover); } }, { passive: true });
  addEventListener('resize', alMover);
  alMover();

  /* menú móvil */
  const bm = $('.cab__menu'), nav = $('.cab__nav');
  const menu = (abierto) => {
    root.classList.toggle('menu-abierto', abierto);
    bm.setAttribute('aria-expanded', abierto);
    bm.textContent = abierto ? 'Cerrar' : 'Menú';
  };
  bm.addEventListener('click', () => menu(!root.classList.contains('menu-abierto')));
  nav.addEventListener('click', (e) => { if (e.target.closest('a')) menu(false); });
  addEventListener('keydown', (e) => { if (e.key === 'Escape' && root.classList.contains('menu-abierto')) { menu(false); bm.focus(); } });
  matchMedia('(min-width: 761px)').addEventListener('change', () => menu(false));

  /* aparición: solo lo que todavía no se ve */
  if (!quieto && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver((es) => es.forEach((e) => {
      if (e.isIntersecting) { e.target.classList.add('visto'); io.unobserve(e.target); }
    }), { rootMargin: '0px 0px -8% 0px' });
    $$('.ver').forEach((el) => {
      if (el.getBoundingClientRect().top < innerHeight) el.classList.add('visto'); else io.observe(el);
    });
  } else $$('.ver').forEach((el) => el.classList.add('visto'));

  /* índice de categorías: la foto acompaña */
  const marco = $('.indice__foto');
  if (marco) {
    const fotos = $$('img', marco);
    const poner = (i) => fotos.forEach((f, n) => f.classList.toggle('on', n === i));
    $$('.indice__lista a').forEach((a, i) => {
      a.addEventListener('pointerenter', () => poner(i));
      a.addEventListener('focus', () => poner(i));
    });
  }

  /* filtros del catálogo */
  const filtros = $('.filtros');
  if (filtros) {
    const botones = $$('button', filtros), cats = $$('.cat');
    const aplicar = (id, mover) => {
      if (!botones.some((b) => b.dataset.cat === id)) id = 'todos';
      botones.forEach((b) => b.setAttribute('aria-pressed', b.dataset.cat === id));
      cats.forEach((c) => { c.hidden = id !== 'todos' && c.id !== id; $$('.ver', c).forEach((v) => { if (id !== 'todos') v.classList.add('visto'); }); });
      if (mover) {
        history.replaceState(null, '', id === 'todos' ? location.pathname + location.search : '#' + id);
        const tope = filtros.getBoundingClientRect().top + scrollY - 90;
        if (scrollY > tope) scrollTo({ top: tope, behavior: quieto ? 'auto' : 'smooth' });
      }
    };
    botones.forEach((b) => b.addEventListener('click', () => aplicar(b.dataset.cat, true)));
    addEventListener('hashchange', () => aplicar(location.hash.slice(1) || 'todos'));
    if (location.hash) { aplicar(location.hash.slice(1)); scrollTo(0, 0); }
  }

  /* visor de fotos */
  const visor = $('.visor');
  if (visor) {
    const img = $('.visor__img img', visor), pie = $('.visor__pie p', visor);
    let grupo = [], i = 0, origen = null;
    const mostrar = (n) => {
      i = (n + grupo.length) % grupo.length;
      const b = grupo[i], t = $('img', b);
      img.src = b.dataset.grande; img.alt = t.alt;
      img.width = t.width; img.height = t.height;
      img.removeAttribute('width'); img.removeAttribute('height');
      pie.textContent = `${t.alt} (${i + 1} de ${grupo.length})`;
      const sig = grupo[(i + 1) % grupo.length];
      if (sig) new Image().src = sig.dataset.grande;
    };
    $$('.foto').forEach((b) => b.addEventListener('click', () => {
      origen = b; grupo = $$('.foto', b.parentElement);
      mostrar(grupo.indexOf(b)); visor.showModal(); root.style.overflow = 'hidden';
    }));
    $('[data-v="ant"]', visor).addEventListener('click', () => mostrar(i - 1));
    $('[data-v="sig"]', visor).addEventListener('click', () => mostrar(i + 1));
    $('[data-v="cerrar"]', visor).addEventListener('click', () => visor.close());
    visor.addEventListener('close', () => { root.style.overflow = ''; img.removeAttribute('src'); origen && origen.focus({ preventScroll: true }); });
    visor.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowLeft') mostrar(i - 1);
      if (e.key === 'ArrowRight') mostrar(i + 1);
    });
    $('.visor__img', visor).addEventListener('click', (e) => { if (e.target !== img) visor.close(); });
    let x0 = null;
    visor.addEventListener('pointerdown', (e) => { x0 = e.clientX; });
    visor.addEventListener('pointerup', (e) => {
      if (x0 !== null && Math.abs(e.clientX - x0) > 50) mostrar(i + (e.clientX < x0 ? 1 : -1));
      x0 = null;
    });
    img.addEventListener('dragstart', (e) => e.preventDefault());
  }

  /* formulario de presupuesto */
  const form = $('#pedido');
  if (form) {
    const previa = $('.previa pre');
    const val = (n) => form.elements[n].value.trim();
    const ref = params.get('mueble');
    const opcion = ref && $(`#ref option[value="${CSS.escape(ref)}"]`);
    if (opcion) {
      form.elements.ref.value = ref;
      form.elements.tipo.value = opcion.dataset.tipo;
    }
    const mensaje = () => {
      const l = ['Hola Mel Muebles, quiero pedir un presupuesto.', ''];
      const suma = (t, v) => { if (v) l.push(`*${t}:* ${v}`); };
      suma('Nombre', val('nombre'));
      suma('Tipo de mueble', val('tipo'));
      const r = form.elements.ref;
      if (r.value) suma('Parecido a', r.selectedOptions[0].textContent);
      suma('Medidas aproximadas', val('medidas'));
      suma('Material o terminación', val('material'));
      if (val('descripcion')) l.push('', val('descripcion'));
      return l.join('\n');
    };
    const pintar = () => { previa.textContent = mensaje().replace(/\*/g, ''); };
    const marcar = (c) => {
      const mal = c.required && !c.value.trim();
      const e = $('#' + c.id + '-error');
      c.setAttribute('aria-invalid', mal);
      if (e) e.textContent = mal ? e.dataset.texto : '';
      return mal;
    };
    form.addEventListener('input', (e) => { pintar(); if (e.target.getAttribute('aria-invalid') === 'true') marcar(e.target); });
    form.addEventListener('submit', (e) => {
      e.preventDefault();
      const malos = $$('[required]', form).filter(marcar);
      if (malos.length) { malos[0].focus(); return; }
      const url = `https://wa.me/${form.dataset.wa}?text=${encodeURIComponent(mensaje())}`;
      const w = window.open(url, '_blank');
      if (w) w.opener = null; else location.href = url;
    });
    pintar();
  }
})();
