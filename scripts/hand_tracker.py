"""Prueba manual de la cámara y de MediaPipe: dibuja el esqueleto de la mano y los FPS.

Uso, con el entorno activo: python scripts/hand_tracker.py. Se cierra con `q`.
"""

import time

import cv2

from aerotrazo.detection.camera import Camera
from aerotrazo.detection.hand_tracker import HandTracker, draw_skeleton
from aerotrazo.fps_meter import FpsMeter

FONT = cv2.FONT_HERSHEY_SIMPLEX


def main():
    meter = FpsMeter()
    try:
        with Camera() as cam, HandTracker() as tracker:
            while True:
                frame = cam.read()
                if frame is not None:
                    now = time.monotonic()
                    hands = tracker.detect(frame, int(now * 1000))
                    draw_skeleton(frame, hands)
                    for i, hand in enumerate(hands):
                        label = f"{hand.handedness.name} {hand.confidence:.2f}"
                        cv2.putText(frame, label, (10, 90 + 30 * i), FONT, 1, (0, 255, 255), 2)
                    fps = meter.tick(time.perf_counter())
                    cv2.putText(frame, f"FPS: {fps:.0f}", (10, 30), FONT, 1, (0, 0, 255), 2)
                    cv2.imshow("AeroTrazo", frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
    finally:
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
