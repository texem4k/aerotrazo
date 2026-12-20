"""FpsMeter: mide los fotogramas por segundo del bucle completo.

Dependencias: config.
Contrato: tick(now) una vez por vuelta, con `now` en segundos (time.perf_counter());
devuelve los FPS suavizados, o 0.0 hasta tener dos medidas.
Notas:
- Mide el tiempo entre vueltas, no lo que tarda una parte: así cuenta captura,
  detección y pintado.
- `now` llega como parámetro para poder probarlo sin reloj real.
"""

from . import config


class FpsMeter:
    """Media exponencial del intervalo entre vueltas del bucle."""

    def __init__(self, alpha: float = config.FPS_METER_ALPHA) -> None:
        if not 0 < alpha <= 1:
            raise ValueError(f"alpha debe estar en (0, 1]: {alpha}")
        self._alpha = alpha
        self._last: float | None = None
        self._interval: float | None = None

    @property
    def fps(self) -> float:
        if not self._interval:
            return 0.0
        return 1 / self._interval

    def tick(self, now: float) -> float:
        if self._last is not None:
            elapsed = now - self._last
            if self._interval is None:
                self._interval = elapsed
            else:
                self._interval += self._alpha * (elapsed - self._interval)
        self._last = now
        return self.fps
