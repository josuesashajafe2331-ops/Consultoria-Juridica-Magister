"""Catálogo de áreas de práctica y servicios jurídicos (página /asesoria).

Cada área tiene servicios con su descripción y lo que incluye. El botón
"Consultar este servicio" lleva a /contacto con el área y el servicio
elegidos; el mensaje se arma en el servidor a partir de este catálogo.
"""
import re
import unicodedata


def _slug(texto):
    texto = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", texto.lower()).strip("-")


_AREAS = [
    {
        "titulo": "Materia Constitucional",
        "descripcion": "Interponemos hábeas corpus, amparo, hábeas data y acciones de inconstitucionalidad para proteger su libertad, su propiedad y sus derechos fundamentales ante el Tribunal Constitucional y el Poder Judicial.",
        "imagen": "img/materias/constitucional.jpg",
        "resumen": "Defendemos sus derechos fundamentales frente a abusos de autoridad y normas que los vulneren.",
        "etiqueta": "Derecho Público",
        "contacto": "Constitucional",
        "icono": "scale",
        "servicios": [
            ("Acción de Habeas Corpus",
             "Proceso de urgencia para proteger la libertad personal frente a detenciones, restricciones o amenazas arbitrarias.",
             ["Evaluación inmediata del caso", "Redacción y presentación de la demanda", "Seguimiento hasta la sentencia"]),
            ("Acción de Habeas Data",
             "Permite acceder, corregir, actualizar o suprimir información personal que obre en entidades públicas o privadas.",
             ["Solicitud previa de información", "Demanda de habeas data", "Defensa de su derecho a la intimidad y a la información"]),
            ("Acción de Amparo",
             "Protección frente a actos u omisiones que vulneren derechos constitucionales distintos a la libertad personal.",
             ["Análisis de la vulneración", "Demanda de amparo y medidas cautelares", "Patrocinio en todas las instancias"]),
            ("Acción de Inconstitucionalidad",
             "Demanda ante el Tribunal Constitucional contra normas con rango de ley que contravengan la Constitución.",
             ["Estudio de legitimación y plazos", "Fundamentación constitucional", "Patrocinio ante el Tribunal Constitucional"]),
            ("Acción de Incumplimiento",
             "Proceso para exigir que una autoridad cumpla una norma legal o un acto administrativo firme.",
             ["Requerimiento previo (carta notarial)", "Demanda de cumplimiento", "Seguimiento de la ejecución de la sentencia"]),
        ],
    },
    {
        "titulo": "Materia Civil y Familia",
        "descripcion": "Le representamos en contratos, divorcios, pensión de alimentos, tenencia, sucesiones, desalojos y reivindicación de bienes, con una estrategia clara para cuidar su familia y su patrimonio.",
        "imagen": "img/materias/civil-familia.jpg",
        "resumen": "Acompañamos sus asuntos de familia, herencias y bienes con orientación clara y cercana.",
        "etiqueta": "Derecho Privado",
        "contacto": "Civil y Familia",
        "icono": "home",
        "servicios": [
            ("Derecho Real y de Familia",
             "Asesoría en propiedad, posesión, derechos sobre bienes y en los distintos asuntos del derecho de familia.",
             ["Revisión de documentos y títulos", "Estrategia legal del caso", "Demandas y defensa en proceso"]),
            ("Divorcio o Separación Convencional y Ulterior",
             "Disolución del vínculo matrimonial de mutuo acuerdo o por causal, con la debida liquidación de bienes.",
             ["Convenio sobre hijos, alimentos y bienes", "Trámite judicial o ante notaría/municipalidad según el caso", "Liquidación de la sociedad de gananciales"]),
            ("Procesos de Violencia Familiar",
             "Defensa y orientación a víctimas de violencia, incluyendo la solicitud de medidas de protección.",
             ["Denuncia y medidas de protección", "Acompañamiento en audiencias", "Coordinación con las instancias competentes"]),
            ("Tenencia y Custodia del Menor",
             "Procesos para definir con quién vivirá el menor y cómo se organizará el régimen de visitas.",
             ["Régimen de visitas y tenencia compartida", "Alimentos para los hijos", "Representación en conciliación y proceso judicial"]),
            ("Patria Potestad, Suspensión y Otorgamiento",
             "Trámites sobre el ejercicio, suspensión, pérdida o atribución de la patria potestad respecto de los hijos.",
             ["Evaluación del interés superior del niño", "Demanda o contestación", "Patrocinio hasta sentencia"]),
            ("Nulidad de Matrimonio y Sucesiones",
             "Demandas de nulidad de matrimonio, y trámite de herencias, declaratoria de herederos y particiones.",
             ["Análisis de causales y legitimidad", "Sucesión judicial y reparto de bienes", "Defensa de los derechos del heredero"]),
        ],
    },
    {
        "titulo": "Materia Penal",
        "descripcion": "Asumimos su defensa desde la investigación fiscal hasta el juicio oral y los recursos de apelación y casación. También patrocinamos a víctimas y querellantes.",
        "imagen": "img/materias/penal.jpg",
        "resumen": "Defensa técnica y patrocinio de víctimas en todas las etapas del proceso penal.",
        "etiqueta": "Litigación Penal",
        "contacto": "Penal",
        "icono": "shield",
        "servicios": [
            ("Delitos de Corrupción de Funcionarios",
             "Defensa técnica en investigaciones y procesos por delitos cometidos contra la administración pública.",
             ["Defensa en investigación preparatoria", "Estrategia en juicio oral", "Recursos y apelaciones"]),
            ("Delitos contra el Honor",
             "Querellas y defensa en casos de injuria, calumnia y difamación.",
             ["Evaluación de pruebas", "Querella o defensa del querellado", "Conciliación y proceso"]),
            ("Delitos contra la Confianza y la Buena Fe en los Negocios",
             "Patrocinio en procesos por delitos que afectan la confianza en las relaciones comerciales.",
             ["Revisión de contratos y documentos", "Denuncia o defensa", "Reparación civil"]),
            ("Delitos contra el Patrimonio",
             "Hurto, robo, estafa, apropiación ilícita, fraude, extorsión y usurpación: denuncia, defensa y reparación del daño.",
             ["Denuncia y seguimiento fiscal", "Defensa del imputado", "Reparación civil"]),
            ("Delitos contra la Vida, el Cuerpo y la Salud",
             "Defensa y patrocinio de víctimas en procesos por lesiones, homicidio y otros delitos contra la integridad.",
             ["Atención inmediata en comisaría y fiscalía", "Defensa o actoría civil", "Representación en audiencias"]),
        ],
    },
    {
        "titulo": "Materia Laboral",
        "descripcion": "Gestionamos el pago de beneficios sociales, la reposición por despido arbitrario, las pensiones ONP y AFP, y le defendemos ante SUNAFIL y el Poder Judicial.",
        "imagen": "img/materias/laboral.jpg",
        "resumen": "Hacemos valer sus derechos laborales, beneficios sociales y pensiones.",
        "etiqueta": "Relaciones Laborales",
        "contacto": "Laboral",
        "icono": "briefcase",
        "servicios": [
            ("Reclamos de Pensiones en el Sistema Privado (AFP) y Público (ONP)",
             "Gestión de reclamos y trámites para acceder o corregir su pensión en el SPP o el SNP.",
             ["Revisión de aportes y años de servicio", "Reclamos administrativos", "Demanda judicial si corresponde"]),
            ("Jubilación Ordinaria y Anticipada",
             "Orientación y trámite para acceder a su jubilación cumpliendo los requisitos de ley.",
             ["Verificación de requisitos", "Armado del expediente", "Seguimiento ante la entidad"]),
            ("Pago de Beneficios Sociales y Liquidaciones",
             "Reclamo del pago de CTS, gratificaciones, vacaciones y demás beneficios pendientes.",
             ["Revisión de su liquidación", "Cálculo de lo adeudado", "Reclamo y demanda laboral"]),
            ("Reincorporación Laboral e Indemnización por Despido Arbitrario",
             "Defensa frente a despidos injustificados, con pedido de reposición o indemnización.",
             ["Evaluación del despido", "Demanda de reposición o indemnización", "Patrocinio en todas las instancias"]),
            ("Conciliación e Inspección Laboral ante SUNAFIL y MTPE",
             "Representación en conciliaciones y procedimientos de inspección ante SUNAFIL y el Ministerio de Trabajo.",
             ["Solicitud de conciliación", "Atención de inspecciones", "Acuerdos y actas"]),
        ],
    },
    {
        "titulo": "Materia Notarial y Registral",
        "descripcion": "Realizamos escrituras públicas, sucesiones notariales, saneamiento físico-legal de predios e inscripciones, y subsanamos observaciones ante SUNARP para dar seguridad a su inmueble.",
        "imagen": "img/materias/notarial-registral.jpg",
        "resumen": "Damos seguridad jurídica a sus trámites ante notarías y Registros Públicos.",
        "etiqueta": "Seguridad Jurídica",
        "contacto": "Notarial y Registral",
        "icono": "stamp",
        "servicios": [
            ("Redacción de Minutas de Compraventa",
             "Elaboración de la minuta para formalizar la transferencia de inmuebles u otros bienes.",
             ["Revisión del estado legal del bien", "Redacción de la minuta", "Escritura pública e inscripción en Registros Públicos"]),
            ("Poderes por Carta, Poder Especial, General y Vía Consular",
             "Otorgamiento de poderes para que otra persona lo represente, en el país o desde el extranjero.",
             ["Definición de facultades", "Poder en notaría o consulado", "Inscripción registral"]),
            ("Rectificación de Partidas y Sucesión Intestada",
             "Corrección de errores en partidas y trámite de sucesión cuando no hay testamento.",
             ["Rectificación administrativa o judicial", "Solicitud de sucesión intestada", "Inscripción en SUNARP"]),
            ("Permiso de Viaje de Menor al Extranjero y Cartas Notariales",
             "Autorización de viaje para menores y elaboración de cartas notariales con valor probatorio.",
             ["Permiso notarial de viaje", "Redacción de cartas notariales", "Trámite completo en notaría"]),
            ("Prescripción Adquisitiva Notarial de Bienes Inmuebles",
             "Reconocimiento de la propiedad de un inmueble por posesión prolongada, por vía notarial.",
             ["Evaluación de los requisitos de posesión", "Trámite ante notaría", "Inscripción registral"]),
            ("Divorcio Municipal/Notarial y Reconocimiento de Unión de Hecho",
             "Divorcio por vía municipal o notarial y reconocimiento de la unión de hecho.",
             ["Verificación de requisitos", "Redacción de solicitudes", "Inscripción en Registros Públicos"]),
            ("Actas de Junta de Accionistas, Fusión, Aumento de Capital y Adopciones",
             "Formalización de actos societarios ante notaría y trámites de adopción.",
             ["Redacción de actas y acuerdos", "Escrituras públicas", "Inscripción registral"]),
        ],
    },
    {
        "titulo": "Corporativo, Empresarial y Concursal",
        "descripcion": "Constituimos empresas, redactamos contratos y cuidamos el gobierno corporativo. También negociamos con acreedores en procesos concursales y defendemos a su empresa en arbitrajes y ante SUNAT e INDECOPI.",
        "imagen": "img/materias/corporativo.jpg",
        "resumen": "Asesoramos a su empresa desde su constitución hasta su reestructuración.",
        "etiqueta": "Derecho de los Negocios",
        "contacto": "Corporativo y Empresarial",
        "icono": "building",
        "servicios": [
            ("Constitución de Empresas: S.A.C., E.I.R.L., Corporaciones y Consorcios",
             "Creación de la empresa con la estructura societaria más conveniente para su negocio.",
             ["Elección del tipo de sociedad", "Minuta, escritura e inscripción", "Obtención de RUC"]),
            ("Liquidación de Empresas ante INDECOPI y el Poder Judicial",
             "Disolución y liquidación ordenada de la empresa, por vía administrativa o judicial.",
             ["Análisis de la situación de la empresa", "Trámite de liquidación", "Cierre registral"]),
            ("Reestructuración Patrimonial y Empresarial",
             "Reorganización de deudas y operación de la empresa para recuperar su viabilidad.",
             ["Diagnóstico financiero-legal", "Plan de reestructuración", "Negociación con acreedores"]),
            ("Concurso de Acreedores y Deudores",
             "Representación de deudores o acreedores en procedimientos concursales ante INDECOPI.",
             ["Presentación o reconocimiento de créditos", "Participación en juntas", "Defensa de sus intereses"]),
            ("Aumento, Reducción de Capital y Transferencia de Acciones",
             "Modificaciones del capital social y cambios en la titularidad de las acciones.",
             ["Acuerdos societarios", "Escrituras públicas", "Inscripción en Registros Públicos"]),
            ("Asesoramiento en Comercio Exterior (Importación y Exportación)",
             "Orientación legal en operaciones aduaneras y contratos de comercio internacional.",
             ["Régimen aduanero aplicable", "Contratos internacionales", "Gestión ante SUNAT-Aduanas"]),
        ],
    },
]

