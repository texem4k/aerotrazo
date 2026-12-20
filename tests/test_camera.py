"""Pruebas de detection/camera.py con un VideoCapture falso, sin webcam.

Casos: espejado; fallos sueltos devuelven None; demasiados fallos seguidos lanzan
CameraError; cámara que no abre; leer tras cerrar.
Dependencias: pytest, numpy, cv2.
"""

import numpy as np
import pytest

from aerotrazo import config
from aerotrazo.detection import camera
from aerotrazo.detection.error import CameraError

FRAME = np.arange(6, dtype=np.uint8).reshape(1, 2, 3)


class FakeCapture:
    """Devuelve los resultados de `reads` en orden: un fotograma o None si falla."""

    reads: list = []
    opened = True

    def __init__(self, index, backend):
        self._reads = iter(self.reads)

    def isOpened(self):  # noqa: N802 (nombre de la API de OpenCV)
        return self.opened

    def set(self, prop, value):
        return True

    def read(self):
        frame = next(self._reads)
        return frame is not None, frame

    def release(self):
        pass


@pytest.fixture
def fake_capture(monkeypatch):
    monkeypatch.setattr(camera.cv2, "VideoCapture", FakeCapture)
    monkeypatch.setattr(FakeCapture, "opened", True)
    return FakeCapture


def test_read_returns_mirrored_frame(fake_capture, monkeypatch):
    monkeypatch.setattr(fake_capture, "reads", [FRAME])
    with camera.Camera() as cam:
        np.testing.assert_array_equal(cam.read(), FRAME[:, ::-1])


def test_isolated_failures_return_none_and_reset_the_count(fake_capture, monkeypatch):
    failures = [None] * (config.MAX_READ_FAILURES - 1)
    monkeypatch.setattr(fake_capture, "reads", [*failures, FRAME, *failures])
    with camera.Camera() as cam:
        results = [cam.read() for _ in range(2 * len(failures) + 1)]
    assert sum(frame is None for frame in results) == 2 * len(failures)


def test_too_many_consecutive_failures_raise(fake_capture, monkeypatch):
    monkeypatch.setattr(fake_capture, "reads", [None] * config.MAX_READ_FAILURES)
    with camera.Camera() as cam:
        for _ in range(config.MAX_READ_FAILURES - 1):
            assert cam.read() is None
        with pytest.raises(CameraError):
            cam.read()


def test_unavailable_camera_raises(fake_capture, monkeypatch):
    monkeypatch.setattr(fake_capture, "opened", False)
    with pytest.raises(CameraError):
        camera.Camera()


def test_read_after_close_raises(fake_capture):
    cam = camera.Camera()
    cam.close()
    with pytest.raises(CameraError):
        cam.read()
