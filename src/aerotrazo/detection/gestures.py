"""GestureRecognizer: clasifica el gesto de cada mano.

Dependencias: numpy, config, detection.types. Sin cv2 ni mediapipe.
Contrato: recognize(hands, frame_size) -> list[GestureEvent]; frame_size = (ancho, alto).
Gestos: DRAW índice; POINT índice y corazón; OPEN mano abierta; ERASE puño;
        SELECT pellizco; AREA pulgar e índice en L.
Notas:
- Un gesto se acepta tras varios fotogramas seguidos; el contador va por mano.
- Puntero: punta del índice; en SELECT, centro del pellizco; en ERASE, centro de la palma.
- Medir distancias en píxeles y relativas al tamaño de la mano: las coordenadas
  normalizadas deforman los ángulos si la imagen no es cuadrada.
"""
