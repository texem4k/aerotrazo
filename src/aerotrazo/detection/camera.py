"""Camera: captura de la webcam.

Dependencias: cv2, config.
Contratos:
- read() -> ndarray | None: fotograma BGR (alto x ancho x 3) ya espejado; None si falla.
- close() y uso con `with`.
"""

import time
import math

import cv2

from .. import config
from .error import CameraError


class Camera:
    """Webcam con su propio estado: abre la cámara al crearse y se libera con close() o `with`."""

    def __init__(self, w=config.RES_CAM[0], h=config.RES_CAM[1], fps=config.FPS):
        """Abre la cámara 0 y pide resolución y FPS."""

        self._cam = cv2.VideoCapture(0)
        if not self._cam.isOpened():
            self._cam.release()
            self._cam = None
            raise CameraError("No se pudo abrir la cámara")
        self._cam.set(cv2.CAP_PROP_FRAME_WIDTH, w)
        self._cam.set(cv2.CAP_PROP_FRAME_HEIGHT, h)
        self._cam.set(cv2.CAP_PROP_FPS, fps)

    def read(self):
        """Devuelve el fotograma BGR espejado, o None si la lectura falla."""
        if self._cam is None:
            raise CameraError("Cámara cerrada")
        ok, frame = self._cam.read()
        if not ok:
            return None
        return cv2.flip(frame, 1)

    def get(self, prop):
        """Devuelve una propiedad de la cámara (por ejemplo cv2.CAP_PROP_FPS)."""
        if self._cam is None:
            raise CameraError("Cámara cerrada")
        return self._cam.get(prop)

    def close(self):
        """Libera la cámara; se puede llamar más de una vez."""
        if self._cam is not None:
            self._cam.release()
            self._cam = None

    def __enter__(self):
        """Devuelve la cámara al entrar en un bloque `with`."""
        return self

    def __exit__(self, *exc):
        """Libera la cámara al salir del bloque `with`."""
        self.close()


def calculate_FPS(cam):
    """Mide los FPS de una lectura, limitados al máximo de la cámara."""
    start = time.time()
    cam.read()
    end = time.time()
    fps_max = cam.get(cv2.CAP_PROP_FPS)

    # cv2.putText(frame, "FPS: "+str(FPS), (10,30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255),2)
    return min(math.ceil(1 / (end - start)), fps_max)


def average_FPS(average, count, fps, fps_max):
    """Actualiza la media de FPS con una nueva medida, limitada al máximo."""
    return min(math.ceil((average * count + fps) / (count + 1)), fps_max)
