"""Visual effects, EMA corner smoothing, and HUD drawing helpers."""

import math
import time

import cv2
import numpy as np

from .config import (
    COLOR_DOT_INNER,
    COLOR_GREEN,
    COLOR_WHITE,
    EMA_ALPHA,
    FONT,
    FONT_SCALE_SM,
)


def draw_clean_text(img, text, pos, font=FONT, scale=FONT_SCALE_SM,
                    color=COLOR_GREEN, thick=1):
    """Draw crisp single-pass anti-aliased text without ghosting."""
    x, y = int(pos[0]), int(pos[1])
    cv2.putText(img, text, (x, y), font, scale, color, thick, cv2.LINE_AA)


def render_portal_visuals(img, pts, line_color=COLOR_GREEN, dot_inner=COLOR_DOT_INNER):
    """Render the glowing portal polygon outline and 4 corner dots in a single blend pass."""
    pts_int = pts.astype(np.int32).reshape((-1, 1, 2))

    # 1. Translucent glow overlay
    overlay = img.copy()
    cv2.polylines(overlay, [pts_int], True, line_color, 6, cv2.LINE_AA)
    for pt in pts:
        cx, cy = int(pt[0]), int(pt[1])
        cv2.circle(overlay, (cx, cy), 12, line_color, -1, cv2.LINE_AA)

    # 2. Single alpha blend
    cv2.addWeighted(overlay, 0.35, img, 0.65, 0, img)

    # 3. Sharp outline and corner core dots
    cv2.polylines(img, [pts_int], True, line_color, 2, cv2.LINE_AA)
    for pt in pts:
        cx, cy = int(pt[0]), int(pt[1])
        cv2.circle(img, (cx, cy), 6, line_color, -1, cv2.LINE_AA)
        cv2.circle(img, (cx, cy), 3, dot_inner, -1, cv2.LINE_AA)


class ShockwaveTransition:
    """Expanding shockwave animation that sweeps across and replaces the screen filter."""

    def __init__(self, origin, new_filter, max_radius=1500, duration=0.60):
        self.ox, self.oy = int(origin[0]), int(origin[1])
        self.new_filter  = new_filter
        self.max_radius  = max_radius
        self.duration    = duration
        self.start_time  = time.time()
        self.active      = True
        self.sparks      = [
            {
                "angle": np.random.uniform(0, 2 * math.pi),
                "speed": np.random.uniform(600, 1500),
                "color": (50, int(np.random.randint(200, 255)), 90),
                "size": int(np.random.randint(3, 7)),
            }
            for _ in range(35)
        ]

    def render(self, frame_original, frame_filtered):
        now = time.time()
        elapsed = now - self.start_time
        progress = min(1.0, elapsed / self.duration)

        if progress >= 1.0:
            self.active = False
            return frame_filtered

        h, w = frame_original.shape[:2]
        radius = int(progress * self.max_radius)

        # Circular wave mask
        mask = np.zeros((h, w), dtype=np.uint8)
        cv2.circle(mask, (self.ox, self.oy), radius, 255, -1)

        output = frame_original.copy()
        output[mask == 255] = frame_filtered[mask == 255]

        # Cyber Green shockwave ring
        ring_thickness = max(2, int(18 * (1.0 - progress)))
        cv2.circle(output, (self.ox, self.oy), radius, COLOR_GREEN, ring_thickness + 3, cv2.LINE_AA)
        cv2.circle(output, (self.ox, self.oy), radius, COLOR_WHITE, ring_thickness, cv2.LINE_AA)

        # Energy spark particles
        for sp in self.sparks:
            dist = sp["speed"] * elapsed
            px = int(self.ox + dist * math.cos(sp["angle"]))
            py = int(self.oy + dist * math.sin(sp["angle"]))
            if 0 <= px < w and 0 <= py < h:
                cv2.circle(output, (px, py), sp["size"], sp["color"], -1, cv2.LINE_AA)

        return output


class EMAFilter:
    """Exponential Moving Average for jitter-free 2D portal corner tracking."""

    def __init__(self, alpha=EMA_ALPHA):
        self.alpha  = alpha
        self.smooth = None

    def update(self, points):
        if self.smooth is None:
            self.smooth = points.astype(np.float32).copy()
        else:
            self.smooth = (
                self.alpha * points.astype(np.float32)
                + (1.0 - self.alpha) * self.smooth
            )
        return self.smooth.copy()

    def reset(self):
        self.smooth = None