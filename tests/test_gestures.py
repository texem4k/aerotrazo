"""Pruebas de detection/gestures.py con manos sintéticas, sin cámara ni mediapipe.

Casos: cada gesto; mano girada; estabilidad durante varios fotogramas (se emite el último
estable, salida rápida de DRAW); histéresis cerca de los umbrales; dos manos
independientes; mano que desaparece; puntero en píxeles y recortado al fotograma; imagen no
cuadrada; sin manos.
Pendiente con SELECT y AREA: un puño no es SELECT; la L es DRAW sin allow_area.
Dependencias: pytest, numpy, config, detection.
"""

import math

import numpy as np
import pytest

from aerotrazo import config
from aerotrazo.detection.gestures import GestureRecognizer
from aerotrazo.detection.types import Gesture, Hand, Handedness

FRAME_SIZE = (1280, 720)
EXTENDED = 1.35  # ratio dist(punta, muñeca) / dist(PIP, muñeca) de un dedo estirado
FOLDED = 0.7
BETWEEN_THRESHOLDS = (config.FINGER_EXTENDED_ON + config.FINGER_EXTENDED_OFF) / 2

# Mano derecha vertical en píxeles, muñeca en el origen y dedos hacia arriba (y negativa).
_KNUCKLES = {5: (-30, -100), 9: (-10, -105), 13: (10, -100), 17: (30, -90)}
_THUMB = [(-25, -20), (-45, -40), (-60, -60), (-70, -80)]
_PROXIMAL = 30  # px del nudillo a la PIP


def finger_points(knuckle, ratio):
    """PIP, DIP y punta de un dedo recto hacia arriba con el ratio pedido."""
    knuckle = np.array(knuckle, dtype=float)
    up = np.array([0.0, -1.0])
    pip = knuckle + up * _PROXIMAL
    # Punta = pip + up * t, con |punta| = ratio * |pip| (muñeca en el origen).
    along = up @ pip
    t = -along + math.sqrt(along**2 - (pip @ pip) * (1 - ratio**2))
    tip = pip + up * t
    return [pip, (pip + tip) / 2, tip]


def make_hand(
    ratios=(EXTENDED, FOLDED, FOLDED, FOLDED),
    handedness=Handedness.RIGHT,
    angle=0.0,
    center=(640, 500),
    frame_size=FRAME_SIZE,
):
    """Hand con los ratios de (índice, corazón, anular, meñique), girada y desplazada."""
    points = [(0, 0), *_THUMB]
    for knuckle, ratio in zip(_KNUCKLES.values(), ratios, strict=True):
        points += [knuckle, *finger_points(knuckle, ratio)]
    cos, sin = math.cos(angle), math.sin(angle)
    rotation = np.array([[cos, sin], [-sin, cos]])
    pixels = np.array(points) @ rotation + center
    return Hand(pixels / frame_size, handedness, confidence=1.0)


DRAW = (EXTENDED, FOLDED, FOLDED, FOLDED)
POINT = (EXTENDED, EXTENDED, FOLDED, FOLDED)
OPEN = (EXTENDED, EXTENDED, EXTENDED, EXTENDED)
ERASE = (FOLDED, FOLDED, FOLDED, FOLDED)


def feed(recognizer, hands, frames, frame_size=FRAME_SIZE):
    """Pasa las mismas manos varios fotogramas y devuelve los eventos del último."""
    events = []
    for _ in range(frames):
        events = recognizer.recognize(hands, frame_size)
    return events


def gestures_over(recognizer, hand, frames):
    return [recognizer.recognize([hand], FRAME_SIZE)[0].gesture for _ in range(frames)]


@pytest.mark.parametrize(
    ("ratios", "expected"),
    [
        (DRAW, Gesture.DRAW),
        (POINT, Gesture.POINT),
        (OPEN, Gesture.OPEN),
        (ERASE, Gesture.ERASE),
        ((FOLDED, FOLDED, FOLDED, EXTENDED), Gesture.NONE),
    ],
)
def test_each_gesture(ratios, expected):
    [event] = feed(GestureRecognizer(), [make_hand(ratios)], config.N_FRAMES)
    assert event.gesture is expected
    assert event.handedness is Handedness.RIGHT


@pytest.mark.parametrize("angle", [math.pi / 2, math.pi, -math.pi / 3])
def test_rotated_hand(angle):
    hand = make_hand(DRAW, angle=angle, center=(640, 360))
    [event] = feed(GestureRecognizer(), [hand], config.N_FRAMES)
    assert event.gesture is Gesture.DRAW


