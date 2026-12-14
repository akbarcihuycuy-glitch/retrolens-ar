"""Real-time OpenCV visual filter engine."""

import cv2
import numpy as np


class FilterEngine:
    _SEPIA_KERNEL = np.array(
        [[0.272, 0.349, 0.393],
         [0.534, 0.686, 0.769],
         [0.131, 0.168, 0.189]], dtype=np.float32
    )

    @staticmethod
    def apply(frame, filter_name):
        if filter_name == "NORMAL":
            return frame
        if filter_name == "THERMAL":
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            return cv2.applyColorMap(gray, cv2.COLORMAP_JET)
        if filter_name == "CYBER_NEON":
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            neon = cv2.applyColorMap(gray, cv2.COLORMAP_MAGMA)
            return cv2.addWeighted(frame, 0.3, neon, 0.7, 0)
        if filter_name == "GRAYSCALE":
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            return cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
        if filter_name == "SEPIA":
            f = frame.astype(np.float32)
            sepia = f @ FilterEngine._SEPIA_KERNEL
            return np.clip(sepia, 0, 255).astype(np.uint8)
        if filter_name == "NEGATIVE":
            return cv2.bitwise_not(frame)
        if filter_name == "PIXELATE":
            h, w = frame.shape[:2]
            block = max(8, min(w, h) // 24)
            sw, sh = max(1, w // block), max(1, h // block)
            small = cv2.resize(frame, (sw, sh), interpolation=cv2.INTER_LINEAR)
            return cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST)
        return frame