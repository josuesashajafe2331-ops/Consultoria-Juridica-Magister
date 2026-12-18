// Menú móvil
const menuToggle = document.getElementById('menu-toggle');
const nav = document.getElementById('nav');

if (menuToggle && nav) {
    menuToggle.addEventListener('click', () => {
        menuToggle.classList.toggle('active');
        nav.classList.toggle('active');
    });

    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', () => {
            menuToggle.classList.remove('active');
            nav.classList.remove('active');
        });
    });
}

// Header compacto al hacer scroll
const header = document.getElementById('header');
if (header) {
    window.addEventListener('scroll', () => {
        header.classList.toggle('scrolled', window.scrollY > 40);
    });
}

// Trámites frecuentes: al seleccionar uno se muestra su detalle debajo de las tarjetas;
// "Solicitar Trámite" lleva al formulario de solicitud con el trámite ya elegido.
(function () {
    const botones = document.querySelectorAll('.btn-select-tramite');
    if (!botones.length) return;

    const paneles = document.querySelectorAll('[data-tramite-detalle]');
    const tarjetas = document.querySelectorAll('[data-tramite-card]');

    function cerrarTodo() {
        paneles.forEach(p => { p.hidden = true; });
        tarjetas.forEach(c => c.classList.remove('is-selected'));
        botones.forEach(b => {
            b.setAttribute('aria-expanded', 'false');
            b.textContent = 'Seleccionar Trámite';
        });
    }

    botones.forEach(btn => {
        btn.addEventListener('click', () => {
            const id = btn.getAttribute('data-tramite');
            const panel = document.getElementById('tramite-detalle-' + id);
            if (!panel) return;
            cerrarTodo();
            panel.hidden = false;
            const card = document.querySelector('[data-tramite-card="' + id + '"]');
            if (card) card.classList.add('is-selected');
            btn.setAttribute('aria-expanded', 'true');
            btn.textContent = 'Trámite seleccionado';
            panel.scrollIntoView({ behavior: 'smooth', block: 'start' });
        });
    });

    document.querySelectorAll('.btn-cerrar-tramite').forEach(btn => {
        btn.addEventListener('click', () => {
            cerrarTodo();
            const grid = document.querySelector('.tramites-grid');
            if (grid) grid.scrollIntoView({ behavior: 'smooth', block: 'start' });
        });
    });

    document.querySelectorAll('.btn-solicitar-tramite').forEach(btn => {
        btn.addEventListener('click', () => {
            const select = document.getElementById('tramite');
            const form = document.getElementById('formulario-solicitud');
            if (select) select.value = btn.getAttribute('data-tramite');
            if (form) form.scrollIntoView({ behavior: 'smooth', block: 'start' });
            if (select) setTimeout(() => select.focus({ preventScroll: true }), 600);
        });
    });
})();

// Asesoría: paneles de servicios por materia
(function () {
    const modals = document.querySelectorAll('.area-modal');
    if (!modals.length) return;

    let abierto = null;
    let disparador = null;

    function mostrarVista(modal, nombre) {
        modal.querySelectorAll('.area-view').forEach(v => {
            v.hidden = v.getAttribute('data-view') !== nombre;
        });
        const body = modal.querySelector('.area-modal-body');
        if (body) body.scrollTop = 0;
    }

    function abrir(modal, origen) {
        abierto = modal;
        disparador = origen;
        mostrarVista(modal, 'list');
        modal.hidden = false;
        document.body.style.overflow = 'hidden';
        const cerrar = modal.querySelector('.area-close');
        if (cerrar) cerrar.focus();
    }

    function cerrar() {
        if (!abierto) return;
        abierto.hidden = true;
        document.body.style.overflow = '';
        if (disparador) disparador.focus();
        abierto = null;
        disparador = null;
    }

    document.querySelectorAll('[data-open-area]').forEach(btn => {
        btn.addEventListener('click', () => {
            const modal = document.getElementById('modal-' + btn.getAttribute('data-open-area'));
            if (modal) abrir(modal, btn);
        });
    });

    // Llegada desde el inicio: /asesoria?area=<id> abre el panel de esa materia
    const areaParam = new URLSearchParams(window.location.search).get('area');
    if (areaParam) {
        const m = document.getElementById('modal-' + areaParam);
        if (m) abrir(m, null);
    }

    modals.forEach(modal => {
        modal.addEventListener('click', e => {
            if (e.target === modal || e.target.closest('[data-close-area]')) {
                cerrar();
                return;
            }
            const tile = e.target.closest('[data-open-service]');
            if (tile) {
                mostrarVista(modal, tile.getAttribute('data-open-service'));
                return;
            }
            if (e.target.closest('[data-back-list]')) {
                mostrarVista(modal, 'list');
            }
        });
    });

    document.addEventListener('keydown', e => {
        if (e.key === 'Escape') cerrar();
    });
})();

