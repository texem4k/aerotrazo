"""Toolbar: barra en pantalla con modo, color, grosor, tipo de pincel y papelera.

Dependencias: config, app_state, model.brush, detection.types. No dibuja: lo hace Renderer.
Contratos:
- Button: rectángulo en píxeles, acción que representa y si está activo.
- update(events, state, now) -> bool: aplica la pulsación; True si el puntero está en la barra.
- buttons y progress (0-1, permanencia sobre el botón) para que Renderer los pinte.
Notas:
- Se pulsa manteniendo POINT; la papelera, manteniendo ERASE (Document.clear()).
- Cambiar color o grosor crea otro Brush con dataclasses.replace.
- `now` en segundos llega como parámetro para poder probar los tiempos.
"""
