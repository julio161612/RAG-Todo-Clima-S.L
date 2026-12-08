"""FAQ de atención al cliente de Todo Clima S.L. (empresa ficticia).

Documento CORTO con preguntas independientes: justifica chunks PEQUEÑOS.
"""
from pdf_utils import construir_pdf

SECCIONES = [
    ("1. Sobre Todo Clima", [
        ("¿A qué se dedica Todo Clima S.L.?",
         "Todo Clima S.L. instala, mantiene y vende sistemas de climatización y termostatos inteligentes "
         "para hogares y pequeñas empresas en el sur de España."),
        ("¿Cuál es el horario de atención al cliente?",
         "La atención por teléfono y correo electrónico es de lunes a viernes, de 9:00 a 18:00. "
         "Los sábados, de 9:00 a 13:00, solo se atienden urgencias técnicas."),
        ("¿Cómo puedo contactar con Todo Clima?",
         "Puedes llamar al 900 000 000, escribir a atencion@todoclima.example o usar el formulario "
         "de contacto de la web. También puedes abrir una incidencia desde la app Todo Clima Home."),
        ("¿Tienen oficina con atención presencial?",
         "Sí, con cita previa, de lunes a viernes de 10:00 a 14:00. La cita se pide por teléfono o por correo."),
        ("¿Qué zonas cubre el servicio técnico?",
         "Cubrimos las provincias del sur de España donde tenemos técnicos propios. Si tu domicilio está "
         "fuera de la zona de cobertura, indícalo al pedir el servicio y te daremos un presupuesto de desplazamiento."),
    ]),
    ("2. Garantía", [
        ("¿Cuánto dura la garantía de los termostatos?",
         "La garantía de los termostatos AC-200 y AC-300 es de 24 meses desde la fecha de compra."),
        ("¿Qué cubre la garantía?",
         "Cubre los defectos de fabricación y los fallos de funcionamiento que no se deban a un mal uso del producto. "
         "La reparación o la sustitución no tienen coste para el cliente."),
        ("¿Qué no cubre la garantía?",
         "No cubre golpes, humedad, manipulaciones por personas no autorizadas, el desgaste normal ni el consumo de "
         "las pilas del AC-200."),
        ("¿Qué documento necesito para reclamar la garantía?",
         "Necesitas la hoja de garantía sellada o la factura de compra, y el número de serie del termostato, "
         "que está en la etiqueta trasera del aparato."),
        ("¿Cómo tramito una reclamación de garantía?",
         "Contacta con atención al cliente, indica el número de serie y adjunta fotos del problema. "
         "Recibirás una respuesta en un máximo de 48 horas laborables."),
        ("¿El contrato de mantenimiento amplía la garantía?",
         "No. El contrato de mantenimiento cubre las visitas, la mano de obra y el desplazamiento, "
         "pero no amplía la garantía del producto."),
    ]),
    ("3. Instalación y mantenimiento", [
        ("¿Cuánto cuesta la instalación de un termostato?",
         "La instalación estándar cuesta 79 € para el AC-200 y 149 € para el AC-300, IVA incluido."),
        ("¿Cuánto tarda la instalación?",
         "El AC-200 se instala en aproximadamente una hora. El AC-300 puede llevar entre dos y tres horas, "
         "según el número de zonas que se configuren."),
        ("¿Puedo instalar el termostato yo mismo?",
         "El AC-200 puede instalarlo una persona con conocimientos básicos si no hay que modificar el cableado de la caldera, "
         "aunque recomendamos la instalación profesional. El AC-300 requiere siempre instalación profesional "
         "por su alimentación de 24 V y la configuración de zonas."),
        ("¿Qué incluye el contrato de mantenimiento?",
         "Incluye dos visitas preventivas al año, la mano de obra y el desplazamiento. "
         "No incluye las piezas, que se presupuestan aparte. La cuota anual es de 119 € para el AC-200 "
         "y de 189 € para el AC-300, IVA incluido."),
        ("¿Cuánto cuesta una revisión sin contrato?",
         "Una visita de revisión sin contrato cuesta 65 €, con el desplazamiento incluido dentro de la zona de cobertura."),
        ("¿En cuánto tiempo atienden una avería?",
         "Para clientes con contrato de mantenimiento, las urgencias se atienden en 24 horas y el resto de averías "
         "en un máximo de 72 horas laborables. Sin contrato, el plazo es de hasta 5 días laborables."),
        ("¿Qué se considera una urgencia?",
         "Se considera urgencia la pérdida total de calefacción o de refrigeración en la vivienda o en el local."),
        ("¿Cómo cambio o cancelo una visita programada?",
         "Puedes cambiarla o cancelarla por teléfono o desde la app hasta 24 horas antes sin coste. "
         "Si avisas con menos antelación, se cobran 30 € en concepto de desplazamiento."),
    ]),
    ("4. Termostatos AC-200 y AC-300", [
        ("¿Qué diferencia hay entre el AC-200 y el AC-300?",
         "El AC-200 controla una única zona, funciona con dos pilas AAA y tiene una pantalla de 2,4 pulgadas. "
         "El AC-300 controla hasta cuatro zonas, se alimenta a 24 V por cable, tiene pantalla táctil de 3,5 pulgadas "
         "y un sensor de humedad."),
        ("¿Es compatible con mi caldera?",
         "Es compatible con la mayoría de las calderas con contacto libre de tensión. "
         "Si tienes dudas, indícanos la marca y el modelo de tu caldera y lo comprobamos."),
        ("¿Funciona el termostato sin conexión wifi?",
         "Sí. Sin wifi mantiene la programación y el control manual, pero se pierde el control remoto desde la app "
         "y las actualizaciones automáticas."),
        ("¿Qué app se utiliza?",
         "La app Todo Clima Home, disponible para Android y iOS."),
        ("¿Cómo conecto el termostato a la red wifi?",
         "Abre la app Todo Clima Home, pulsa «Añadir dispositivo» y sigue los pasos. El AC-200 solo se conecta a redes "
         "de 2,4 GHz. El AC-300 admite redes de 2,4 GHz y de 5 GHz."),
        ("¿Cuánto duran las pilas del AC-200?",
         "Unos 18 meses con un uso normal. Cuando queda aproximadamente un 10 % de carga, la pantalla muestra el aviso E-05."),
        ("¿Cómo restauro el termostato a los valores de fábrica?",
         "En el AC-200, mantén pulsado el botón central durante 10 segundos. En el AC-300, mantén pulsado «Menú» "
         "durante 15 segundos y confirma en la pantalla."),
        ("¿Qué significa un código de error en la pantalla?",
         "Los errores aparecen con la letra E y un número. Los códigos no son iguales en el AC-200 y en el AC-300, "
         "así que consulta la tabla de códigos del manual de tu modelo."),
        ("¿Puedo controlar varias estancias con un solo termostato?",
         "Solo con el AC-300, que permite hasta cuatro zonas independientes."),
        ("¿Qué rango de temperatura se puede configurar?",
         "Entre 5 °C y 35 °C en ambos modelos."),
        ("¿Se puede controlar con asistentes de voz?",
         "Sí, ambos modelos se pueden vincular con los asistentes de voz más habituales desde la app Todo Clima Home."),
        ("¿Qué hago si el termostato no enciende?",
         "En el AC-200, comprueba que las pilas estén bien colocadas y no estén agotadas. "
         "En el AC-300, comprueba que llega alimentación de 24 V. Si sigue sin encender, contacta con atención al cliente."),
    ]),
    ("5. Facturación y pagos", [
        ("¿Qué formas de pago aceptan?",
         "Aceptamos tarjeta, transferencia bancaria y, en el caso del contrato de mantenimiento, domiciliación bancaria."),
        ("¿Cuándo recibo la factura?",
         "Por correo electrónico, en un plazo máximo de 48 horas después del servicio o de la compra."),
        ("¿Puedo pagar en plazos?",
         "Las compras superiores a 200 € se pueden pagar en tres plazos sin intereses."),
        ("¿Cómo cancelo el contrato de mantenimiento?",
         "Debes comunicarlo por escrito con al menos 30 días de antelación a la fecha de renovación."),
        ("¿Puedo devolver un producto?",
         "Sí, dentro de los 14 días naturales siguientes a la recepción, siempre que esté sin usar y en su embalaje original."),
        ("¿Cómo puedo reciclar un termostato antiguo?",
         "Puedes llevarlo a un punto limpio o entregarlo a nuestro técnico en la siguiente visita."),
    ]),
]


def generar(ruta):
    bloques = [
        ("titulo", "Preguntas frecuentes de atención al cliente"),
        ("sub", "Todo Clima S.L. — Termostatos inteligentes AC-200 y AC-300"),
        ("meta", [
            ["Código", "FAQ-CLI-01"],
            ["Versión", "3"],
            ["Departamento", "Atención al cliente"],
            ["Fecha de actualización", "15/01/2026"],
        ]),
    ]
    for titulo, preguntas in SECCIONES:
        bloques.append(("h1", titulo))
        for q, a in preguntas:
            bloques.append(("faq", q, a))
    construir_pdf(ruta, "Todo Clima S.L. — Atención al cliente (documento público)",
                  "FAQ-CLI-01 · Versión 3", bloques)
