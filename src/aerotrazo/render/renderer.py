"""Renderer: compone la imagen final a partir del fotograma y del estado.

Orden: vídeo -> trazos -> borde del área -> overlays -> barra.

Dependencias: cv2, numpy, config, app_state, toolbar, model.
Contratos:
- render(frame, state, toolbar) -> ndarray BGR nuevo, del mismo tamaño.
- Un único método interno pinta puntos + Brush; sirve para trazos, bordes y selección.
Notas:
- Objetivo: más de 20 FPS. Guardar en caché el lienzo de trazos y rehacerlo solo cuando
  cambie Document.revision.
- La opacidad se aplica al trazo completo, para que no se oscurezca donde se cruza, y
  solo dentro de su cuadro delimitador, para no mezclar el fotograma entero.
- Repartir las marcas de DASHED y DOTTED por longitud recorrida, no por punto.
"""
