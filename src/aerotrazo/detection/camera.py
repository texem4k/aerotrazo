"""Camera: captura de la webcam.

Dependencias: cv2, config.
Contratos:
- read() -> ndarray | None: fotograma BGR (alto x ancho x 3) ya espejado; None si falla.
- fps: media reciente. close() y uso con `with`.
Notas:
- Backend: CAP_DSHOW en Windows, CAP_V4L2 en Linux.
- La resolución pedida puede no concederse: usar siempre la del fotograma recibido.
"""