AREAS = []
for _i, _a in enumerate(_AREAS):
    _slug_area = _slug(_a["titulo"])
    servicios = []
    for _j, (titulo, desc, incluye) in enumerate(_a["servicios"]):
        servicios.append({
            "id": f"{_slug_area}-{_j}",
            "idx": _j,
            "titulo": titulo,
            "descripcion": desc,
            "incluye": incluye,
        })
    AREAS.append({**_a, "id": _slug_area, "idx": _i, "servicios": servicios})


def buscar(area_idx, serv_idx):
    """Devuelve (area, servicio) o (None, None) si los índices no son válidos."""
    try:
        area = AREAS[int(area_idx)]
        serv = area["servicios"][int(serv_idx)] if serv_idx not in (None, "") else None
        return area, serv
    except (ValueError, IndexError, TypeError):
        return None, None


def mensaje_consulta(area, serv):
    if serv:
        return (f"Hola, quisiera recibir información sobre el servicio «{serv['titulo']}» "
                f"({area['titulo']}). Me gustaría conocer los requisitos, el procedimiento, "
                f"los plazos y los honorarios. Quedo atento a su respuesta. Gracias.")
    return (f"Hola, quisiera recibir información sobre sus servicios en {area['titulo']}. "
            f"Quedo atento a su respuesta. Gracias.")
