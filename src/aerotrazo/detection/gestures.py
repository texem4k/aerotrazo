"""GestureRecognizer: clasifica el gesto de cada mano.

Dependencias: numpy, config, detection.types. Sin cv2 ni mediapipe.
Contrato: recognize(hands, frame_size, allow_area) -> list[GestureEvent];
frame_size = (ancho, alto), no el shape de numpy (alto, ancho).
Gestos: DRAW índice; POINT índice y corazón; OPEN mano abierta; ERASE puño;
        SELECT pellizco; AREA pulgar e índice en L.
Notas:
- Estabilidad por mano: mientras un gesto nuevo se confirma, se emite el último estable,
  nunca NONE. Entrar en un gesto exige config.N_FRAMES fotogramas seguidos; salir de DRAW,
  solo 1-2, para no dejar una cola de puntos al final del trazo.
- Histéresis en los umbrales (pellizco, dedo extendido): uno para entrar y otro para
  salir, para que el gesto no parpadee cerca del límite.
- SELECT exige además el índice no plegado: en un puño, la punta del pulgar queda junto
  al índice y se confundiría con un pellizco.
- AREA solo si allow_area (modo AREA); si no, la L cuenta como DRAW, porque un pulgar
  suelto al dibujar no debe cortar el trazo.
- Puntero: punta del índice; en SELECT, centro del pellizco; en ERASE, centro de la palma.
  Se recorta al fotograma: MediaPipe puede dar coordenadas algo fuera de 0-1.
- Medir distancias en píxeles y relativas al tamaño de la mano: las coordenadas
  normalizadas deforman los ángulos si la imagen no es cuadrada.
"""
