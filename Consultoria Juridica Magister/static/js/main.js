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
