"""Toolbar: barra en pantalla con modo, color, grosor, tipo de pincel y papelera.

Dependencias: config, app_state, model.brush, detection.types. No dibuja: lo hace Renderer.
Contratos:
- Button: rectángulo en píxeles, acción que representa y si está activo.
- update(events, state, now) -> list[GestureEvent]: aplica la pulsación y devuelve los
  eventos que no consume (los de las manos que no están sobre la barra).
- buttons y progress (0-1, permanencia sobre el botón) para que Renderer los pinte.
Notas:
- Filtra por mano: la que está en la barra no corta lo que hace la otra.
- Se pulsa manteniendo POINT; la papelera, manteniendo ERASE: Document.clear() y
  state.selected_id = None.
- Cambiar color o grosor crea otro Brush con dataclasses.replace.
- `now` en segundos llega como parámetro para poder probar los tiempos.
"""
