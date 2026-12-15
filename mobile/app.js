// Lógica de la app móvil de Loopi (semana 11).
// Navega entre las 6 pantallas del mockup y pide los datos a la API de Django con fetch.
(function () {
  const $ = id => document.getElementById(id);
  let habitos = [];        // hábitos cargados en "Mis hábitos"
  let editando = null;     // id del hábito que se edita (null = nuevo)
  let porBorrar = null;    // hábito elegido con el basurero

  // ---------- sesión: el token se guarda en el teléfono ----------
  const sesion = {
    get token() { return localStorage.getItem('loopi_token'); },
    guardar(d) { localStorage.setItem('loopi_token', d.token); },
    borrar() { localStorage.removeItem('loopi_token'); },
  };

  // ---------- llamada a la API ----------
  // agrega el token, convierte la respuesta a JSON y, si hay error, lanza el mensaje del servidor
  async function api(ruta, metodo = 'GET', datos) {
    const cabeceras = { 'Content-Type': 'application/json' };
    if (sesion.token) cabeceras.Authorization = 'Token ' + sesion.token;
    let resp;
    try {
      resp = await fetch(API_BASE + '/api/v1/' + ruta, {
        method: metodo,
        headers: cabeceras,
        body: datos ? JSON.stringify(datos) : undefined,
        credentials: 'omit', // solo token, no la cookie de la web
      });
    } catch (e) {
      throw new Error('Sin conexión con el servidor. Si es la primera visita del día, espera un momento.');
    }
    const json = await resp.json().catch(() => ({}));
    if (resp.status === 401 && sesion.token) { // token borrado o vencido
      sesion.borrar();
      ir('login');
    }
    if (!resp.ok) {
      const err = new Error(json.error || 'Error ' + resp.status);
      err.datos = json;
      throw err;
    }
    return json;
  }

  // ---------- navegación ----------
  const INTERNAS = ['habitos', 'nuevo'];
  function ir(id) {
    if (INTERNAS.includes(id) && !sesion.token) id = 'login';
    if (['login', 'registro'].includes(id) && sesion.token) id = 'habitos';
    document.querySelectorAll('.vista').forEach(v => v.classList.toggle('activa', v.id === id));
    if (location.hash !== '#' + id) history.replaceState(null, '', '#' + id);
    if (id === 'habitos') cargarHabitos().catch(e => aviso(e.message));
    if (id === 'nuevo' && editando === null) prepararFormulario(null);
  }

  function aviso(texto) {
    const t = $('toast');
    t.textContent = texto;
    t.classList.add('visible');
    clearTimeout(aviso.timer);
    aviso.timer = setTimeout(() => t.classList.remove('visible'), 2400);
  }

  // evita que se escriba HTML dentro de los nombres
  const limpiar = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  // "20 min/día · 86 % semanal" como en el mockup
  function detalle(h) {
    const unidad = h.meta === 1 && h.unidad === 'veces' ? 'vez' : h.unidad;
    const periodo = h.frecuencia === 'semanal' ? 'semana' : 'día';
    return `${h.meta} ${unidad}/${periodo} · ${h.porcentaje_semanal} % semanal`;
  }

  // ---------- 05 · Mis hábitos ----------
  async function cargarHabitos() {
    const [resumen, datos] = await Promise.all([api('resumen/'), api('habitos/')]);
    habitos = datos.habitos;
    $('nombre-usuario').textContent = resumen.usuario;
    $('prog-porcentaje').textContent = resumen.porcentaje + ' %';
    $('prog-texto').textContent = `${resumen.completados} de ${resumen.total} hábitos completados`;
    $('prog-barra').style.width = resumen.porcentaje + '%';
    $('semana').innerHTML = resumen.semana.map(d =>
      `<div class="dia ${d.hoy ? 'hoy' : ''} ${d.con_registros ? 'con-registros' : ''}"><span>${d.letra}</span><b>${d.numero}</b></div>`
    ).join('');
    $('cantidad').textContent = habitos.length + (habitos.length === 1 ? ' hábito' : ' hábitos');
    $('lista').innerHTML = habitos.length ? habitos.map(h => `
      <div class="item">
        <button class="check ${h.cumplido_hoy ? 'hecho' : ''}" data-completar="${h.id}" aria-label="Completar ${limpiar(h.nombre)}"></button>
        <div><b>${limpiar(h.nombre)}</b><small>${limpiar(detalle(h))}</small></div>
        <button class="accion editar" data-editar="${h.id}" aria-label="Editar"></button>
        <button class="accion borrar" data-borrar="${h.id}" aria-label="Borrar"></button>
      </div>`).join('')
      : '<p class="vacio">Aún no tienes hábitos. Crea el primero con «Nuevo hábito».</p>';
  }

  async function completar(id, boton) {
    boton.disabled = true;
    try {
      const h = await api(`habitos/${id}/registrar/`, 'POST');
      aviso(h.cumplido_hoy ? `¡${h.nombre} completado!` : `${h.nombre} desmarcado`);
      await cargarHabitos();
    } catch (e) {
      aviso(e.message);
      boton.disabled = false;
    }
  }

  // ---------- 06 · Nuevo hábito / editar ----------
  function textoRepeticion() {
    const f = $('form-habito');
    const n = Math.max(1, parseInt(f.cada.value, 10) || 1);
    const semana = f.repeticion.value === 'semana';
    $('rep-titulo').textContent = semana
      ? (n === 1 ? 'Una vez por semana' : `${n} veces por semana`)
      : (n === 1 ? 'Todos los días' : `${n} veces al día`);
  }

  function prepararFormulario(h) {
    const f = $('form-habito');
    f.reset();
    f.querySelector('.error-form').textContent = '';
    editando = h ? h.id : null;
    $('form-titulo').textContent = h ? 'Editar hábito' : 'Nuevo hábito';
    $('btn-guardar').textContent = h ? 'Guardar cambios' : 'Guardar hábito';
    if (h) {
      f.nombre.value = h.nombre;
      f.descripcion.value = h.descripcion;
      f.cada.value = h.meta;
      f.repeticion.value = h.frecuencia === 'semanal' ? 'semana' : 'dia';
    }
    textoRepeticion();
  }

  $('form-habito').addEventListener('input', textoRepeticion);
  $('form-habito').addEventListener('submit', async ev => {
    ev.preventDefault();
    const f = ev.target;
    const datos = Object.fromEntries(new FormData(f));
    const btn = $('btn-guardar');
    btn.disabled = true;
    try {
      const h = editando
        ? await api(`habitos/${editando}/`, 'PUT', datos)
        : await api('habitos/', 'POST', datos);
      aviso(editando ? 'Cambios guardados' : `Hábito «${h.nombre}» creado`);
      editando = null;
      ir('habitos');
    } catch (e) {
      f.querySelector('.error-form').textContent = e.message;
    } finally {
      btn.disabled = false;
    }
  });

  // ---------- 01/02 · Iniciar sesión ----------
  $('form-login').addEventListener('submit', async ev => {
    ev.preventDefault();
    const f = ev.target;
    const alerta = f.querySelector('.alerta');
    const btn = f.querySelector('.btn');
    alerta.hidden = true;
    btn.disabled = true;
    try {
      sesion.guardar(await api('token/', 'POST', Object.fromEntries(new FormData(f))));
      f.reset();
      ir('habitos');
    } catch (e) {
      if (e.datos && e.datos.error) alerta.hidden = false; // pantalla 02 · Error de acceso
      else aviso(e.message);
    } finally {
      btn.disabled = false;
    }
  });

  // ---------- 03/04 · Crear cuenta ----------
  $('form-registro').addEventListener('submit', async ev => {
    ev.preventDefault();
    const f = ev.target;
    const btn = f.querySelector('.btn');
    f.querySelectorAll('[data-campo]').forEach(c => {
      c.classList.remove('con-error');
      c.querySelector('.error-campo').textContent = '';
      const a = c.querySelector('.ayuda-error'); if (a) a.textContent = '';
    });
    btn.disabled = true;
    try {
      sesion.guardar(await api('registrarse/', 'POST', Object.fromEntries(new FormData(f))));
      f.reset();
      aviso('¡Cuenta creada!');
      ir('habitos');
    } catch (e) {
      const errores = (e.datos && e.datos.errores) || {};
      if (!Object.keys(errores).length) aviso(e.message);
      for (const [campo, msg] of Object.entries(errores)) {
        const c = f.querySelector(`[data-campo="${campo}"]`);
        if (!c) continue;
        c.classList.add('con-error');
        c.querySelector('.error-campo').textContent = msg;
      }
      // pantalla 04 · Usuario duplicado: "Prueba con lucia.m24 o elige otro nombre."
      if (e.datos && e.datos.sugerencia) {
        f.querySelector('[data-campo="usuario"] .ayuda-error').textContent =
          `Prueba con ${e.datos.sugerencia} o elige otro nombre.`;
      }
    } finally {
      btn.disabled = false;
    }
  });

  // ---------- borrar (modal de confirmación) ----------
  $('borrar-no').addEventListener('click', () => { $('modal-borrar').hidden = true; });
  $('borrar-si').addEventListener('click', async () => {
    const h = porBorrar;
    $('modal-borrar').hidden = true;
    try {
      await api(`habitos/${h.id}/`, 'DELETE');
      aviso(`«${h.nombre}» eliminado`);
      await cargarHabitos();
    } catch (e) { aviso(e.message); }
  });

  $('btn-salir').addEventListener('click', async e => {
    e.preventDefault();
    await api('salir/', 'POST').catch(() => {}); // aunque falle, se cierra en el teléfono
    sesion.borrar();
    ir('login');
  });

  $('olvide').addEventListener('click', e => {
    e.preventDefault();
    aviso('Recuperar contraseña estará disponible pronto.');
  });

  // un solo listener para los botones de las listas y la navegación
  document.addEventListener('click', e => {
    const ojo = e.target.closest('.ojo');
    if (ojo) {
      const input = ojo.previousElementSibling;
      input.type = input.type === 'password' ? 'text' : 'password';
      return;
    }
    const c = e.target.closest('[data-completar]');
    if (c) return completar(c.dataset.completar, c);
    const ed = e.target.closest('[data-editar]');
    if (ed) {
      prepararFormulario(habitos.find(h => String(h.id) === ed.dataset.editar));
      return ir('nuevo');
    }
    const bo = e.target.closest('[data-borrar]');
    if (bo) {
      porBorrar = habitos.find(h => String(h.id) === bo.dataset.borrar);
      $('borrar-nombre').textContent = porBorrar.nombre;
      $('modal-borrar').hidden = false;
      return;
    }
    const nav = e.target.closest('[data-ir]');
    if (nav) {
      e.preventDefault();
      if (nav.dataset.ir === 'nuevo' || nav.closest('#nuevo')) editando = null;
      ir(nav.dataset.ir);
    }
  });

  ir(location.hash.slice(1) || 'login');

  // el service worker solo se usa en el navegador; en Capacitor los archivos ya están en el teléfono
  if ('serviceWorker' in navigator && !ES_NATIVA) {
    navigator.serviceWorker.register('sw.js').catch(() => {});
  }
})();
