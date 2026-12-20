"""App: bucle principal. Conecta los módulos, sin lógica de gestos ni de dibujo.

Ciclo: Camera -> HandTracker -> GestureRecognizer -> Toolbar -> acciones -> Renderer
-> imshow.

Dependencias: cv2 (ventana y teclado), config, app_state, toolbar, detection, actions,
render, fps_meter.
Contrato: App().run() bloquea hasta pulsar `q`; libera cámara y ventana aunque haya errores.
Notas:
- Vacía state.overlays al empezar cada fotograma.
- Las acciones reciben solo los eventos que Toolbar no consume.
- state.mode decide las acciones: DRAW -> draw y erase; SELECT -> select y después
  transform, en ese orden; AREA -> area. allow_area del reconocedor = modo AREA.
- Al cambiar de modo, las acciones del modo saliente reciben una vez events vacío.
- Tamaño del lienzo y del puntero: frame.shape, no config.RES_CAM.
"""
