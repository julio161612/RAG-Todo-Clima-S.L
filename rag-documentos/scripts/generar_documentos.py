"""Genera todos los PDF digitales de Todo Clima S.L. (empresa ficticia) en data/pdfs/.

Uso (desde la raíz del repo):
    python scripts/generar_documentos.py
La hoja de garantía escaneada se genera con scripts/doc_garantia.py.
"""
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

import doc_faqs
import doc_politicas
import doc_manuales
import doc_contrato

SALIDA = AQUI.parent / "data" / "pdfs"


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    trabajos = [
        ("faq_atencion_cliente.pdf", doc_faqs.generar),
        ("politica_vacaciones_v1.pdf", doc_politicas.vacaciones_v1),
        ("politica_vacaciones_v2.pdf", doc_politicas.vacaciones_v2),
        ("politica_teletrabajo.pdf", doc_politicas.teletrabajo),
        ("politica_gastos_viaje.pdf", doc_politicas.gastos_viaje),
        ("manual_ac200.pdf", doc_manuales.manual_ac200),
        ("manual_ac300.pdf", doc_manuales.manual_ac300),
        ("contrato_mantenimiento.pdf", doc_contrato.contrato),
    ]
    for nombre, fn in trabajos:
        fn(str(SALIDA / nombre))
        print("OK", nombre)


if __name__ == "__main__":
    main()
