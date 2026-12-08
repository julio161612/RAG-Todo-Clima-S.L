"""Contrato de mantenimiento (documento LARGO, estructura legal por cláusulas).

Justifica chunks grandes: cada cláusula debe conservar su contexto.
"""
from pdf_utils import construir_pdf

CAB = "Todo Clima S.L. — Contrato de mantenimiento (modelo)"


def contrato(ruta):
    b = [
        ("titulo", "Contrato de mantenimiento de climatización"),
        ("sub", "Modelo de contrato para clientes particulares — Todo Clima S.L."),
        ("meta", [
            ["Código", "CON-MAN-01"],
            ["Versión", "2"],
            ["Departamento", "Servicio técnico"],
            ["Fecha de actualización", "01/03/2026"],
            ["Tipo", "Modelo (no es un contrato firmado)"],
        ]),
        ("h1", "Cláusula 1. Objeto del contrato"),
        ("p", "Todo Clima S.L. (en adelante, «el Prestador») se compromete a realizar el mantenimiento preventivo y "
              "correctivo de los equipos de calefacción, aire acondicionado y termostatos del cliente (en adelante, «el "
              "Cliente») indicados en el anexo de equipos del presente contrato."),
        ("h1", "Cláusula 2. Duración"),
        ("p", "El contrato tiene una duración de <b>12 meses</b> desde la fecha de firma. Se renueva automáticamente por "
              "periodos iguales, salvo que alguna de las partes avise de su voluntad de no renovarlo con al menos "
              "<b>30 días</b> de antelación a la fecha de vencimiento."),
        ("h1", "Cláusula 3. Servicios incluidos"),
        ("p", "El contrato incluye los siguientes servicios:"),
        ("li", ["Una revisión preventiva anual de cada equipo, que incluye limpieza, comprobación de presiones y revisión "
                "del termostato.",
                "Mano de obra de las reparaciones, sin límite de horas, siempre que la avería no esté excluida según la "
                "cláusula 4.",
                "Atención telefónica prioritaria en el horario de soporte.",
                "Un informe escrito tras cada visita."]),
        ("h1", "Cláusula 4. Servicios excluidos"),
        ("p", "El contrato no cubre: los repuestos y las piezas (se facturan aparte, con un 15 % de descuento para el "
              "Cliente); las averías causadas por un mal uso, por golpes, por inundaciones o por manipulación de terceros; "
              "las modificaciones o ampliaciones de la instalación; ni los equipos que no figuren en el anexo."),
        ("h1", "Cláusula 5. Tiempos de respuesta"),
        ("p", "El Prestador atenderá las averías en un máximo de <b>48 horas laborables</b> desde el aviso. En caso de "
              "avería de calefacción entre el 1 de noviembre y el 28 de febrero, el plazo se reduce a <b>24 horas "
              "laborables</b>. Los plazos se cuentan desde la recepción del aviso por teléfono o por el correo de soporte."),
        ("h1", "Cláusula 6. Precio y forma de pago"),
        ("tabla", [["Plan", "Equipos incluidos", "Cuota anual"],
                   ["Básico", "1 equipo", "120 €"],
                   ["Familiar", "Hasta 3 equipos", "290 €"],
                   ["Total", "Hasta 6 equipos", "520 €"]], [4, 6, 5]),
        ("p", "Los precios incluyen IVA. La cuota se paga por adelantado, en un único pago anual, o en dos pagos "
              "semestrales con un recargo del 3 %. El impago de la cuota suspende los servicios del contrato."),
        ("h1", "Cláusula 7. Actualización del precio"),
        ("p", "El Prestador puede actualizar las cuotas en cada renovación, con un aumento máximo igual al índice de "
              "precios al consumo (IPC) del año anterior. El nuevo precio se comunica por escrito con al menos 45 días "
              "de antelación a la renovación."),
        ("h1", "Cláusula 8. Obligaciones del Cliente"),
        ("li", ["Permitir el acceso de los técnicos a los equipos en la fecha acordada.",
                "Avisar de cualquier avería lo antes posible.",
                "No manipular los equipos ni permitir que lo haga un tercero ajeno al Prestador.",
                "Mantener los equipos en las condiciones de uso indicadas en sus manuales."]),
        ("h1", "Cláusula 9. Cancelación anticipada"),
        ("p", "El Cliente puede cancelar el contrato antes de su vencimiento con un aviso de 15 días. En ese caso, el "
              "Prestador devuelve la parte proporcional de la cuota de los meses no disfrutados, descontando un "
              "<b>20 %</b> en concepto de gastos de gestión. No hay devolución si el Cliente ya ha recibido una visita "
              "de mantenimiento preventivo en el año en curso y el contrato lleva más de 6 meses en vigor."),
        ("h1", "Cláusula 10. Responsabilidad"),
        ("p", "La responsabilidad del Prestador se limita a los daños directos causados por una actuación negligente "
              "de sus técnicos, con un máximo equivalente a la cuota anual del contrato. El Prestador no responde de "
              "los daños indirectos ni del lucro cesante."),
        ("h1", "Cláusula 11. Protección de datos"),
        ("p", "Los datos personales del Cliente se tratan para gestionar el contrato y las visitas técnicas. El Cliente "
              "puede ejercer sus derechos de acceso, rectificación y supresión escribiendo a privacidad@todoclima.example."),
        ("h1", "Cláusula 12. Legislación y jurisdicción"),
        ("p", "El contrato se rige por la legislación española. Para cualquier conflicto, las partes se someten a los "
              "juzgados y tribunales del domicilio del Cliente."),
    ]
    construir_pdf(ruta, CAB, "CON-MAN-01 · Versión 2 (modelo)", b)
