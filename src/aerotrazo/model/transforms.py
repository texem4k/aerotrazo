"""Transformaciones de un trazo: aplican a Stroke las matemáticas de geometry.py.

Las usa actions/transform.py, que traduce los gestos en desplazamiento, factor y ángulo.

Dependencias: model.document, model.geometry.
Contratos (devuelven un Stroke nuevo con el mismo Brush):
- translate(stroke, dx, dy).
- scale(stroke, factor) y rotate(stroke, angle), respecto al centro del trazo.
Notas:
- Escalar no cambia el grosor, que pertenece al Brush.
- Al combinarlas, escalar antes de rotar: rotar puede mover el centro del cuadro delimitador.
"""

from dataclasses import replace

from aerotrazo.model import geometry
from aerotrazo.model.document import Stroke


def translate(stroke: Stroke, dx: float, dy: float) -> Stroke:
    return replace(stroke, points=geometry.translate(stroke.points, dx, dy))


def scale(stroke: Stroke, factor: float) -> Stroke:
    origin = geometry.center(stroke.points)
    return replace(stroke, points=geometry.scale(stroke.points, factor, origin))


def rotate(stroke: Stroke, angle: float) -> Stroke:
    origin = geometry.center(stroke.points)
    return replace(stroke, points=geometry.rotate(stroke.points, angle, origin))
