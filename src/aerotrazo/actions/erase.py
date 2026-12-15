"""EraseAction: borra los trazos que toca el puntero con el gesto ERASE.

Dependencias: config (radio de borrado), app_state, detection.types.
Contrato: update(events, state), según actions/__init__.py.
Notas:
- Borra trazos enteros mediante Document.get_stroke_at y remove_stroke.
- Si borra el trazo seleccionado, pone state.selected_id a None.
- Limpiar toda la pizarra corresponde a Toolbar.
"""
