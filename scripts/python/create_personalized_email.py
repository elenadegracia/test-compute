import json
from datetime import datetime, timezone
from html import escape

from prenomics_tools import ExecutorContext

# Se usan si execution_details no trae "destinatarios".
# Deben ser usuarios activos de la compañía que ejecuta el algoritmo.
DESTINATARIOS_POR_DEFECTO = (
    {"email": "elena.degracia@prenomics.com", "nombre": "Elena"},
)

CAMPOS_CONTEXT = (
    "company_id", "schema_name", "process_id", "process_algorithm_id", "algorithm_id",
    "process_log_id", "algorithm_log_id", "task_id", "mode", "origin_instance_id", "started_at",
)


def main(context: ExecutorContext, umbral=100):
    detalles = context.execution_details or {}
    destinatarios = detalles.get("destinatarios") or DESTINATARIOS_POR_DEFECTO
    titulo = detalles.get("titulo", "Informe Compute")

    # --- Aquí iría el cálculo real del algoritmo ---
    resultado = {"filas_procesadas": 1234, "alertas": 3, "umbral": umbral}

    filas_context = "".join(
        f"<tr><td>{campo}</td><td>{escape(str(getattr(context, campo)))}</td></tr>"
        for campo in CAMPOS_CONTEXT
    )
    detalles_json = json.dumps(detalles, indent=2, ensure_ascii=False, default=str)
    filas_context += (
        f"<tr><td>execution_details</td><td><pre>{escape(detalles_json)}</pre></td></tr>"
    )

    fecha = datetime.now(timezone.utc).strftime("%d/%m/%Y")
    for persona in destinatarios:
        nombre = escape(persona.get("nombre") or "")
        context.add_email(
            to=persona["email"],
            cc=persona.get("cc") or (),
            subject=f"{titulo} - {fecha}: {resultado['alertas']} alertas",
            content_type="text/html",
            body=(
                f"<p>Hola {nombre},</p>"
                f"<p>El proceso <b>{escape(str(context.process_id))}</b> "
                f"({escape(str(context.mode))}) ha terminado correctamente.</p>"
                "<ul>"
                f"<li>Filas procesadas: {resultado['filas_procesadas']}</li>"
                f"<li>Alertas por encima de {umbral}: {resultado['alertas']}</li>"
                "</ul>"
                "<p>Parámetros de context:</p>"
                f"<table border='1' cellpadding='4'>{filas_context}</table>"
                "<p>Un saludo.</p>"
            ),
        )
    return 0   # éxito → se envían los emails
