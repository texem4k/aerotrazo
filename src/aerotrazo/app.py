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
- Teclas: config.KEY_QUIT sale; config.KEY_SKELETON muestra u oculta el esqueleto.
Estado actual: solo modo DRAW con DrawAction; aún sin Toolbar ni las demás acciones.
"""

import time

import cv2
import numpy as np

from . import config
from .actions.draw import DrawAction
from .app_state import AppState, Mode
from .detection.camera import Camera
from .detection.gestures import GestureRecognizer
from .detection.hand_tracker import HandTracker, draw_skeleton
from .fps_meter import FpsMeter
from .render.renderer import Renderer, draw_hud


class App:
    def __init__(self) -> None:
        self._state = AppState()
        self._recognizer = GestureRecognizer()
        self._draw = DrawAction()
        self._renderer = Renderer()
        self._fps = FpsMeter()
        self._show_skeleton = False

    def run(self) -> None:
        try:
            with Camera() as camera, HandTracker() as tracker:
                while True:
                    frame = camera.read()
                    if frame is not None:
                        cv2.imshow(config.WINDOW_NAME, self._process(frame, tracker))
                    if not self._handle_key(cv2.waitKey(1) & 0xFF):
                        break
        finally:
            cv2.destroyAllWindows()

    def _process(self, frame: np.ndarray, tracker: HandTracker) -> np.ndarray:
        height, width = frame.shape[:2]
        hands = tracker.detect(frame, int(time.monotonic() * 1000))
        events = self._recognizer.recognize(hands, (width, height))

        self._state.overlays.clear()
        if self._state.mode is Mode.DRAW:
            self._draw.update(events, self._state)

        image = self._renderer.render(frame, self._state)
        if self._show_skeleton:
            draw_skeleton(image, hands)
        fps = self._fps.tick(time.perf_counter())
        gestures = [f"{event.handedness.name}: {event.gesture.name}" for event in events]
        draw_hud(image, [f"FPS: {fps:.0f}", *gestures])
        return image

    def _handle_key(self, key: int) -> bool:
        """Aplica la tecla pulsada; False si hay que salir."""
        if key == ord(config.KEY_QUIT):
            return False
        if key == ord(config.KEY_SKELETON):
            self._show_skeleton = not self._show_skeleton
        return True
