"""AppState: estado compartido de la aplicación. Solo datos, sin lógica de gestos.

Dependencias: model, config (valores iniciales). No importa app, toolbar ni actions (ciclos).
Contratos:
- Mode (Enum): DRAW (dibujar y borrar), SELECT (seleccionar y transformar), AREA.
- AppState: mode, brush (pincel actual), document, area (DrawingArea | None),
  selected_id (int | None), overlays (list[Stroke]).
Notas:
- overlays: trazos temporales (trazo en curso, perímetros). Se pintan, pero no se guardan.
"""
