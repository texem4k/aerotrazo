"""Geometría pura para mover, escalar y rotar puntos.

Dependencias: numpy.
Contratos (points Nx2; devuelven un array nuevo, sin modificar el original):
- center(points) -> (x, y), centro del cuadro delimitador.
- translate(points, dx, dy), scale(points, factor, origin), rotate(points, angle, origin).
- bounding_box(points) -> (left, top, right, bottom).
Notas:
- Ángulos en radianes. En píxeles la Y crece hacia abajo: positivo = giro horario en pantalla.
- scale exige factor > 0. No cambia el grosor, que pertenece al Brush.
"""
