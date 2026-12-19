"""
Datos oficiales de la empresa y utilidades legales (una sola fuente de verdad).

Todo texto legal, footer, Libro de Reclamaciones y comprobantes leen de aquí.
Los valores pueden sobrescribirse con variables de entorno (Render > Environment).
"""
import os

EMPRESA = {
    "razon_social": os.getenv("EMPRESA_RAZON_SOCIAL", "Consultoría Jurídica Magister Saraya S.A.C."),
    "nombre_corto": "Magister Saraya",          # para espacios reducidos (chat, mensajes automáticos)
    "ruc": os.getenv("EMPRESA_RUC", "20616797337"),
    "direccion": os.getenv("EMPRESA_DIRECCION", "Jr. Carabaya 1128, Oficina 216, Cercado de Lima, Perú"),
    "email": os.getenv("EMPRESA_EMAIL", "estudiomagister1@gmail.com"),
    "email_arco": os.getenv("EMPRESA_EMAIL_ARCO", "estudiomagister1@gmail.com"),
    "telefono": os.getenv("EMPRESA_TELEFONO", "+51 970 878 920"),
    "telefono_tel": "+51970878920",
    "whatsapp_url": "https://wa.me/51970878920",
    "regimen": "Persona jurídica (3.ª categoría)",
    # Pendiente de configuración manual: número de inscripción del banco de datos ante la ANPD.
    "anpd_registro": os.getenv("ANPD_REGISTRO", ""),
}

# Versión de los textos legales: se guarda junto a cada consentimiento como prueba.
VERSION_LEGAL = "2026-12"
FECHA_LEGAL = "19 de diciembre de 2026"

IGV_TASA = 0.18


def ruc_valido(ruc: str) -> bool:
    """RUC peruano: 11 dígitos, inicia en 10, 15, 17 o 20 y cumple el dígito verificador (módulo 11)."""
    if not ruc or not ruc.isdigit() or len(ruc) != 11:
        return False
    if ruc[:2] not in ("10", "15", "17", "20"):
        return False
    pesos = (5, 4, 3, 2, 7, 6, 5, 4, 3, 2)
    suma = sum(int(d) * p for d, p in zip(ruc[:10], pesos))
    verificador = (11 - suma % 11) % 10
    return verificador == int(ruc[10])


if not ruc_valido(EMPRESA["ruc"]) or not EMPRESA["ruc"].startswith("20"):
    # No se detiene la aplicación, pero queda registrado para que se corrija.
    import logging
    logging.getLogger(__name__).warning(
        "El RUC de la empresa (%s) no es un RUC de persona jurídica válido (11 dígitos, inicia en 20).",
        EMPRESA["ruc"],
    )
