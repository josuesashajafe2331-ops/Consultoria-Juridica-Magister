/*
 * Gestión de consentimiento de cookies (Ley 29733 y D.S. 016-2024-JUS).
 * - Categorías: analitica, publicidad (píxeles), externos (widgets de terceros). Las técnicas siempre están activas.
 * - Nada no esencial se activa antes de que el usuario acepte: los scripts llevan type="text/plain" data-consent="<categoría>"
 *   y los iframes llevan data-consent="externos" data-consent-src="<url>".
 * - La preferencia se guarda en la cookie técnica "cj_consent" (12 meses) y puede reabrirse desde el pie de página.
 *
 * API: window.CJConsent.get() -> {analitica, publicidad, externos} | null ; .open() ; .grant('externos')
 */
(function () {
    'use strict';

    var COOKIE = 'cj_consent';
    var VERSION = '1';
    var CATS = ['analitica', 'publicidad', 'externos'];

    var banner = document.getElementById('cookie-banner');
    var modal = document.getElementById('cookie-modal');

    function leer() {
        try {
            var m = document.cookie.match(new RegExp('(?:^|; )' + COOKIE + '=([^;]*)'));
            if (m) {
                var o = JSON.parse(decodeURIComponent(m[1]));
                if (o && o.v === VERSION) return o;
            }
        } catch (e) { /* cookie ilegible: se vuelve a preguntar */ }
        return null;
    }

    function escribir(prefs) {
        var o = { v: VERSION, ts: new Date().toISOString() };
        CATS.forEach(function (c) { o[c] = !!prefs[c]; });
        var seguro = location.protocol === 'https:' ? '; Secure' : '';
        document.cookie = COOKIE + '=' + encodeURIComponent(JSON.stringify(o)) +
            '; Max-Age=31536000; Path=/; SameSite=Lax' + seguro;
        return o;
    }

    // Activa solo lo que el usuario permitió
    function activar(prefs) {
        document.querySelectorAll('script[type="text/plain"][data-consent]').forEach(function (el) {
            if (!prefs[el.getAttribute('data-consent')] || el.dataset.activado) return;
            el.dataset.activado = '1';
            var s = document.createElement('script');
            Array.prototype.forEach.call(el.attributes, function (a) {
                if (a.name !== 'type' && a.name !== 'data-consent' && a.name !== 'data-activado') s.setAttribute(a.name, a.value);
            });
            s.text = el.text;
            el.parentNode.insertBefore(s, el.nextSibling);
        });
        document.querySelectorAll('iframe[data-consent][data-consent-src]').forEach(function (el) {
            if (!prefs[el.getAttribute('data-consent')]) return;
            if (!el.getAttribute('src')) el.setAttribute('src', el.getAttribute('data-consent-src'));
            el.hidden = false;
            var ph = el.parentNode.querySelector('[data-consent-placeholder]');
            if (ph) ph.hidden = true;
        });
    }

    function mostrarBanner(v) { if (banner) banner.hidden = !v; }

    function abrirConfig() {
        if (!modal) return;
        var p = leer() || {};
        CATS.forEach(function (c) {
            var i = document.getElementById('cookie-' + c);
            if (i) i.checked = !!p[c];
        });
        mostrarBanner(false);
        modal.hidden = false;
        document.body.style.overflow = 'hidden';
        var primero = modal.querySelector('input:not([disabled])');
        if (primero) primero.focus();
    }

    function cerrarConfig() {
        if (!modal) return;
        modal.hidden = true;
        document.body.style.overflow = '';
    }

    function guardar(prefs) {
        var antes = leer();
        var o = escribir(prefs);
        cerrarConfig();
        mostrarBanner(false);
        // Si retira un permiso que ya estaba activo, se recarga para descargar los scripts/contenidos de terceros.
        var retirado = antes && CATS.some(function (c) { return antes[c] && !o[c]; });
        if (retirado) { location.reload(); return; }
        activar(o);
    }

    function todas(valor) {
        var p = {};
        CATS.forEach(function (c) { p[c] = valor; });
        return p;
    }

    document.addEventListener('click', function (e) {
        var btn = e.target.closest('[data-cookie-action]');
        if (btn) {
            var a = btn.getAttribute('data-cookie-action');
            if (a === 'aceptar') guardar(todas(true));
            else if (a === 'rechazar') guardar(todas(false));
            else if (a === 'configurar') abrirConfig();
            else if (a === 'guardar') {
                var p = {};
                CATS.forEach(function (c) { var i = document.getElementById('cookie-' + c); p[c] = !!(i && i.checked); });
                guardar(p);
            }
            return;
        }
        if (e.target.closest('[data-cookie-settings]')) { abrirConfig(); return; }
        var g = e.target.closest('[data-consent-grant]');
        if (g) {
            var prev = leer() || todas(false);
            prev[g.getAttribute('data-consent-grant')] = true;
            guardar(prev);
        }
    });

    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape' && modal && !modal.hidden) {
            cerrarConfig();
            if (!leer()) mostrarBanner(true);
        }
    });
    if (modal) modal.addEventListener('click', function (e) {
        if (e.target === modal) { cerrarConfig(); if (!leer()) mostrarBanner(true); }
    });

    var inicial = leer();
    if (inicial) activar(inicial);
    else mostrarBanner(true);

    window.CJConsent = {
        get: function () { var p = leer(); return p ? { analitica: p.analitica, publicidad: p.publicidad, externos: p.externos } : null; },
        open: abrirConfig,
        grant: function (cat) { var p = leer() || todas(false); p[cat] = true; guardar(p); }
    };
})();
