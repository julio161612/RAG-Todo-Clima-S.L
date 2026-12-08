"""Manuales de usuario de los termostatos AC-200 y AC-300 (documentos LARGOS).

Los códigos de error E-12 y E-47 significan cosas DISTINTAS en cada modelo:
justifica la búsqueda híbrida (BM25 encuentra el código exacto) y el filtro por modelo.
"""
from pdf_utils import construir_pdf

CAB = "Todo Clima S.L. — Manual de usuario"


def _meta(codigo, modelo, version, fecha):
    return ("meta", [
        ["Código", codigo],
        ["Producto", modelo],
        ["Versión del manual", version],
        ["Departamento", "Soporte técnico"],
        ["Fecha de actualización", fecha],
    ])


def manual_ac200(ruta):
    b = [
        ("titulo", "Manual de usuario — Termostato AC-200"),
        ("sub", "Termostato programable con pantalla, para calefacción y aire acondicionado"),
        _meta("MAN-AC200", "Termostato AC-200", "4", "10/02/2026"),
        ("h1", "1. Introducción"),
        ("p", "El AC-200 es un termostato programable para viviendas. Controla la calefacción y el aire acondicionado "
              "y permite programar la temperatura por franjas horarias. Funciona con dos pilas AAA y se conecta al "
              "equipo mediante un cable de dos hilos. El AC-200 <b>no tiene wifi</b>: se maneja solo desde su pantalla."),
        ("h1", "2. Contenido de la caja"),
        ("li", ["1 termostato AC-200 con su base de montaje",
                "2 pilas AAA (alcalinas)",
                "2 tornillos y 2 tacos para pared",
                "1 guía rápida de instalación"]),
        ("h1", "3. Características técnicas"),
        ("tabla", [["Característica", "Valor"],
                   ["Alimentación", "2 pilas AAA (autonomía aprox. 2 años)"],
                   ["Rango de temperatura", "De 5 °C a 30 °C"],
                   ["Precisión", "± 0,5 °C"],
                   ["Programación", "Hasta 4 franjas por día, 7 días"],
                   ["Conectividad", "Ninguna (sin wifi)"],
                   ["Garantía", "24 meses desde la compra"]], [6, 9]),
        ("h1", "4. Instalación"),
        ("h2", "4.1 Antes de empezar"),
        ("p", "Apague la caldera o el equipo de aire acondicionado desde el cuadro eléctrico antes de manipular los cables. "
              "Elija una pared interior, a 1,5 metros del suelo, lejos de ventanas, radiadores y de la luz directa del sol."),
        ("h2", "4.2 Montaje paso a paso"),
        ("li", ["Retire la base de montaje del termostato presionando la pestaña inferior.",
                "Marque los dos agujeros en la pared y coloque los tacos.",
                "Fije la base con los dos tornillos.",
                "Conecte los dos hilos a los bornes 1 y 2 de la base. El orden de los hilos no importa.",
                "Inserte las dos pilas AAA en el termostato.",
                "Encaje el termostato en la base hasta oír un clic.",
                "Encienda de nuevo el equipo desde el cuadro eléctrico."]),
        ("p", "Una instalación incorrecta puede anular la garantía. Si no está seguro, solicite una visita de un "
              "técnico de Todo Clima."),
        ("h1", "5. Primer uso"),
        ("p", "Al insertar las pilas, la pantalla muestra la hora parpadeando. Pulse las flechas para ajustar la hora y "
              "pulse OK para confirmar. Después se ajusta el día de la semana y el modo de funcionamiento (calor o frío)."),
        ("h1", "6. Pantalla y botones"),
        ("tabla", [["Elemento", "Función"],
                   ["Flechas ▲ ▼", "Suben o bajan la temperatura deseada"],
                   ["Botón OK", "Confirma la selección"],
                   ["Botón MODE", "Cambia entre calor, frío y apagado"],
                   ["Botón PROG", "Entra en la programación horaria"],
                   ["Icono de llama", "El equipo está calentando"],
                   ["Icono de copo", "El equipo está enfriando"],
                   ["Icono de pila", "Las pilas están bajas"]], [5, 10]),
        ("h1", "7. Programación horaria"),
        ("p", "Pulse PROG para programar. El AC-200 permite 4 franjas por día, y cada franja tiene una hora de inicio "
              "y una temperatura. Por defecto, el termostato viene con esta programación: 07:00 a 21 °C, 09:00 a 18 °C, "
              "18:00 a 21 °C y 23:00 a 17 °C. Puede copiar la programación de un día al siguiente con el botón OK "
              "mantenido durante 3 segundos."),
        ("h1", "8. Cambio de pilas"),
        ("p", "Cuando aparece el icono de pila, quedan unas 4 semanas de funcionamiento. Cambie las dos pilas a la vez "
              "por pilas alcalinas nuevas. Al quitar las pilas se conserva la programación durante 2 minutos; pasado ese "
              "tiempo hay que ajustar de nuevo la hora."),
        ("h1", "9. Códigos de error del AC-200"),
        ("p", "Cuando el AC-200 detecta un problema, muestra un código en la pantalla. En la tabla siguiente se indican "
              "los códigos y lo que hay que hacer. <b>Estos códigos son específicos del AC-200</b> y no coinciden con los "
              "de otros modelos."),
        ("tabla", [["Código", "Significado en el AC-200", "Qué hacer"],
                   ["E-12", "Sensor de temperatura averiado o desconectado",
                    "Retire las pilas 30 segundos y vuelva a ponerlas. Si persiste, contacte con soporte."],
                   ["E-47", "Pilas casi agotadas, comunicación con el equipo inestable",
                    "Cambie las dos pilas por pilas alcalinas nuevas."],
                   ["E-05", "Fallo de comunicación con el equipo",
                    "Compruebe que los dos hilos están bien conectados a los bornes 1 y 2."],
                   ["E-20", "Temperatura ambiente fuera de rango (menos de 5 °C)",
                    "Revise la ubicación del termostato; puede estar cerca de una corriente de aire."]],
         [2.2, 6.3, 6.5]),
        ("h1", "10. Solución de problemas"),
        ("h2", "10.1 La pantalla está en blanco"),
        ("p", "Compruebe que las pilas están bien colocadas y que no están agotadas. Si cambia las pilas y sigue en "
              "blanco, retire el termostato de la base y vuelva a encajarlo con firmeza."),
        ("h2", "10.2 El equipo no se enciende"),
        ("p", "Compruebe que el modo seleccionado (calor o frío) es el correcto y que la temperatura deseada es mayor "
              "(calor) o menor (frío) que la temperatura ambiente. Revise también el cuadro eléctrico."),
        ("h2", "10.3 La temperatura mostrada no es correcta"),
        ("p", "El AC-200 tiene una precisión de ± 0,5 °C. Si nota diferencias mayores, compruebe que no recibe luz solar "
              "directa ni está cerca de una fuente de calor."),
        ("h1", "11. Limpieza y mantenimiento"),
        ("p", "Limpie el termostato con un paño suave y seco. No utilice productos químicos ni agua. Se recomienda "
              "una revisión del equipo completo una vez al año, con el servicio de mantenimiento de Todo Clima."),
        ("h1", "12. Garantía"),
        ("p", "El AC-200 tiene una garantía de <b>24 meses</b> desde la fecha de compra, que cubre los defectos de "
              "fabricación. No cubre los daños por mal uso, por golpes ni por una instalación incorrecta. Para solicitar "
              "la garantía hay que presentar la hoja de garantía y la factura de compra."),
        ("h1", "13. Reciclaje"),
        ("p", "Al final de su vida útil, el producto y las pilas no se tiran a la basura doméstica. Deposítelos en un "
              "punto limpio o entréguelos en una tienda de Todo Clima."),
    ]
    construir_pdf(ruta, CAB, "MAN-AC200 · Versión 4", b)


