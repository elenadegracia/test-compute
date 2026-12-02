from datetime import datetime, timezone
from html import escape


def main(context, umbral=100):
    detalles = context.execution_details or {}
    destinatarios = detalles.get("destinatarios") or ()
    titulo = detalles.get("titulo", "Informe Compute")

    # --- Aquí iría el cálculo real del algoritmo ---
    resultado = {"filas_procesadas": 1234, "alertas": 3, "umbral": umbral}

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
                "</ul><p>Un saludo.</p>"
            ),
        )
    return 0   # éxito → se envían los emails
