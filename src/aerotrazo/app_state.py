"""AppState: estado compartido de la aplicación. Solo datos, sin lógica de gestos.

Dependencias: model, config (valores iniciales). No importa app, toolbar ni actions (ciclos).
Contratos:
- Mode (Enum): DRAW (dibujar y borrar), SELECT (seleccionar y transformar), AREA.
- AppState: mode, brush (pincel actual), document, area (DrawingArea | None),
  selected_id (int | None), overlays (list[Stroke]).
Notas:
- overlays: trazos temporales (trazo en curso, perímetros). Se pintan, pero no se guardan.
"""

from dataclasses import dataclass, field
from enum import Enum, auto

from . import config
from .model.brush import Brush
from .model.document import Document, Stroke
from .model.drawing_area import DrawingArea


class Mode(Enum):
    DRAW = auto()
    SELECT = auto()
    AREA = auto()


@dataclass
class AppState:
    mode: Mode = Mode.DRAW
    brush: Brush = Brush(color=config.DEFAULT_COLOR, thickness=config.DEFAULT_THICKNESS)
    document: Document = field(default_factory=Document)
    area: DrawingArea | None = None
    selected_id: int | None = None
    overlays: list[Stroke] = field(default_factory=list)
