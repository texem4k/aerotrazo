"""DrawingArea: rectángulo fuera del cual no se dibuja.

Dependencias: numpy.
Contratos:
- DrawingArea: left, top, right, bottom en píxeles. Inmutable.
- from_corners(a, b): acepta las esquinas en cualquier orden.
- contains(point) -> bool.
- outline() -> ndarray Nx2 cerrado, para pintar el borde con un Brush.
Notas:
- Sin área definida (None) se dibuja en todo el lienzo.
- Aquí solo va la geometría; el gesto con dos manos está en actions/area.py.
"""
