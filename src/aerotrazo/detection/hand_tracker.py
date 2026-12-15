"""HandTracker: localiza hasta dos manos y suaviza sus puntos.

Dependencias: cv2 (BGR a RGB), mediapipe, config, detection.types.
Contratos:
- detect(frame_bgr, timestamp_ms) -> list[Hand]; lista vacía si no hay manos.
- close() y uso con `with`.
Notas:
- MediaPipe 1.4.0 no incluye mp.solutions: usar HandLandmarker (Tasks) en modo VIDEO,
  num_hands=2 y el modelo hand_landmarker.task, que se descarga aparte.
- timestamp_ms debe crecer en cada llamada.
- Camera entrega la imagen espejada y eso invierte la lateralidad: corregirla aquí.
- El suavizado va por mano y se reinicia cuando la mano desaparece.
"""
