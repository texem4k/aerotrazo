"""Camera: captura de la webcam.

Dependencias: cv2, config.
Contratos:
- read() -> ndarray | None: fotograma BGR (alto x ancho x 3) ya espejado; None si falla.
  Tras config.MAX_READ_FAILURES fallos seguidos lanza CameraError: la cámara se ha perdido.
- close() y uso con `with`.
Notas:
- Backend según el sistema: MSMF en Windows, V4L2 en Linux y automático en el resto.
  DirectShow puede volver a YUY2 al fijar la resolución y quedarse en 10 FPS a 1280x720.
- MSMF tarda unos 12 s en abrir si no se define la variable de aerotrazo/__init__.py.
- Se pide MJPG: en YUYV muchas webcams no pasan de unos 10 FPS a 1280x720. MSMF ignora
  la petición y negocia el formato por su cuenta.
- La resolución pedida no está garantizada: el tamaño real es el de cada fotograma.
"""

import sys

import cv2

from .. import config
from .error import CameraError

_BACKENDS = {"win32": cv2.CAP_MSMF, "linux": cv2.CAP_V4L2}


class Camera:
    """Webcam: se abre al crear el objeto y se libera con close() o `with`."""

    def __init__(
        self,
        index=config.CAMERA_INDEX,
        w=config.RES_CAM[0],
        h=config.RES_CAM[1],
        fps=config.FPS,
    ):
        """Abre la cámara con el backend del sistema y pide formato, resolución y FPS."""
        backend = _BACKENDS.get(sys.platform, cv2.CAP_ANY)
        self._cam = cv2.VideoCapture(index, backend)
        if not self._cam.isOpened():
            self._cam.release()
            self._cam = None
            raise CameraError(f"No se pudo abrir la cámara {index}")
        # El formato va antes que la resolución: algunos drivers solo ofrecen 720p en MJPG.
        self._cam.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
        self._cam.set(cv2.CAP_PROP_FRAME_WIDTH, w)
        self._cam.set(cv2.CAP_PROP_FRAME_HEIGHT, h)
        self._cam.set(cv2.CAP_PROP_FPS, fps)
        # Sin cola de fotogramas viejos: si el bucle se retrasa, se procesa el más reciente.
        self._cam.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        self._failures = 0

    def read(self):
        """Devuelve el fotograma BGR espejado, o None si la lectura falla."""
        if self._cam is None:
            raise CameraError("Cámara cerrada")
        ok, frame = self._cam.read()
        if not ok:
            self._failures += 1
            if self._failures >= config.MAX_READ_FAILURES:
                raise CameraError(f"La cámara falló {self._failures} lecturas seguidas")
            return None
        self._failures = 0
        return cv2.flip(frame, 1)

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
