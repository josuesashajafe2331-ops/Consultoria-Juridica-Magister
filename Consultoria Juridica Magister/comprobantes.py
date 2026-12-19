"""
Comprobantes de pago electrónicos (SUNAT / D.L. 1729) — validación y puntos de integración.

Este módulo NO emite comprobantes por sí mismo: valida los datos del cliente, calcula el IGV
y deja "hooks" listos para conectar un PSE/OSE o la emisión directa vía SUNAT.

Para integrar un proveedor real:
  1. Cree una clase que herede de ProveedorComprobantes (ver ejemplo al final).
  2. Regístrela en PROVEEDORES.
  3. Defina COMPROBANTES_PROVEEDOR=<nombre> en las variables de entorno.
"""
import logging
import os
import re
from decimal import ROUND_HALF_UP, Decimal

from empresa import IGV_TASA, ruc_valido

log = logging.getLogger(__name__)

# Boleta de venta: a partir de este monto es obligatorio identificar al adquirente (DNI y nombre).
UMBRAL_BOLETA_IDENTIFICADA = Decimal("700.00")

DNI_RE = re.compile(r"^\d{8}$")

TIPOS_COMPROBANTE = {
    "boleta": "Boleta de Venta Electrónica",
    "factura": "Factura Electrónica",
}
METODOS_PAGO = {
    "pasarela": "Tarjeta / pasarela de pagos",
    "transferencia": "Transferencia bancaria",
    "yape_plin": "Yape / Plin",
}


def d2(valor) -> Decimal:
    return Decimal(str(valor)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def desglosar_igv(total_con_igv) -> dict:
    """Los precios del sitio ya incluyen IGV (18 %): devuelve base imponible, IGV y total."""
    total = d2(total_con_igv)
    base = d2(total / (1 + Decimal(str(IGV_TASA))))
    return {"base": base, "igv": total - base, "total": total}


def formato_soles(valor) -> str:
    return "S/ {:,.2f}".format(d2(valor))


def validar_datos_comprobante(form, total) -> tuple[dict, str | None]:
    """
    Valida el bloque 'comprobante' de un formulario de pago.
    Devuelve (datos_limpios, error). Si error no es None, los datos no deben guardarse.
    """
    tipo = (form.get("comprobante_tipo") or "").strip()
    if tipo not in TIPOS_COMPROBANTE:
        return {}, "Seleccione el tipo de comprobante (boleta o factura)."

    total = d2(total)
    email = (form.get("comprobante_email") or "").strip()
    if not re.match(r"^[^\s@]+@[^\s@]+\.[^\s@]+$", email):
        return {}, "Ingrese el correo electrónico donde enviaremos su comprobante."

    if tipo == "factura":
        ruc = re.sub(r"\s", "", form.get("factura_ruc") or "")
        razon = (form.get("factura_razon_social") or "").strip()
        domicilio = (form.get("factura_domicilio") or "").strip()
        if not ruc_valido(ruc):
            return {}, "El RUC no es válido: debe tener 11 dígitos, iniciar en 10 o 20 y ser un RUC real."
        if len(razon) < 3:
            return {}, "Ingrese la razón social para la factura."
        return {
            "tipo": "factura", "doc_tipo": "RUC", "doc_numero": ruc,
            "nombre": razon[:200], "domicilio": domicilio[:250], "email": email[:150],
        }, None

    # Boleta
    dni = re.sub(r"\s", "", form.get("boleta_dni") or "")
    nombre = (form.get("boleta_nombre") or "").strip()
    obligatorio = total > UMBRAL_BOLETA_IDENTIFICADA
    if obligatorio and (not DNI_RE.match(dni) or len(nombre) < 3):
        return {}, (
            "Para boletas mayores a S/ 700 es obligatorio indicar el DNI (8 dígitos) y el nombre completo."
        )
    if dni and not DNI_RE.match(dni):
        return {}, "El DNI debe tener 8 dígitos."
    if dni and len(nombre) < 3:
        return {}, "Ingrese su nombre completo junto con el DNI."
    return {
        "tipo": "boleta", "doc_tipo": "DNI" if dni else "SIN DOC", "doc_numero": dni or "00000000",
        "nombre": nombre[:200] or "CLIENTES VARIOS", "domicilio": "", "email": email[:150],
    }, None


# ----------------------------------------------------------------------------------------------
# Hooks de integración con PSE / OSE / SUNAT
# ----------------------------------------------------------------------------------------------
class ProveedorComprobantes:
    """Interfaz que debe implementar el PSE/OSE (o la emisión directa SUNAT-SEE)."""

    nombre = "base"

    def emitir(self, reserva) -> dict:
        """Debe devolver {'serie_numero': 'B001-00000001', 'referencia': '<id del proveedor>', 'estado': 'emitido'}."""
        raise NotImplementedError

    def enviar(self, reserva) -> bool:
        """Envía el PDF/XML al correo del cliente. Devuelve True si se envió."""
        raise NotImplementedError


class ProveedorPendiente(ProveedorComprobantes):
    """Proveedor por defecto: no emite nada; deja el comprobante en 'pendiente_emision'."""

    nombre = "pendiente"

    def emitir(self, reserva) -> dict:
        log.info("Comprobante %s de la reserva %s queda pendiente de emisión (sin PSE/OSE configurado).",
                 reserva.comprobante_tipo, reserva.id)
        return {"serie_numero": "", "referencia": "", "estado": "pendiente_emision"}

    def enviar(self, reserva) -> bool:
        return False


PROVEEDORES = {"pendiente": ProveedorPendiente}
# Ejemplo (cuando exista el contrato con el PSE/OSE):
# class ProveedorNubefact(ProveedorComprobantes):
#     nombre = "nubefact"
#     def emitir(self, reserva): ...   # POST al API del PSE con serie, numeración, IGV 18 %, adquirente
#     def enviar(self, reserva): ...
# PROVEEDORES["nubefact"] = ProveedorNubefact


def obtener_proveedor() -> ProveedorComprobantes:
    nombre = os.getenv("COMPROBANTES_PROVEEDOR", "pendiente").strip().lower()
    clase = PROVEEDORES.get(nombre)
    if not clase:
        log.warning("COMPROBANTES_PROVEEDOR=%s no está registrado; se usa 'pendiente'.", nombre)
        clase = ProveedorPendiente
    return clase()


def emitir_comprobante(reserva) -> dict:
    """Llamar cuando el pago pase a 'pagado' (webhook de la pasarela o confirmación manual)."""
    return obtener_proveedor().emitir(reserva)


def enviar_comprobante(reserva) -> bool:
    return obtener_proveedor().enviar(reserva)