def manual_ac300(ruta):
    b = [
        ("titulo", "Manual de usuario — Termostato AC-300"),
        ("sub", "Termostato inteligente con wifi y aplicación móvil"),
        _meta("MAN-AC300", "Termostato AC-300", "3", "05/03/2026"),
        ("h1", "1. Introducción"),
        ("p", "El AC-300 es un termostato inteligente con <b>conexión wifi</b>. Se controla desde la pantalla táctil y "
              "desde la aplicación móvil Todo Clima Home, y aprende los hábitos del hogar para ahorrar energía. Se "
              "alimenta con una conexión de 24 V y tiene una batería interna de respaldo."),
        ("h1", "2. Contenido de la caja"),
        ("li", ["1 termostato AC-300 con su base de montaje",
                "1 adaptador de 24 V (si la instalación no tiene alimentación)",
                "2 tornillos y 2 tacos para pared",
                "1 guía rápida con código QR para la aplicación"]),
        ("h1", "3. Características técnicas"),
        ("tabla", [["Característica", "Valor"],
                   ["Alimentación", "24 V, con batería de respaldo (aprox. 8 horas)"],
                   ["Pantalla", "Táctil de 3,5 pulgadas"],
                   ["Rango de temperatura", "De 5 °C a 35 °C"],
                   ["Precisión", "± 0,3 °C"],
                   ["Conectividad", "Wifi 2,4 GHz (no funciona en 5 GHz)"],
                   ["Aplicación", "Todo Clima Home (Android e iOS)"],
                   ["Garantía", "36 meses desde la compra"]], [6, 9]),
        ("h1", "4. Instalación"),
        ("h2", "4.1 Antes de empezar"),
        ("p", "Apague la caldera o el equipo de aire acondicionado desde el cuadro eléctrico. Compruebe que dispone de "
              "una red wifi de 2,4 GHz y que está cerca del lugar de instalación. Descargue la aplicación Todo Clima "
              "Home en su móvil."),
        ("h2", "4.2 Montaje paso a paso"),
        ("li", ["Retire la base de montaje del termostato.",
                "Fije la base a la pared con los dos tornillos.",
                "Conecte los cables a los bornes R, C, W e Y siguiendo el esquema impreso en la base.",
                "Encaje el termostato en la base hasta oír un clic.",
                "Encienda de nuevo el equipo desde el cuadro eléctrico."]),
        ("h1", "5. Conexión a la aplicación"),
        ("p", "Abra la aplicación, cree una cuenta e indique que desea añadir un dispositivo. Escanee el código QR de la "
              "pantalla del termostato, elija su red wifi de 2,4 GHz e introduzca la contraseña. La conexión tarda "
              "menos de 2 minutos. Si la conexión falla, acerque el móvil al termostato y repita el proceso."),
        ("h1", "6. Funciones principales"),
        ("h2", "6.1 Programación horaria"),
        ("p", "El AC-300 permite hasta 6 franjas por día. La programación se puede editar desde la pantalla o desde la "
              "aplicación, y se aplica a los siete días de la semana o a cada día por separado."),
        ("h2", "6.2 Modo ausente (geolocalización)"),
        ("p", "Con el permiso de ubicación del móvil, el AC-300 detecta cuándo no hay nadie en casa y baja el consumo. "
              "Al acercarse el usuario a casa, el termostato recupera la temperatura de confort."),
        ("h2", "6.3 Informes de consumo"),
        ("p", "La aplicación muestra el consumo de energía por día, por semana y por mes, y sugiere cambios en la "
              "programación para ahorrar."),
        ("h2", "6.4 Actualizaciones"),
        ("p", "El AC-300 se actualiza solo por wifi, normalmente de madrugada. Puede ver la versión instalada en "
              "Ajustes > Información."),
        ("h1", "7. Códigos de error del AC-300"),
        ("p", "El AC-300 muestra los errores en la pantalla y los envía como notificación a la aplicación. <b>Estos "
              "códigos son específicos del AC-300</b> y su significado es distinto al de otros modelos, aunque el número "
              "coincida."),
        ("tabla", [["Código", "Significado en el AC-300", "Qué hacer"],
                   ["E-12", "Pérdida de conexión wifi con el router",
                    "Compruebe que el router funciona y que la red es de 2,4 GHz. Reinicie el termostato desde Ajustes."],
                   ["E-47", "Fallo en la actualización de software",
                    "Espere 10 minutos y reinicie el termostato. Si el error vuelve, contacte con soporte técnico."],
                   ["E-31", "Sobrecalentamiento de la placa interna",
                    "Apague el equipo y no lo use hasta que un técnico lo revise."],
                   ["E-55", "Fallo del sensor de temperatura",
                    "Reinicie el termostato. Si persiste, solicite el servicio técnico."]],
         [2.2, 6.3, 6.5]),
        ("h1", "8. Solución de problemas"),
        ("h2", "8.1 No consigo conectar el termostato a la aplicación"),
        ("p", "Compruebe que el móvil está conectado a una red de 2,4 GHz, que la contraseña es correcta y que está cerca "
              "del termostato. Muchos routers combinan las redes de 2,4 GHz y 5 GHz con el mismo nombre; en ese caso, "
              "desactive temporalmente la de 5 GHz."),
        ("h2", "8.2 La pantalla táctil no responde"),
        ("p", "Limpie la pantalla con un paño seco y reinicie el termostato manteniendo pulsado el botón lateral durante "
              "10 segundos."),
        ("h2", "8.3 Restablecer a valores de fábrica"),
        ("p", "Entre en Ajustes > Sistema > Restablecer. Se borrarán la programación y la conexión wifi, y habrá que "
              "configurar de nuevo el termostato."),
        ("h1", "9. Privacidad y datos"),
        ("p", "La aplicación Todo Clima Home guarda las temperaturas y los horarios del termostato en la cuenta del "
              "usuario. Los datos de ubicación solo se utilizan para el modo ausente y no se comparten con terceros."),
        ("h1", "10. Garantía"),
        ("p", "El AC-300 tiene una garantía de <b>36 meses</b> desde la fecha de compra, que cubre los defectos de "
              "fabricación. No cubre los daños por mal uso, por golpes, por líquidos ni por una instalación incorrecta. "
              "Para solicitar la garantía hay que presentar la factura de compra."),
        ("h1", "11. Reciclaje"),
        ("p", "Al final de su vida útil, el producto no se tira a la basura doméstica. Deposítelo en un punto limpio o "
              "entréguelo en una tienda de Todo Clima."),
    ]
    construir_pdf(ruta, CAB, "MAN-AC300 · Versión 3", b)
