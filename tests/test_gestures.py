"""Pruebas de detection/gestures.py con manos sintéticas, sin cámara ni mediapipe.

Casos: cada gesto; estabilidad durante varios fotogramas (se emite el último estable, salida
rápida de DRAW); histéresis cerca de los umbrales; un puño no es SELECT; la L es DRAW sin
allow_area; dos manos independientes; puntero en píxeles y recortado al fotograma; imagen no
cuadrada; sin manos.
Dependencias: pytest, numpy, detection.types.
"""
