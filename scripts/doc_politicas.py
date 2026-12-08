"""Políticas internas de Todo Clima S.L. (empresa ficticia).

Documentos de longitud MEDIA: justifican chunks de tamaño MEDIO.
La política de vacaciones existe en dos versiones (v1 caducada y v2 vigente):
justifica el metadato "versión" y el filtro por versión vigente.
"""
from pdf_utils import construir_pdf

CAB = "Todo Clima S.L. — Documento interno · Recursos Humanos"


def _meta(codigo, version, vigencia, estado):
    return ("meta", [
        ["Código", codigo],
        ["Versión", version],
        ["Departamento", "Recursos Humanos"],
        ["Vigencia", vigencia],
        ["Estado", estado],
        ["Aprobado por", "Dirección de Personas"],
    ])


# ---------------------------------------------------------------- Vacaciones v1
def vacaciones_v1(ruta):
    b = [
        ("titulo", "Política de vacaciones"),
        ("sub", "Versión 1 — Documento sustituido por la versión 2"),
        _meta("POL-VAC-01", "1", "Del 01/01/2024 al 31/12/2025", "Sustituida (no vigente)"),
        ("h1", "1. Objeto y alcance"),
        ("p", "Esta política regula cómo se solicitan, se aprueban y se disfrutan las vacaciones del personal de "
              "Todo Clima S.L. Se aplica a todas las personas con contrato en la empresa, con independencia de su "
              "departamento, de su antigüedad o de su tipo de jornada."),
        ("h1", "2. Días de vacaciones"),
        ("p", "Cada persona tiene derecho a <b>22 días laborables de vacaciones al año</b>. En el primer año de "
              "trabajo, y en el año de la baja en la empresa, los días se calculan de forma proporcional al tiempo "
              "trabajado. Los sábados, los domingos y los festivos no se consideran días laborables."),
        ("h1", "3. Solicitud de vacaciones"),
        ("p", "Las vacaciones se solicitan a través del Portal del Empleado, con una antelación mínima de "
              "<b>15 días naturales</b> respecto a la fecha de inicio. La solicitud debe indicar la fecha de inicio, "
              "la fecha de fin y, si procede, el nombre de la persona que cubrirá las tareas durante la ausencia."),
        ("h1", "4. Aprobación"),
        ("p", "El responsable directo dispone de un máximo de <b>5 días laborables</b> para aprobar o rechazar la "
              "solicitud. Si pasado ese plazo no hay respuesta, la persona debe escalar la solicitud a Recursos Humanos. "
              "Las solicitudes se resuelven por orden de entrada y se tiene en cuenta la carga de trabajo de cada equipo."),
        ("h1", "5. Fraccionamiento"),
        ("p", "Las vacaciones se pueden dividir en un máximo de <b>3 periodos</b> al año. Al menos uno de los periodos "
              "debe ser de 10 días laborables consecutivos. No se pueden disfrutar más de 15 días laborables "
              "consecutivos durante los meses de julio y agosto."),
        ("h1", "6. Días no disfrutados"),
        ("p", "Los días no disfrutados antes del 31 de diciembre se pueden trasladar al año siguiente hasta el "
              "<b>31 de enero</b>. Pasada esa fecha, los días pendientes se pierden y no se compensan económicamente."),
        ("h1", "7. Periodos de especial actividad"),
        ("p", "Durante las campañas de calefacción (de octubre a diciembre) y de refrigeración (de junio a agosto) el "
              "departamento técnico puede limitar el número de personas de vacaciones a la vez. Esta limitación se "
              "comunica con al menos un mes de antelación."),
        ("h1", "8. Dudas"),
        ("p", "Las dudas sobre esta política se resuelven con el equipo de Recursos Humanos en rrhh@todoclima.example."),
    ]
    construir_pdf(ruta, CAB, "POL-VAC-01 · Versión 1 (no vigente)", b)


