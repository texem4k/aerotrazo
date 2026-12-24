"""AeroTrazo: pizarra que se dibuja en el aire con la mano y la webcam."""

import os

# Sin esto, MSMF (Windows) tarda unos 12 s en abrir la cámara. OpenCV lo lee al importarse:
# debe definirse antes del primer `import cv2`.
os.environ.setdefault("OPENCV_VIDEOIO_MSMF_ENABLE_HW_TRANSFORMS", "0")