// Contraseñas: botón de ojo para mostrar u ocultar lo escrito
(function () {
    const OJO = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>';
    const OJO_TACHADO = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M17.9 17.9A10.4 10.4 0 0 1 12 19C5.6 19 2 12 2 12a18.6 18.6 0 0 1 4.1-5.1M9.9 5.2A9.7 9.7 0 0 1 12 5c6.4 0 10 7 10 7a18.5 18.5 0 0 1-2.2 3.2M14.1 14.1a3 3 0 1 1-4.2-4.2M2 2l20 20"/></svg>';

    document.querySelectorAll('input[type="password"]').forEach(input => {
        const wrap = document.createElement('div');
        wrap.className = 'pw-wrap';
        input.parentNode.insertBefore(wrap, input);
        wrap.appendChild(input);

        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'pw-toggle';
        btn.setAttribute('aria-label', 'Mostrar contraseña');
        btn.setAttribute('aria-pressed', 'false');
        btn.innerHTML = OJO;
        btn.addEventListener('click', () => {
            const visible = input.type === 'password';
            input.type = visible ? 'text' : 'password';
            btn.innerHTML = visible ? OJO_TACHADO : OJO;
            btn.setAttribute('aria-label', visible ? 'Ocultar contraseña' : 'Mostrar contraseña');
            btn.setAttribute('aria-pressed', visible ? 'true' : 'false');
        });
        wrap.appendChild(btn);
    });
})();