# ---------------------------------------------------------------- Vacaciones v2
def vacaciones_v2(ruta):
    b = [
        ("titulo", "Política de vacaciones"),
        ("sub", "Versión 2 — Versión vigente"),
        _meta("POL-VAC-02", "2", "Desde el 01/01/2026", "Vigente"),
        ("h1", "1. Objeto y alcance"),
        ("p", "Esta política regula cómo se solicitan, se aprueban y se disfrutan las vacaciones del personal de "
              "Todo Clima S.L. Sustituye a la versión 1 (POL-VAC-01) y se aplica a todas las personas con contrato "
              "en la empresa, con independencia de su departamento, de su antigüedad o de su tipo de jornada."),
        ("h1", "2. Días de vacaciones"),
        ("p", "Cada persona tiene derecho a <b>24 días laborables de vacaciones al año</b>. En el primer año de "
              "trabajo, y en el año de la baja en la empresa, los días se calculan de forma proporcional al tiempo "
              "trabajado. Los sábados, los domingos y los festivos no se consideran días laborables."),
        ("h1", "3. Solicitud de vacaciones"),
        ("p", "Las vacaciones se solicitan a través del Portal del Empleado, con una antelación mínima de "
              "<b>10 días naturales</b> respecto a la fecha de inicio. La solicitud debe indicar la fecha de inicio, "
              "la fecha de fin y, si procede, el nombre de la persona que cubrirá las tareas durante la ausencia."),
        ("h1", "4. Aprobación"),
        ("p", "El responsable directo dispone de un máximo de <b>3 días laborables</b> para aprobar o rechazar la "
              "solicitud. Si pasado ese plazo no hay respuesta, la solicitud se considera aprobada, salvo que el "
              "departamento técnico haya comunicado una limitación según el apartado 7."),
        ("h1", "5. Fraccionamiento"),
        ("p", "Las vacaciones se pueden dividir en un máximo de <b>4 periodos</b> al año. Al menos uno de los periodos "
              "debe ser de 10 días laborables consecutivos. No se pueden disfrutar más de 15 días laborables "
              "consecutivos durante los meses de julio y agosto."),
        ("h1", "6. Días no disfrutados"),
        ("p", "Los días no disfrutados antes del 31 de diciembre se pueden trasladar al año siguiente hasta el "
              "<b>28 de febrero</b>. Pasada esa fecha, los días pendientes se pierden y no se compensan económicamente."),
        ("h1", "7. Periodos de especial actividad"),
        ("p", "Durante las campañas de calefacción (de octubre a diciembre) y de refrigeración (de junio a agosto) el "
              "departamento técnico puede limitar el número de personas de vacaciones a la vez. Esta limitación se "
              "comunica con al menos un mes de antelación."),
        ("h1", "8. Dudas"),
        ("p", "Las dudas sobre esta política se resuelven con el equipo de Recursos Humanos en rrhh@todoclima.example."),
    ]
    construir_pdf(ruta, CAB, "POL-VAC-02 · Versión 2 (vigente)", b)


# ---------------------------------------------------------------- Teletrabajo
def teletrabajo(ruta):
    b = [
        ("titulo", "Política de teletrabajo"),
        ("sub", "Trabajo a distancia del personal de Todo Clima S.L."),
        _meta("POL-TEL-01", "1", "Desde el 01/03/2026", "Vigente"),
        ("h1", "1. Objeto"),
        ("p", "Esta política establece las condiciones en las que el personal puede trabajar a distancia, para "
              "equilibrar la flexibilidad de las personas con las necesidades de los equipos y de los clientes."),
        ("h1", "2. Quién puede teletrabajar"),
        ("p", "Puede solicitar el teletrabajo cualquier persona con una <b>antigüedad mínima de 6 meses</b> en la empresa "
              "y cuyo puesto permita realizar las tareas a distancia. Los puestos de instalación y de servicio técnico "
              "en domicilio de cliente no son teletrabajables."),
        ("h1", "3. Días de teletrabajo"),
        ("p", "Se pueden teletrabajar un <b>máximo de 2 días por semana</b>. Los <b>martes</b> son presenciales para "
              "todo el equipo, ya que ese día se celebran las reuniones de coordinación. Los días de teletrabajo se "
              "acuerdan con el responsable directo y se registran en el Portal del Empleado."),
        ("h1", "4. Jornada y disponibilidad"),
        ("p", "La jornada es la misma que en la oficina. Durante el horario de equipo, de 10:00 a 14:00, la persona "
              "debe estar localizable por chat y por videollamada. El tiempo de teletrabajo no modifica las vacaciones, "
              "los permisos ni las horas de trabajo pactadas."),
        ("h1", "5. Equipo y compensación de gastos"),
        ("p", "La empresa entrega un portátil y una pantalla, que deben utilizarse solo para fines laborales. "
              "Para compensar los gastos de electricidad e internet se abona una cantidad fija de <b>30 € al mes</b> "
              "a quienes teletrabajan de forma habitual. Esta cantidad se paga en la nómina."),
        ("h1", "6. Solicitud"),
        ("p", "La solicitud se hace por el Portal del Empleado y la aprueba el responsable directo en un máximo de "
              "5 días laborables. Una vez aprobada, el acuerdo se revisa cada 6 meses y puede modificarse si cambian las "
              "necesidades del equipo."),
        ("h1", "7. Seguridad de la información"),
        ("p", "Quien teletrabaja debe usar la red wifi de su domicilio con contraseña, bloquear el equipo cuando se "
              "ausente y no guardar documentos de la empresa en dispositivos personales."),
        ("h1", "8. Excepciones"),
        ("p", "En casos justificados, como una incidencia médica o una situación familiar, Recursos Humanos puede "
              "aprobar excepciones temporales a los requisitos de esta política."),
    ]
    construir_pdf(ruta, CAB, "POL-TEL-01 · Versión 1 (vigente)", b)


