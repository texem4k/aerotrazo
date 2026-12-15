"""DrawAction: crea trazos mientras el gesto es DRAW.

Dependencias: numpy, config, app_state, model.document, detection.types.
Contrato: update(events, state), según actions/__init__.py.
Notas:
- El trazo en curso va en state.overlays; al terminar el gesto pasa a Document.
- Conserva el pincel con el que empezó.
- Salir del área cierra el trazo; volver a entrar empieza otro.
- Descartar puntos casi repetidos. Dibuja una sola mano: la que empezó el trazo.
"""
