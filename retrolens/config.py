"""Configuration constants, MediaPipe landmark indices, colors, and filters."""

import cv2

WINDOW_TITLE = "RETROLENS AR - Peace Slingshot, Portal & Palm Reset"

# MediaPipe Hands landmark indices
LM_WRIST      = 0
LM_THUMB_CMC  = 1
LM_THUMB_MCP  = 2
LM_THUMB_IP   = 3
LM_THUMB_TIP  = 4
LM_INDEX_MCP  = 5
LM_INDEX_PIP  = 6
LM_INDEX_DIP  = 7
LM_INDEX_TIP  = 8
LM_MIDDLE_MCP = 9
LM_MIDDLE_PIP = 10
LM_MIDDLE_DIP = 11
LM_MIDDLE_TIP = 12
LM_RING_MCP   = 13
LM_RING_PIP   = 14
LM_RING_DIP   = 15
LM_RING_TIP   = 16
LM_PINKY_MCP  = 17
LM_PINKY_PIP  = 18
LM_PINKY_DIP  = 19
LM_PINKY_TIP  = 20

# Gesture detection thresholds
SLING_PINCH_DIST  = 0.052  # Right-hand thumb-to-index pinch threshold
SLING_MIN_PULL    = 110    # Minimum pixel pull distance between fork and pinch
PORTAL_TOUCH_DIST = 0.055  # Thumb-to-pinky touch threshold to switch portal filter

# Portal EMA smoothing factor
EMA_ALPHA = 0.70

# Gesture cooldowns (seconds)
FILTER_COOLDOWN = 1.5
RESET_COOLDOWN  = 1.2

# Downscaled MediaPipe detection resolution (~2ms per inference)
DETECT_W = 320
DETECT_H = 180

# Theme colors (BGR format - Cyber Green)
COLOR_GREEN      = (50, 240, 90)
COLOR_WHITE      = (255, 255, 255)
COLOR_PORTAL     = (50, 240, 90)
COLOR_DOT_INNER  = (255, 255, 255)
COLOR_SLING_BAND = (50, 240, 90)
COLOR_SLING_GLOW = (80, 255, 120)
COLOR_ENERGY     = (100, 255, 150)

# Available visual filters
FILTERS = ["NORMAL", "THERMAL", "CYBER_NEON", "SEPIA", "NEGATIVE", "PIXELATE", "GRAYSCALE"]

# HUD fonts
FONT          = cv2.FONT_HERSHEY_SIMPLEX
FONT_SCALE_SM = 0.55
FONT_SCALE_MD = 0.75
FONT_SCALE_LG = 1.0