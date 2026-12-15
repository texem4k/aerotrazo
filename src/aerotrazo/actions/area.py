"""AreaAction: define el área de dibujo con las dos manos en gesto AREA.

Dependencias: config, app_state, model (brush, document, drawing_area), detection.types.
Contrato: update(events, state), según actions/__init__.py.
Notas:
- El rectángulo va de un puntero al otro y se previsualiza en state.overlays.
- state.area solo cambia al terminar el gesto, con el último rectángulo válido.
- Descartar rectángulos menores que un mínimo, para evitar áreas accidentales.
"""
