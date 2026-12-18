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
        "titulo": "Especialidad Constitucional",
        "concepto": "El Derecho Constitucional protege los derechos fundamentales de toda persona frente a actos del Estado o de particulares que los amenacen o vulneren. Sus procesos (hábeas corpus, amparo, hábeas data, cumplimiento e inconstitucionalidad) son vías rápidas y especiales que se resuelven ante el Poder Judicial y el Tribunal Constitucional.",
        "descripcion": "Hábeas corpus, amparo y acciones de inconstitucionalidad para proteger sus derechos fundamentales.",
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
        "titulo": "Especialidad Civil y Familia",
        "concepto": "El Derecho Civil regula las relaciones entre personas y sus bienes: propiedad, contratos, herencias y obligaciones. El Derecho de Familia se ocupa del matrimonio, los hijos, los alimentos, la tenencia y la protección de los miembros de la familia.",
        "descripcion": "Contratos, divorcios, alimentos, tenencia, sucesiones y desalojos para cuidar su familia y patrimonio.",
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
        "titulo": "Especialidad Penal",
        "concepto": "El Derecho Penal define los delitos y las penas, y el proceso penal es el camino por el que el Estado investiga y juzga a quien se acusa de cometerlos. La defensa protege al investigado o acusado, y el patrocinio acompaña a la víctima para que se sancione al responsable y se repare el daño.",
        "descripcion": "Defensa desde la investigación fiscal hasta el juicio oral y la casación, y patrocinio de víctimas.",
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
        "titulo": "Especialidad Laboral",
        "concepto": "El Derecho Laboral regula la relación entre trabajadores y empleadores: contratos, remuneraciones, beneficios sociales, despidos y seguridad social. Busca equilibrar esa relación y garantizar condiciones de trabajo justas y el acceso a una pensión.",
        "descripcion": "Beneficios sociales, reposición por despido arbitrario, pensiones y defensa ante SUNAFIL.",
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
        "titulo": "Especialidad Notarial y Registral",
        "concepto": "El Derecho Notarial da fe pública a actos y contratos mediante escrituras, actas y poderes ante notario. El Derecho Registral los inscribe en Registros Públicos (SUNARP) para que sean oponibles frente a terceros y den seguridad jurídica a la propiedad y a las personas jurídicas.",
        "descripcion": "Escrituras públicas, sucesiones notariales y saneamiento de predios ante SUNARP.",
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
        "titulo": "Especialidad Corporativo, Empresarial y Concursal",
        "concepto": "Esta materia comprende la vida jurídica de la empresa: su constitución, funcionamiento, gobierno corporativo, contratos y operaciones societarias. También incluye el Derecho Concursal, que ordena la reestructuración o salida del mercado de empresas con dificultades de pago.",
        "descripcion": "Constitución de empresas, contratos, gobierno corporativo y procesos concursales.",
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

