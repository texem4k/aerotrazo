"""Renderer: compone la imagen final a partir del fotograma y del estado.

Orden: vídeo -> trazos -> borde del área -> overlays -> barra.

Dependencias: cv2, numpy, config, app_state, model.
Contratos:
- Renderer.render(frame, state) -> ndarray BGR nuevo, del mismo tamaño. Recibirá también
  la barra cuando exista Toolbar.
- draw_hud(image, lines): texto de depuración (FPS, gestos), en el sitio.
- Un único método interno pinta puntos + Brush; sirve para trazos, bordes y selección.
Notas:
- Objetivo: más de 20 FPS. Los trazos se pintan en una capa en caché, uint8 con color
  premultiplicado y alfa. Si Document.revision no cambia, no se toca; si solo se han
  añadido trazos, se pintan solo esos; si no, se rehace entera.
- Cada fotograma mezcla la capa con el vídeo (cv2, uint8) solo dentro del rectángulo que
  ocupan los trazos. Mezclar con numpy en float costaba hasta 20 ms a 1280x720.
- Trazo opaco: cv2 con LINE_AA ya mezcla los bordes con lo que hay debajo, así que dibujar
  sobre la capa de color y la de alfa da directamente el resultado premultiplicado.
- Trazo con opacidad: máscara del trazo completo, para que no se oscurezca donde se
  cruza, mezclada solo dentro de su cuadro delimitador.
- Pendiente: DASHED y DOTTED, repartiendo las marcas por longitud recorrida, no por punto.
"""

import cv2
import numpy as np

from .. import config
from ..app_state import AppState
from ..model.brush import Brush, BrushPattern
from ..model.document import Document

Box = tuple[int, int, int, int]  # left, top, right, bottom; right y bottom excluidos

_SUBPIXEL_BITS = 4  # cv2 dibuja con coordenadas en punto fijo: trazos más suaves
_SUBPIXEL_SCALE = 1 << _SUBPIXEL_BITS
_AA_MARGIN = 2  # px de más alrededor del trazo para el antialiasing
_OPAQUE = 255


class Renderer:
    """Mezcla el vídeo con los trazos del documento y los overlays del fotograma."""

    def __init__(self) -> None:
        self._revision: int | None = None
        self._strokes: tuple = ()  # trazos ya pintados en la capa, en orden
        self._color: np.ndarray | None = None  # uint8 alto x ancho x 3, premultiplicado
        self._alpha: np.ndarray | None = None  # uint8 alto x ancho
        self._transparency: np.ndarray | None = None  # 255 - alfa, en 3 canales
        self._box: Box | None = None  # rectángulo que ocupan los trazos

    def render(self, frame: np.ndarray, state: AppState) -> np.ndarray:
        self._update_layer(frame.shape[:2], state.document)
        image = frame.copy()
        if self._box is not None:
            region = _region(self._box)
            background = cv2.multiply(
                frame[region], self._transparency[region], scale=1 / _OPAQUE
            )
            image[region] = cv2.add(background, self._color[region])
        for stroke in state.overlays:
            _paint(image, None, stroke.points, stroke.brush)
        return image

    def _update_layer(self, shape: tuple[int, int], document: Document) -> None:
        if self._alpha is None or self._alpha.shape != shape:
            self._color = np.zeros((*shape, 3), dtype=np.uint8)
            self._alpha = np.zeros(shape, dtype=np.uint8)
            self._transparency = np.full((*shape, 3), _OPAQUE, dtype=np.uint8)
            self._strokes, self._box, self._revision = (), None, None
        if document.revision == self._revision:
            return

        strokes = document.strokes
        painted = len(self._strokes)
        # Stroke compara por identidad: el prefijo coincide si solo se han añadido trazos.
        if strokes[:painted] != self._strokes:
            self._color.fill(0)
            self._alpha.fill(0)
            self._transparency.fill(_OPAQUE)
            self._box, painted = None, 0
        for stroke in strokes[painted:]:
            box = _paint(self._color, self._alpha, stroke.points, stroke.brush)
            if box is not None:
                region = _region(box)
                self._transparency[region] = _OPAQUE - self._alpha[region][..., np.newaxis]
                self._box = _union(self._box, box)
        self._strokes = strokes
        self._revision = document.revision


