"""SelectAction: elige un trazo con el gesto SELECT y resalta la selección.

Dependencias: config, app_state, model (brush, document, geometry), detection.types.
Contrato: update(events, state), según actions/__init__.py.
Notas:
- Actúa al empezar el pellizco, no en cada fotograma. Pellizcar en vacío deselecciona.
- No actúa si ya hay otra mano en SELECT con un trazo seleccionado: ese segundo pellizco
  es para transformar con dos manos.
- El resaltado es el cuadro delimitador, añadido a state.overlays con un Brush propio.
- No ejecutar este archivo directamente: taparía el módulo estándar `select`.
"""