# ---------------------------------------------------------------- Gastos de viaje
def gastos_viaje(ruta):
    b = [
        ("titulo", "Política de gastos de viaje"),
        ("sub", "Desplazamientos por trabajo del personal de Todo Clima S.L."),
        _meta("POL-GAS-01", "1", "Desde el 01/02/2026", "Vigente"),
        ("h1", "1. Objeto"),
        ("p", "Esta política define qué gastos de viaje reembolsa la empresa, con qué límites y cómo se justifican. "
              "Se aplica a los viajes autorizados por motivos de trabajo."),
        ("h1", "2. Solicitud previa"),
        ("p", "Todo viaje que implique alojamiento, o un trayecto superior a 100 km, se solicita con al menos "
              "<b>5 días hábiles</b> de antelación a través del Portal del Empleado. La solicitud indica el motivo, "
              "las fechas y el presupuesto estimado, y la aprueba el responsable directo."),
        ("h1", "3. Transporte"),
        ("p", "Para viajes largos se prefiere el tren. Los vuelos se reservan en clase turista. Si se utiliza el "
              "coche particular, se abona un importe de <b>0,26 € por kilómetro</b> recorrido, más los peajes "
              "debidamente justificados. Los taxis solo se reembolsan cuando no hay una alternativa razonable de "
              "transporte público."),
        ("h1", "4. Alojamiento"),
        ("p", "El alojamiento tiene un límite de <b>90 € por noche</b>, con el desayuno incluido. Si el precio medio de "
              "una ciudad supera ese importe, hay que pedir una autorización previa a Recursos Humanos."),
        ("h1", "5. Dietas"),
        ("p", "Las comidas se reembolsan con un límite de <b>40 € por día de viaje</b>. En los viajes de un solo día "
              "con comida fuera de la ciudad habitual, el límite es de 15 €. No se reembolsan las bebidas alcohólicas."),
        ("h1", "6. Justificación de los gastos"),
        ("p", "Los gastos se justifican con las facturas o los tickets originales, que se suben al Portal del Empleado "
              "en un máximo de <b>10 días naturales</b> desde el final del viaje. Los gastos sin justificante no se "
              "reembolsan."),
        ("h1", "7. Reembolso"),
        ("p", "Los gastos aprobados se abonan en la nómina del mes siguiente a la presentación de la justificación. "
              "Si se ha pedido un anticipo, se descuenta del importe final."),
        ("h1", "8. Anticipos"),
        ("p", "Para viajes de más de 3 días, la persona puede solicitar un anticipo de hasta el 50 % del presupuesto "
              "aprobado. El anticipo se pide a Recursos Humanos con al menos 3 días hábiles de antelación."),
    ]
    construir_pdf(ruta, CAB, "POL-GAS-01 · Versión 1 (vigente)", b)
