"""Brush: describe el aspecto de un trazo, sin dibujarlo.

Lo usan el usuario al dibujar y la app para sus indicadores (p. ej. perímetro de selección).

Dependencias: ninguna del paquete.
Contratos:
- BrushPattern (Enum): SOLID, DASHED, DOTTED; ampliable (spray, texturas...).
- Brush: color (BGR, enteros 0-255), thickness (px, entero), opacity (0-1), pattern,
  spacing (separación entre marcas, en múltiplos del grosor; SOLID lo ignora).
Notas:
- Dataclass inmutable: cambiar el pincel actual no altera los trazos ya dibujados.
- Validar tipos y rangos al crear: OpenCV exige enteros para color y grosor.
- Cada patrón nuevo necesita su pintado en render/renderer.py.
"""

from dataclasses import dataclass
from enum import Enum, auto
from numbers import Integral


class BrushPattern(Enum):
    SOLID = auto()
    DASHED = auto()
    DOTTED = auto()


@dataclass(frozen=True)
class Brush:
    color: tuple[int, int, int]
    thickness: int
    opacity: float = 1.0
    pattern: BrushPattern = BrushPattern.SOLID
    spacing: float = 2.0

    def __post_init__(self) -> None:
        if len(self.color) != 3 or not all(
            isinstance(channel, Integral) and 0 <= channel <= 255 for channel in self.color
        ):
            raise ValueError(f"color debe tener 3 enteros entre 0 y 255: {self.color}")
        if not isinstance(self.thickness, Integral) or self.thickness < 1:
            raise ValueError(f"thickness debe ser un entero de al menos 1: {self.thickness}")
        if not 0 <= self.opacity <= 1:
            raise ValueError(f"opacity debe estar entre 0 y 1: {self.opacity}")
        if self.spacing <= 0:
            raise ValueError(f"spacing debe ser mayor que 0: {self.spacing}")
