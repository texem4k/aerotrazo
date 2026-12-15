"""App: bucle principal. Conecta los módulos, sin lógica de gestos ni de dibujo.

Ciclo: Camera -> HandTracker -> GestureRecognizer -> Toolbar o acción -> Renderer -> imshow.

Dependencias: cv2 (ventana y teclado), config, app_state, toolbar, detection, actions, render.
Contrato: App().run() bloquea hasta pulsar `q`; libera cámara y ventana aunque haya errores.
Notas:
- Vacía state.overlays al empezar cada fotograma.
- Si Toolbar consume el gesto, la acción recibe events vacío.
- state.mode decide las acciones: DRAW -> draw y erase; SELECT -> select y transform;
  AREA -> area.
"""