def draw_hud(image: np.ndarray, lines: list[str]) -> None:
    for i, line in enumerate(lines):
        origin = (10, 30 + 30 * i)
        # Contorno oscuro para que se lea sobre cualquier fondo.
        cv2.putText(image, line, origin, cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 4)
        cv2.putText(image, line, origin, cv2.FONT_HERSHEY_SIMPLEX, 0.8, config.HUD_COLOR, 2)


def _paint(
    image: np.ndarray, alpha: np.ndarray | None, points: np.ndarray, brush: Brush
) -> Box | None:
    """Pinta los puntos con el pincel sobre image (y alpha, si hay); devuelve la zona tocada.

    image puede ser el fotograma o la capa premultiplicada: en ambos casos el color se
    mezcla igual, image = image * (1 - s) + color * s, con s la cobertura del trazo.
    """
    if brush.pattern is not BrushPattern.SOLID:
        raise NotImplementedError(f"patrón sin pintado todavía: {brush.pattern.name}")

    box = _stroke_box(points, brush.thickness, image.shape[:2])
    if box is None:
        return None

    if brush.opacity == 1:
        _draw(image, points, brush.thickness, brush.color)
        if alpha is not None:
            _draw(alpha, points, brush.thickness, _OPAQUE)
        return box

    left, top, right, bottom = box
    mask = np.zeros((bottom - top, right - left), dtype=np.uint8)
    _draw(mask, points - (left, top), brush.thickness, _OPAQUE)
    coverage = mask.astype(np.float32) * (brush.opacity / _OPAQUE)
    region = _region(box)
    weights = coverage[..., np.newaxis]
    image[region] = image[region] * (1 - weights) + np.array(brush.color) * weights
    if alpha is not None:
        alpha[region] = alpha[region] * (1 - coverage) + _OPAQUE * coverage
    return box


def _draw(image: np.ndarray, points: np.ndarray, thickness: int, color) -> None:
    """Línea antialiasing por los puntos; un solo punto es un círculo del mismo grosor."""
    fixed = np.rint(points * _SUBPIXEL_SCALE).astype(np.int32)
    if len(fixed) == 1:
        center = tuple(int(value) for value in fixed[0])
        radius = thickness * _SUBPIXEL_SCALE // 2
        cv2.circle(image, center, radius, color, cv2.FILLED, cv2.LINE_AA, _SUBPIXEL_BITS)
    else:
        cv2.polylines(image, [fixed], False, color, thickness, cv2.LINE_AA, _SUBPIXEL_BITS)


def _stroke_box(points: np.ndarray, thickness: int, shape: tuple[int, int]) -> Box | None:
    """Cuadro del trazo con su grosor, recortado a la imagen; None si queda fuera."""
    height, width = shape
    margin = thickness / 2 + _AA_MARGIN
    left, top = np.floor(points.min(axis=0) - margin).astype(int)
    right, bottom = np.ceil(points.max(axis=0) + margin).astype(int) + 1
    left, top = max(left, 0), max(top, 0)
    right, bottom = min(right, width), min(bottom, height)
    if left >= right or top >= bottom:
        return None
    return int(left), int(top), int(right), int(bottom)


def _region(box: Box) -> tuple[slice, slice]:
    left, top, right, bottom = box
    return np.s_[top:bottom, left:right]


def _union(box: Box | None, other: Box | None) -> Box | None:
    if box is None or other is None:
        return box or other
    return (
        min(box[0], other[0]),
        min(box[1], other[1]),
        max(box[2], other[2]),
        max(box[3], other[3]),
    )
