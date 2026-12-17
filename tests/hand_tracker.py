"""Fichero python pa probar si funciona la cámara y el mediapipe"""

import time

import cv2

from aerotrazo import config
from aerotrazo.detection.camera import Camera, average_fps, calculate_fps
from aerotrazo.detection.hand_tracker import HandTracker, draw_skeleton


def main():
    try:
        with Camera() as cam, HandTracker() as tracker:
            count = 1
            average = 0
            t0 = time.monotonic()
            last = -1
            while True:
                frame = cam.read()
                fps = calculate_fps(cam)
                if frame is None:
                    continue
                ts = max(int((time.monotonic() - t0) * 1000), last + 1)
                last = ts
                average = fps if count == 1 else average_fps(average, count, fps, config.FPS)
                hands = tracker.detect(frame, ts)
                draw_skeleton(frame, hands)
                count += 1
                for i, hand in enumerate(hands):
                    cv2.putText(
                        frame,
                        f"{hand.handedness.name} {hand.confidence:.2f}",
                        (10, 90 + 30 * i),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        (0, 255, 255),
                        2,
                    )
                cv2.putText(
                    frame,
                    "FPS: " + str(average),
                    (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 0, 255),
                    2,
                )
                cv2.imshow("AeroTrazo", frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
    finally:
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
