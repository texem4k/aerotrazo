"""Transformaciones de un trazo: aplican a Stroke las matemáticas de geometry.py.

Las usa actions/transform.py, que traduce los gestos en desplazamiento, factor y ángulo.

Dependencias: model.document, model.geometry.
Contratos (devuelven un Stroke nuevo con el mismo Brush):
- translate(stroke, dx, dy).
- scale(stroke, factor, origin=None) y rotate(stroke, angle, origin=None), respecto a
  origin; sin él, respecto al centro del trazo.
Notas:
- Escalar no cambia el grosor, que pertenece al Brush.
- Rotar mueve el centro del cuadro delimitador: al encadenar transformaciones, fijar el
  origin una vez (p. ej. el centro del trazo original) para que el pivote no se desplace.
"""

from dataclasses import replace

from aerotrazo.model import geometry
from aerotrazo.model.document import Stroke
from aerotrazo.model.geometry import Point


def translate(stroke: Stroke, dx: float, dy: float) -> Stroke:
    return replace(stroke, points=geometry.translate(stroke.points, dx, dy))


def scale(stroke: Stroke, factor: float, origin: Point | None = None) -> Stroke:
    if origin is None:
        origin = geometry.center(stroke.points)
    return replace(stroke, points=geometry.scale(stroke.points, factor, origin))


def rotate(stroke: Stroke, angle: float, origin: Point | None = None) -> Stroke:
    if origin is None:
        origin = geometry.center(stroke.points)
    return replace(stroke, points=geometry.rotate(stroke.points, angle, origin))