CONCEPTOS_SERVICIOS = {
    "Acción de Habeas Corpus":
        "El hábeas corpus es una garantía constitucional que protege la libertad personal y los derechos conexos. Procede cuando una persona es detenida, amenazada o restringida en su libertad sin respaldo legal, y el juez debe pronunciarse con carácter urgente.",
    "Acción de Habeas Data":
        "El hábeas data protege el derecho de acceso a la información pública y la autodeterminación sobre los datos personales. Permite pedir que se entregue, rectifique, actualice o elimine información que una entidad pública o privada tenga sobre usted.",
    "Acción de Amparo":
        "El amparo es el proceso constitucional que protege derechos fundamentales como el trabajo, la propiedad, el debido proceso o la libertad de expresión, cuando son vulnerados por una acción u omisión de una autoridad, funcionario o persona. No protege la libertad individual, que corresponde al hábeas corpus.",
    "Acción de Inconstitucionalidad":
        "Es un proceso que se interpone ante el Tribunal Constitucional para que declare la invalidez de una norma con rango de ley (leyes, decretos legislativos, ordenanzas, entre otras) que contradiga la Constitución, sea por el fondo o por la forma.",
    "Acción de Incumplimiento":
        "Conocida como proceso de cumplimiento, sirve para obligar a una autoridad o funcionario renuente a acatar una norma legal o ejecutar un acto administrativo firme. Antes de demandar debe haberse requerido por escrito el cumplimiento.",
    "Derecho Real y de Familia":
        "El derecho real regula el poder directo de una persona sobre un bien (propiedad, posesión, usufructo, hipoteca, entre otros). El derecho de familia regula el matrimonio, la unión de hecho, el parentesco y las relaciones entre padres e hijos.",
    "Divorcio o Separación Convencional y Ulterior":
        "El divorcio pone fin al vínculo matrimonial. Es convencional cuando ambos cónyuges lo acuerdan, y ulterior cuando se solicita luego de una separación de cuerpos. Se resuelven también los temas de hijos, alimentos y bienes.",
    "Procesos de Violencia Familiar":
        "Son los procedimientos para proteger a las personas que sufren violencia física, psicológica, sexual o económica dentro del entorno familiar. Incluyen la solicitud de medidas de protección inmediatas y la sanción a quien ejerce la violencia.",
    "Tenencia y Custodia del Menor":
        "La tenencia define con cuál de los padres vivirá el menor y cómo se organiza el régimen de visitas para el otro. Toda decisión se toma priorizando el interés superior del niño, niña o adolescente.",
    "Patria Potestad, Suspensión y Otorgamiento":
        "La patria potestad es el conjunto de deberes y derechos de los padres para cuidar, educar y representar a sus hijos menores. Puede suspenderse, extinguirse o atribuirse a otra persona por decisión judicial cuando el interés del menor lo requiere.",
    "Nulidad de Matrimonio y Sucesiones":
        "La nulidad de matrimonio declara que un matrimonio es inválido por una causal prevista en la ley. La sucesión es el trámite por el que, al fallecer una persona, sus bienes, derechos y obligaciones pasan a sus herederos mediante la declaratoria de herederos y la partición.",
    "Delitos de Corrupción de Funcionarios":
        "Son los delitos cometidos por funcionarios o servidores públicos, o con su participación, que afectan el correcto funcionamiento de la administración pública, como el cohecho, el peculado o la colusión.",
    "Delitos contra el Honor":
        "Protegen la reputación y la dignidad de las personas. Comprenden la injuria (ofender), la calumnia (atribuir falsamente un delito) y la difamación (divulgar hechos que dañan la reputación ante varias personas).",
    "Delitos contra la Confianza y la Buena Fe en los Negocios":
        "Son conductas que quiebran la confianza que sostiene las relaciones comerciales, como el abuso de facultades o actos de administración fraudulenta en el ámbito de los negocios y de las empresas.",
    "Delitos contra el Patrimonio":
        "Sancionan los ataques contra los bienes de una persona: hurto, robo, estafa, apropiación ilícita, extorsión, usurpación, entre otros. Además de la pena, se busca que se repare el daño económico a la víctima.",
    "Delitos contra la Vida, el Cuerpo y la Salud":
        "Son los delitos que afectan la integridad de las personas, como el homicidio, las lesiones y otras conductas que ponen en peligro la vida o la salud. Exigen una atención inmediata desde la denuncia y la recolección de pruebas.",
    "Reclamos de Pensiones en el Sistema Privado (AFP) y Público (ONP)":
        "Son los reclamos para acceder a una pensión o corregirla, ya sea en el Sistema Privado de Pensiones (AFP) o en el Sistema Nacional de Pensiones (ONP). Se revisan aportes, años de servicio y requisitos de cada régimen.",
    "Jubilación Ordinaria y Anticipada":
        "La jubilación ordinaria se obtiene al cumplir la edad y los aportes que exige el régimen pensionario. La jubilación anticipada permite acceder a la pensión antes de la edad legal si se cumplen condiciones especiales, como ciertos años de aporte o la situación de desempleo.",
    "Pago de Beneficios Sociales y Liquidaciones":
        "Los beneficios sociales son los derechos económicos del trabajador, como la CTS, las gratificaciones, las vacaciones y la participación en utilidades. La liquidación es el cálculo final de todo lo que el empleador debe pagar al terminar la relación laboral.",
    "Reincorporación Laboral e Indemnización por Despido Arbitrario":
        "Cuando el despido no tiene causa justa o no sigue el procedimiento legal, el trabajador puede pedir su reposición en el puesto o una indemnización. La vía y el monto dependen del tipo de despido y del régimen laboral.",
    "Conciliación e Inspección Laboral ante SUNAFIL y MTPE":
        "La conciliación es una vía rápida para resolver un conflicto laboral con apoyo del Ministerio de Trabajo (MTPE). La inspección laboral, a cargo de SUNAFIL, verifica el cumplimiento de las normas de trabajo y puede imponer sanciones.",
    "Redacción de Minutas de Compraventa":
        "La minuta es el documento, redactado y firmado por un abogado, que contiene el acuerdo de las partes para transferir un bien. Sirve de base para elevarlo a escritura pública ante notario e inscribir la transferencia en Registros Públicos.",
    "Poderes por Carta, Poder Especial, General y Vía Consular":
        "El poder es el acto por el que una persona autoriza a otra a representarla. Puede ser por carta (ante la entidad), especial (para un acto concreto) o general (para varios actos), y desde el extranjero se otorga ante el consulado.",
    "Rectificación de Partidas y Sucesión Intestada":
        "La rectificación corrige errores en actas o partidas de registro, como nombres o fechas. La sucesión intestada es el trámite de herencia que se realiza cuando la persona fallecida no dejó testamento.",
    "Permiso de Viaje de Menor al Extranjero y Cartas Notariales":
        "El permiso de viaje es la autorización notarial de los padres para que un menor salga del país. La carta notarial es una comunicación formal entregada por notario, que deja constancia de su contenido y de su recepción.",
    "Prescripción Adquisitiva Notarial de Bienes Inmuebles":
        "Es el modo de adquirir la propiedad de un inmueble por haberlo poseído de manera continua, pacífica y pública durante el plazo que fija la ley. Puede tramitarse ante notario, sin necesidad de un juicio, si no hay oposición.",
    "Divorcio Municipal/Notarial y Reconocimiento de Unión de Hecho":
        "El divorcio municipal o notarial permite disolver el matrimonio de común acuerdo sin ir al Poder Judicial, cuando se cumplen los requisitos. El reconocimiento de unión de hecho declara la convivencia estable como fuente de derechos y de una sociedad de bienes.",
    "Actas de Junta de Accionistas, Fusión, Aumento de Capital y Adopciones":
        "Son actos que se formalizan con intervención notarial: actas de junta de accionistas que registran decisiones de la sociedad, fusiones entre empresas, aumentos de capital y trámites de adopción conforme a la ley.",
    "Constitución de Empresas: S.A.C., E.I.R.L., Corporaciones y Consorcios":
        "Es el proceso legal para crear una empresa y darle personalidad jurídica. Cada forma (S.A.C., E.I.R.L., sociedad anónima, consorcio) tiene reglas distintas sobre socios, capital, responsabilidad y administración.",
    "Liquidación de Empresas ante INDECOPI y el Poder Judicial":
        "La liquidación es el proceso ordenado para disolver una empresa: se cobran sus créditos, se pagan sus deudas y se reparte el remanente. Puede hacerse por la vía concursal ante INDECOPI o ante el Poder Judicial, según el caso.",
    "Reestructuración Patrimonial y Empresarial":
        "Es el procedimiento por el que una empresa con dificultades de pago reorganiza sus deudas y su operación, mediante un plan acordado con sus acreedores, para seguir funcionando.",
    "Concurso de Acreedores y Deudores":
        "Es el procedimiento concursal ante INDECOPI en el que se reconocen las deudas de un deudor insolvente y se decide cómo se pagarán a los acreedores, ya sea mediante un plan de reestructuración o la liquidación.",
    "Aumento, Reducción de Capital y Transferencia de Acciones":
        "El capital social puede aumentarse o reducirse por acuerdo de la junta de accionistas, y las acciones pueden transferirse entre socios o a terceros. Estos actos deben formalizarse e inscribirse para que surtan efectos frente a terceros.",
    "Asesoramiento en Comercio Exterior (Importación y Exportación)":
        "Es la orientación legal en operaciones de importación y exportación: régimen aduanero aplicable, contratos internacionales, cumplimiento de normas y gestión ante SUNAT-Aduanas.",
}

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
            "concepto": CONCEPTOS_SERVICIOS.get(titulo, desc),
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