def test_measures_in_pixels_on_non_square_frame():
    # Con la mano en horizontal en una imagen muy apaisada, medir en coordenadas
    # normalizadas acorta el índice por debajo del umbral y daría ERASE.
    frame_size = (1920, 480)
    ratios = (config.FINGER_EXTENDED_ON + 0.1, FOLDED, FOLDED, FOLDED)
    hand = make_hand(ratios, angle=math.pi / 2, center=(960, 240), frame_size=frame_size)
    [event] = feed(GestureRecognizer(), [hand], config.N_FRAMES, frame_size)
    assert event.gesture is Gesture.DRAW


def test_new_gesture_needs_n_frames_and_emits_last_stable_meanwhile():
    recognizer = GestureRecognizer()
    gestures = gestures_over(recognizer, make_hand(OPEN), config.N_FRAMES)
    assert gestures == [Gesture.NONE] * (config.N_FRAMES - 1) + [Gesture.OPEN]
    gestures = gestures_over(recognizer, make_hand(ERASE), config.N_FRAMES)
    assert gestures == [Gesture.OPEN] * (config.N_FRAMES - 1) + [Gesture.ERASE]


def test_leaving_draw_is_fast():
    recognizer = GestureRecognizer()
    feed(recognizer, [make_hand(DRAW)], config.N_FRAMES)
    gestures = gestures_over(recognizer, make_hand(OPEN), config.DRAW_EXIT_FRAMES)
    assert gestures[-1] is Gesture.OPEN
    assert config.DRAW_EXIT_FRAMES < config.N_FRAMES


def test_single_frame_flicker_is_ignored():
    recognizer = GestureRecognizer()
    feed(recognizer, [make_hand(DRAW)], config.N_FRAMES)
    hands = [make_hand(DRAW), make_hand(OPEN), make_hand(DRAW), make_hand(DRAW)]
    gestures = [recognizer.recognize([hand], FRAME_SIZE)[0].gesture for hand in hands]
    assert gestures == [Gesture.DRAW] * 4


def test_hysteresis_keeps_finger_state_between_thresholds():
    between = (BETWEEN_THRESHOLDS, FOLDED, FOLDED, FOLDED)

    fresh = GestureRecognizer()
    [event] = feed(fresh, [make_hand(between)], config.N_FRAMES)
    assert event.gesture is Gesture.ERASE  # no llega a ON: el índice sigue plegado

    drawing = GestureRecognizer()
    feed(drawing, [make_hand(DRAW)], config.N_FRAMES)
    [event] = feed(drawing, [make_hand(between)], config.N_FRAMES)
    assert event.gesture is Gesture.DRAW  # no baja de OFF: el índice sigue extendido


def test_hands_are_independent():
    recognizer = GestureRecognizer()
    right = make_hand(DRAW, Handedness.RIGHT, center=(900, 500))
    feed(recognizer, [right], config.N_FRAMES)
    left = make_hand(OPEN, Handedness.LEFT, center=(300, 500))
    events = feed(recognizer, [right, left], config.N_FRAMES)
    gestures = {event.handedness: event.gesture for event in events}
    assert gestures == {Handedness.RIGHT: Gesture.DRAW, Handedness.LEFT: Gesture.OPEN}


def test_hand_state_is_forgotten_when_it_disappears():
    recognizer = GestureRecognizer()
    feed(recognizer, [make_hand(DRAW)], config.N_FRAMES)
    assert recognizer.recognize([], FRAME_SIZE) == []
    [event] = recognizer.recognize([make_hand(DRAW)], FRAME_SIZE)
    assert event.gesture is Gesture.NONE


def test_pointer_is_index_tip_in_pixels():
    hand = make_hand(DRAW)
    [event] = feed(GestureRecognizer(), [hand], config.N_FRAMES)
    np.testing.assert_allclose(event.pointer, hand.points[8] * FRAME_SIZE, atol=1e-3)


def test_erase_pointer_is_palm_center():
    hand = make_hand(ERASE)
    [event] = feed(GestureRecognizer(), [hand], config.N_FRAMES)
    palm = hand.points[[0, 5, 9, 13, 17]].mean(axis=0) * FRAME_SIZE
    np.testing.assert_allclose(event.pointer, palm, atol=1e-3)


def test_pointer_is_clipped_to_frame():
    hand = make_hand(DRAW, center=(640, 100))  # la punta del índice queda por encima
    [event] = feed(GestureRecognizer(), [hand], config.N_FRAMES)
    assert event.pointer[1] == 0


def test_no_hands():
    assert GestureRecognizer().recognize([], FRAME_SIZE) == []
