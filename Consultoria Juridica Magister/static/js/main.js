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

// Selección rápida de trámite en asesoría
document.querySelectorAll('.btn-select-tramite').forEach(btn => {
    btn.addEventListener('click', () => {
        const select = document.getElementById('tramite');
        const form = document.getElementById('solicitar');
        if (select && form) {
            select.value = btn.getAttribute('data-tramite');
            form.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
    });
});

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
