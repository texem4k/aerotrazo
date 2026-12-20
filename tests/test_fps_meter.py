"""Pruebas de fps_meter.py con un reloj simulado.

Casos: sin medidas suficientes; ritmo constante; suavizado ante un salto; alpha no válido.
Dependencias: pytest.
"""

import pytest

from aerotrazo.fps_meter import FpsMeter


def tick_every(meter, interval, times, start=0.0):
    now = start
    for _ in range(times):
        meter.tick(now)
        now += interval
    return now


def test_reports_zero_until_two_ticks():
    meter = FpsMeter()
    assert meter.fps == 0.0
    assert meter.tick(10.0) == 0.0


def test_constant_rate():
    meter = FpsMeter(alpha=0.5)
    tick_every(meter, 0.04, times=5)
    assert meter.fps == pytest.approx(25)


def test_smooths_a_single_slow_frame():
    meter = FpsMeter(alpha=0.1)
    now = tick_every(meter, 0.04, times=5)
    meter.tick(now + 0.06)
    assert 20 < meter.fps < 25


@pytest.mark.parametrize("alpha", [0, 1.5])
def test_rejects_invalid_alpha(alpha):
    with pytest.raises(ValueError):
        FpsMeter(alpha)