// Chat en vivo con el staff (solo usuarios con sesión iniciada)
(function () {
    const widget = document.getElementById('chat-widget');
    const launcher = document.getElementById('chat-launcher');
    if (!widget || !launcher) return;

    const CSRF = (document.querySelector('meta[name="csrf-token"]') || {}).content || '';
    const $ = id => document.getElementById(id);
    const body = $('cw-body'), vacio = $('cw-vacio'), form = $('cw-form'), input = $('cw-input');
    const TABS = [
        { tipo: 'tramite', titulo: 'Solicitud jurídica', url: '/asesoria#solicitar', formulario: 'la solicitud de servicio jurídico' },
        { tipo: 'contacto', titulo: 'Contacto', url: '/contacto#consulta', formulario: 'el formulario de contacto' },
    ];

    const store = {
        get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
        set(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* sin almacenamiento: no pasa nada */ } },
    };

    let chats = [];
    let tab = store.get('mg_chat_tab') || 'tramite';
    let abierto = store.get('mg_chat_open') === '1';
    let activoId = null, ultimo = 0, estado = 'abierto';
    let enCurso = false, timer = null;

    // Viene de enviar un formulario: se abre el chat de ese formulario.
    const params = new URLSearchParams(location.search);
    if (params.get('chat') === 'tramite' || params.get('chat') === 'contacto') {
        tab = params.get('chat');
        abierto = true;
        params.delete('chat');
        const resto = params.toString();
        history.replaceState(null, '', location.pathname + (resto ? '?' + resto : '') + location.hash);
    }

    const fmtHora = iso => new Date(iso).toLocaleTimeString('es-PE', { hour: '2-digit', minute: '2-digit', hour12: true });

    function api(url, datos) {
        return fetch(url, {
            method: 'POST', credentials: 'same-origin',
            headers: { 'Content-Type': 'application/json', 'X-CSRF-Token': CSRF },
            body: JSON.stringify(datos || {}),
        }).then(r => r.json().catch(() => ({})).then(j => { if (!r.ok) throw new Error(j.error || 'No se pudo completar la acción.'); return j; }));
    }

    function burbuja(m) {
        const d = document.createElement('div');
        d.className = 'cw-msg cw-' + m.autor;
        d.dataset.id = m.id;
        const t = document.createElement('div');
        t.className = 'cw-texto';
        t.textContent = m.texto;
        d.appendChild(t);
        if (m.autor !== 'auto') {
            const meta = document.createElement('span');
            meta.className = 'cw-meta';
            meta.textContent = (m.autor === 'staff' ? 'Magister Abogados · ' : '') + fmtHora(m.fecha);
            d.appendChild(meta);
        }
        return d;
    }

    function agregar(lista) {
        if (!lista || !lista.length) return;
        const alFinal = body.scrollHeight - body.scrollTop - body.clientHeight < 80;
        lista.forEach(m => {
            if (m.id <= ultimo) return;
            body.appendChild(burbuja(m));
            ultimo = m.id;
        });
        if (alFinal) body.scrollTop = body.scrollHeight;
    }

    function pintarTabs() {
        const cont = $('cw-tabs');
        cont.replaceChildren();
        TABS.forEach(t => {
            const c = chats.find(x => x.tipo === t.tipo);
            const b = document.createElement('button');
            b.type = 'button';
            b.className = 'cw-tab' + (t.tipo === tab ? ' activo' : '');
            b.textContent = t.titulo;
            if (c && c.sin_leer && t.tipo !== tab) {
                const p = document.createElement('span');
                p.className = 'cw-pill';
                p.textContent = c.sin_leer;
                b.appendChild(p);
            }
            b.addEventListener('click', () => cambiarTab(t.tipo));
            cont.appendChild(b);
        });
    }

    function pintarBadge() {
        const total = chats.reduce((n, c) => n + (abierto && c.id === activoId ? 0 : c.sin_leer), 0);
        const badge = $('chat-badge');
        badge.textContent = total > 9 ? '9+' : total;
        badge.hidden = total === 0;
    }

    function avisoLink(t, texto) {
        vacio.replaceChildren();
        const p = document.createElement('p');
        p.textContent = texto;
        const a = document.createElement('a');
        a.href = t.url;
        a.className = 'cw-nuevo';
        a.textContent = 'Ir a ' + t.formulario;
        vacio.append(p, a);
    }

    function pintarVista() {
        const t = TABS.find(x => x.tipo === tab);
        const c = chats.find(x => x.tipo === tab);
        const hayChat = !!c;
        body.hidden = !hayChat;
        form.hidden = !hayChat;
        vacio.hidden = hayChat && c.estado === 'abierto';
        $('cw-finalizar').hidden = !hayChat || c.estado !== 'abierto';
        if (!hayChat) {
            avisoLink(t, 'Aún no tienes una conversación aquí. Completa ' + t.formulario + ' y se abrirá el chat con nuestro equipo.');
        } else if (c.estado !== 'abierto') {
            avisoLink(t, 'Este chat fue finalizado. Si necesitas algo más, envía una nueva solicitud.');
        }
        const cerrado = hayChat && c.estado !== 'abierto';
        input.disabled = cerrado;
        $('cw-enviar').disabled = cerrado;
        input.placeholder = cerrado ? 'Chat finalizado' : 'Escribe tu mensaje...';
        $('cw-status').textContent = cerrado ? 'Chat finalizado' : 'En línea · conversemos';
    }

    function cambiarTab(nuevo) {
        if (nuevo === tab) return;
        tab = nuevo;
        store.set('mg_chat_tab', tab);
        activoId = null; ultimo = 0;
        body.replaceChildren();
        pintarTabs();
        pintarVista();
        sincronizar();
    }

    function mostrar(valor) {
        abierto = valor;
        store.set('mg_chat_open', valor ? '1' : '0');
        widget.hidden = !valor;
        launcher.hidden = valor;
        if (valor) {
            pintarTabs(); pintarVista();
            sincronizar();
            setTimeout(() => { body.scrollTop = body.scrollHeight; if (!input.disabled && !form.hidden) input.focus(); }, 50);
        } else {
            pintarBadge();
        }
    }

    function sincronizar() {
        if (enCurso) return;
        enCurso = true;
        clearTimeout(timer);
        const q = new URLSearchParams();
        if (activoId) {
            q.set('conv', activoId);
            q.set('after', ultimo);
            if (abierto && !document.hidden) q.set('visto', '1');
        }
        let repetir = false;
        fetch('/api/chat/sync?' + q, { credentials: 'same-origin' })
            .then(r => { if (r.status === 401) { throw new Error('sesion'); } return r.json(); })
            .then(d => {
                chats = d.chats || [];
                const actual = chats.find(c => c.tipo === tab);
                const nuevoId = actual ? actual.id : null;
                if (nuevoId !== activoId) {
                    // Cambió el chat de esta pestaña (por ejemplo, se acaba de crear uno): se carga desde cero.
                    activoId = nuevoId; ultimo = 0; estado = 'abierto';
                    body.replaceChildren();
                    repetir = !!nuevoId;
                } else if (d.chat && d.chat.id === activoId) {
                    agregar(d.chat.mensajes);
                }
                if (abierto) { pintarTabs(); pintarVista(); }
                pintarBadge();
            })
            .catch(() => {})
            .finally(() => {
                enCurso = false;
                const espera = repetir ? 0 : (abierto && !document.hidden ? 1500 : (document.hidden ? 15000 : 6000));
                timer = setTimeout(sincronizar, espera);
            });
    }

    form.addEventListener('submit', e => {
        e.preventDefault();
        const texto = input.value.trim();
        if (!texto || !activoId) return;
        input.value = '';
        $('cw-error').textContent = '';
        api('/api/chat/' + activoId + '/enviar', { texto })
            .then(r => { agregar([r.mensaje]); body.scrollTop = body.scrollHeight; })
            .catch(err => { input.value = texto; $('cw-error').textContent = err.message; });
    });

    $('cw-cerrar').addEventListener('click', () => mostrar(false));
    launcher.addEventListener('click', () => mostrar(true));
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && abierto && !document.querySelector('.area-modal:not([hidden])')) mostrar(false); });

    $('cw-finalizar').addEventListener('click', () => {
        if (!activoId || !confirm('¿Finalizar este chat? Ya no podrás escribir en esta conversación.')) return;
        api('/api/chat/' + activoId + '/estado', { estado: 'cerrado' })
            .then(() => sincronizar())
            .catch(err => { $('cw-error').textContent = err.message; });
    });

    document.addEventListener('visibilitychange', () => { if (!document.hidden) sincronizar(); });

    launcher.hidden = abierto;
    widget.hidden = !abierto;
    if (abierto) { pintarTabs(); pintarVista(); }
    sincronizar();
})();
