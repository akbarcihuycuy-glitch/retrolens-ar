"""
RETROLENS AR - Tri-Gesture System: Peace-Slingshot, Portal 4-Sudut & Open Palm Reset
====================================================================================
Gestur Interaktif & 100% Bebas Bentrok:
  1. 🏹 POSE KETAPEL (Tangan Kiri Peace ✌️ + Tangan Kanan Cubit 🤏):
     - Tangan Kiri: Peace Sign Lebar ✌️ (Telunjuk & Jari Tengah membentuk garpu ketapel).
     - Tangan Kanan: Mencubit (Pinch 🤏 Jempol & Telunjuk) lalu menarik karet ke belakang.
     - Ketapel otomatis mengambil filter dari portal terakhir sebagai amunisi!
     - KETIKA CUBITAN DILEPAS (Tembak) -> BOOM! Shockwave & GAMBAR SEPENUHNYA TERGANTI!

  2. 🌀 POSE PORTAL ASLI (2 Tangan Terbuka 4 Sudut):
     - Acungkan 2 tangan terbuka (Jempol kiri, Telunjuk kiri, Telunjuk kanan, Jempol kanan).
     - Auto-sort Kiri & Kanan (tidak memutar / anti-flip).
     - Filter aktif di DALAM kotak portal dengan EMA smoothing & neon glow.
     - Sentuh jempol & kelingking -> Ganti filter portal (cooldown 1.5s).

  3.  RESET TELAPAK TANGAN (Open Palm / STOP Pose ):
     - Angkat 1 telapak tangan terbuka dengan 5 jari terbentang lebar menghadap kamera.
     - Seketika SEMUA FILTER DIRESET ke NORMAL (kamera asli) dengan kilatan visual!

  4. ⚡ NATIVE ZERO-LATENCY & CLEAN CRISP HUD:
     - Menggunakan Windows Media Foundation (MSMF) 30-60 FPS tanpa delay.
     - Teks HUD bersih satu warna hijau (Cyber Green) tanpa efek double/ghosting.
"""

import sys
import cv2
import mediapipe as mp
import numpy as np
import time
import math
import threading
from collections import deque

# Paksa stdout UTF-8
if sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8", "utf-8-sig"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


# ─────────────────────────────────────────────────────────────────────────────
# DETEKSI GPU CUDA
# ─────────────────────────────────────────────────────────────────────────────

CUDA_AVAILABLE = False
try:
    _n = cv2.cuda.getCudaEnabledDeviceCount()
    if _n > 0:
        CUDA_AVAILABLE = True
        print(f"[GPU] [OK] CUDA OpenCV terdeteksi ({_n} device).")
    else:
        print("[GPU] [--] OpenCV CPU mode (High Performance SIMD).")
except AttributeError:
    print("[GPU] [--] OpenCV CPU mode (High Performance SIMD).")


# ─────────────────────────────────────────────────────────────────────────────
# KONSTANTA & KONFIGURASI
# ─────────────────────────────────────────────────────────────────────────────

WINDOW_TITLE = "RETROLENS - AR Peace Slingshot, Portal & Palm Reset"

# Landmark MediaPipe Hands
LM_WRIST       = 0
LM_THUMB_CMC   = 1
LM_THUMB_MCP   = 2
LM_THUMB_IP    = 3
LM_THUMB_TIP   = 4
LM_INDEX_MCP   = 5
LM_INDEX_PIP   = 6
LM_INDEX_DIP   = 7
LM_INDEX_TIP   = 8
LM_MIDDLE_MCP  = 9
LM_MIDDLE_PIP  = 10
LM_MIDDLE_DIP  = 11
LM_MIDDLE_TIP  = 12
LM_RING_MCP    = 13
LM_RING_PIP    = 14
LM_RING_DIP    = 15
LM_RING_TIP    = 16
LM_PINKY_MCP   = 17
LM_PINKY_PIP   = 18
LM_PINKY_DIP   = 19
LM_PINKY_TIP   = 20

# Threshold deteksi gestur yang presisi
SLING_PINCH_DIST  = 0.052    # Jarak cubit jempol-telunjuk tangan kanan (Pinch 🤏)
SLING_MIN_PULL    = 110      # Jarak minimal tarik piksel antara Peace Kiri & Cubit Kanan
PORTAL_TOUCH_DIST = 0.055    # Jarak sentuh jempol & kelingking untuk ganti filter portal

# Smoothing factor portal
EMA_ALPHA = 0.70

# Cooldown
FILTER_COOLDOWN = 1.5
RESET_COOLDOWN  = 1.2

# Resolusi deteksi MediaPipe Lite (~2ms per inferensi)
DETECT_W = 320
DETECT_H = 180

# Warna Tema (Satu Warna Hijau Cyber Bersih & Tajam)
COLOR_GREEN     = (50,  240,  90)   # Cyber Green Utama
COLOR_WHITE     = (255, 255, 255)
COLOR_PORTAL    = (50,  240,  90)
COLOR_DOT_INNER = (255, 255, 255)
COLOR_SLING_BAND= (50,  240,  90)
COLOR_SLING_GLOW= (80,  255, 120)
COLOR_ENERGY    = (100, 255, 150)

# Daftar Filter Lengkap
FILTERS = ["NORMAL", "THERMAL", "CYBER_NEON", "SEPIA", "NEGATIVE", "PIXELATE", "GRAYSCALE"]

# Font
FONT          = cv2.FONT_HERSHEY_SIMPLEX
FONT_SCALE_SM = 0.55
FONT_SCALE_MD = 0.75
FONT_SCALE_LG = 1.0


# ─────────────────────────────────────────────────────────────────────────────
# UTILITAS GAMBAR TEKS BERSIH (SINGLE PASS - TANPA DOUBLE GHOSTING)
# ─────────────────────────────────────────────────────────────────────────────

def draw_clean_text(img, text, pos, font=FONT, scale=FONT_SCALE_SM,
                    color=COLOR_GREEN, thick=1):
    """Menulis teks bersih dan tajam 1 pass (tanpa bayangan double) dengan warna hijau."""
    x, y = int(pos[0]), int(pos[1])
    cv2.putText(img, text, (x, y), font, scale, color, thick, cv2.LINE_AA)


def render_portal_visuals(img, pts, line_color=COLOR_GREEN, dot_inner=COLOR_DOT_INNER):
    """Menggambar outline poligon portal + 4 glowing dot dalam 1 single pass cepat."""
    pts_int = pts.astype(np.int32).reshape((-1, 1, 2))
    
    # 1. Overlay transparan untuk efek glow hijau
    overlay = img.copy()
    cv2.polylines(overlay, [pts_int], True, line_color, 6, cv2.LINE_AA)
    for pt in pts:
        cx, cy = int(pt[0]), int(pt[1])
        cv2.circle(overlay, (cx, cy), 12, line_color, -1, cv2.LINE_AA)
        
    # 2. Blend 1 kali saja
    cv2.addWeighted(overlay, 0.35, img, 0.65, 0, img)
    
    # 3. Garis tajam & titik inti langsung ke frame
    cv2.polylines(img, [pts_int], True, line_color, 2, cv2.LINE_AA)
    for pt in pts:
        cx, cy = int(pt[0]), int(pt[1])
        cv2.circle(img, (cx, cy), 6, line_color, -1, cv2.LINE_AA)
        cv2.circle(img, (cx, cy), 3, dot_inner,  -1, cv2.LINE_AA)


# ─────────────────────────────────────────────────────────────────────────────
# KELAS FILTER ENGINE (FULL-SCREEN & ROI)
# ─────────────────────────────────────────────────────────────────────────────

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
        elif filter_name == "THERMAL":
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            return cv2.applyColorMap(gray, cv2.COLORMAP_JET)
        elif filter_name == "CYBER_NEON":
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            neon = cv2.applyColorMap(gray, cv2.COLORMAP_MAGMA)
            return cv2.addWeighted(frame, 0.3, neon, 0.7, 0)
        elif filter_name == "GRAYSCALE":
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            return cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
        elif filter_name == "SEPIA":
            f = frame.astype(np.float32)
            sepia = f @ FilterEngine._SEPIA_KERNEL
            return np.clip(sepia, 0, 255).astype(np.uint8)
        elif filter_name == "NEGATIVE":
            return cv2.bitwise_not(frame)
        elif filter_name == "PIXELATE":
            h, w = frame.shape[:2]
            block = max(8, min(w, h) // 24)
            sw, sh = max(1, w // block), max(1, h // block)
            small = cv2.resize(frame, (sw, sh), interpolation=cv2.INTER_LINEAR)
            return cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST)
        return frame


# ─────────────────────────────────────────────────────────────────────────────
# EFEK SHOCKWAVE / LEDAKAN TRANSISI LAYAR
# ─────────────────────────────────────────────────────────────────────────────

class ShockwaveTransition:
    """Animasi gelombang kejut yang menyapu dan mengganti seluruh layar."""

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
                "size": np.random.randint(3, 7)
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

        # Mask lingkaran gelombang
        mask = np.zeros((h, w), dtype=np.uint8)
        cv2.circle(mask, (self.ox, self.oy), radius, 255, -1)

        output = frame_original.copy()
        output[mask == 255] = frame_filtered[mask == 255]

        # Cincin energi Shockwave hijau
        ring_thickness = max(2, int(18 * (1.0 - progress)))
        cv2.circle(output, (self.ox, self.oy), radius, COLOR_GREEN, ring_thickness + 3, cv2.LINE_AA)
        cv2.circle(output, (self.ox, self.oy), radius, COLOR_WHITE, ring_thickness, cv2.LINE_AA)

        # Percikan partikel energi
        for sp in self.sparks:
            dist = sp["speed"] * elapsed
            px = int(self.ox + dist * math.cos(sp["angle"]))
            py = int(self.oy + dist * math.sin(sp["angle"]))
            if 0 <= px < w and 0 <= py < h:
                cv2.circle(output, (px, py), sp["size"], sp["color"], -1, cv2.LINE_AA)

        return output


# ─────────────────────────────────────────────────────────────────────────────
# KELAS SMOOTHING EMA
# ─────────────────────────────────────────────────────────────────────────────

class EMAFilter:
    """Exponential Moving Average untuk 4 titik 2D anti-jitter."""

    def __init__(self, alpha=EMA_ALPHA):
        self.alpha  = alpha
        self.smooth = None

    def update(self, points):
        if self.smooth is None:
            self.smooth = points.astype(np.float32).copy()
        else:
            self.smooth = (self.alpha * points.astype(np.float32)
                           + (1.0 - self.alpha) * self.smooth)
        return self.smooth.copy()

    def reset(self):
        self.smooth = None


# ─────────────────────────────────────────────────────────────────────────────
# KELAS PORTAL FILTER, SLINGSHOT & PALM RESET (LOGIKA UTAMA)
# ─────────────────────────────────────────────────────────────────────────────

class PortalFilterApp:
    def __init__(self, camera_index, resolution=(1280, 720)):
        # Filter State
        self.global_filter_idx = 0      # Filter seluruh layar saat ini (0 = NORMAL)
        self.portal_filter_idx = 1      # Filter di dalam kotak portal (1 = THERMAL)
        self.last_switch_t     = 0.0
        self.was_touching      = False

        # Reset State (Open Palm )
        self.last_reset_t      = 0.0
        self.reset_banner_t    = 0.0

        # EMA Smoothing untuk portal
        self.ema = EMAFilter(alpha=EMA_ALPHA)

        # Slingshot State (Peace Left + Pinch Right)
        self.is_aiming_slingshot = False
        self.slingshot_power     = 0.0
        self.last_pull_pos       = None
        self.last_anchor_pos     = None
        self.shockwave           = None

        # FPS Tracking
        self.fps_buf = deque(maxlen=30)
        self.prev_t  = time.time()

        # Buka kamera native Windows Media Foundation
        self.cap = self._open_camera(camera_index, resolution)
        if self.cap is None:
            raise RuntimeError(
                f"Kamera index {camera_index} tidak bisa dibuka! "
                "Pastikan webcam terhubung dan tidak dipakai aplikasi lain."
            )

        self._running = True

        # Threading state MediaPipe
        self._latest_rgb    = None
        self._rgb_lock      = threading.Lock()
        self._detect_event  = threading.Event()
        self._detection_res = None
        self._detect_lock   = threading.Lock()

        # Background thread MediaPipe
        self._det_thread = threading.Thread(
            target=self._detection_loop,
            name="mp-lite-detect",
            daemon=True
        )
        self._det_thread.start()

    # ── Camera Setup ─────────────────────────────────────────────────────────

    @staticmethod
    def detect_cameras(max_index=6):
        """Scan kamera menggunakan Windows Media Foundation (MSMF)."""
        available = []
        print("\n[INFO] Mendeteksi kamera yang tersedia (Windows Media Foundation)...")
        for idx in range(max_index + 1):
            print(f"  Memeriksa index {idx}...", end=" ", flush=True)
            cap = cv2.VideoCapture(idx, cv2.CAP_MSMF)
            if not cap.isOpened():
                cap = cv2.VideoCapture(idx, cv2.CAP_DSHOW)

            if cap.isOpened():
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
                ret, frame = cap.read()
                if ret and frame is not None:
                    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                    fps = cap.get(cv2.CAP_PROP_FPS)
                    print(f"[OK] Tersedia ({w}x{h} @ {fps:.0f} FPS)")
                    available.append({"index": idx, "width": w, "height": h})
                else:
                    print("[--] Tidak bisa baca frame.")
                cap.release()
            else:
                print("[--] Tidak ada.")
        return available

    def _open_camera(self, chosen_index, resolution=(1280, 720)):
        w_target, h_target = resolution
        print(f"\n[INFO] Menginisialisasi kamera index {chosen_index} via Media Foundation ({w_target}x{h_target})...", end=" ", flush=True)
        
        cap = cv2.VideoCapture(chosen_index, cv2.CAP_MSMF)
        if not cap.isOpened():
            print("fallback ke DirectShow...", end=" ", flush=True)
            cap = cv2.VideoCapture(chosen_index, cv2.CAP_DSHOW)

        if cap.isOpened():
            cap.set(cv2.CAP_PROP_FRAME_WIDTH,  w_target)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, h_target)
            cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
            cap.set(cv2.CAP_PROP_FPS, 30)
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

            ret, frame = cap.read()
            if ret and frame is not None:
                w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                actual_fps = cap.get(cv2.CAP_PROP_FPS)
                print(f"OK! Resolusi: {w}x{h} @ {actual_fps:.0f} FPS (Zero Latency)")
                return cap
            else:
                print("gagal membaca frame.")
                cap.release()
        else:
            print("tidak bisa dibuka.")
        return None

    # ── MediaPipe Detection Thread ───────────────────────────────────────────

    def _detection_loop(self):
        _mp_hands = mp.solutions.hands
        hands = _mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            model_complexity=0,              # Ultra-fast real-time model (~2ms)
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )

        while self._running:
            self._detect_event.wait(timeout=0.05)
            self._detect_event.clear()

            if not self._running:
                break

            with self._rgb_lock:
                rgb_small = self._latest_rgb

            if rgb_small is None:
                continue

            results = hands.process(rgb_small)

            with self._detect_lock:
                self._detection_res = results.multi_hand_landmarks

        hands.close()

    # ── Helpers Landmark & Gestur Akurat ─────────────────────────────────────

    def _calc_fps(self):
        now = time.time()
        dt  = now - self.prev_t
        self.prev_t = now
        if dt > 0:
            self.fps_buf.append(1.0 / dt)
        return sum(self.fps_buf) / len(self.fps_buf) if self.fps_buf else 0.0

    def _get_px(self, landmark, w, h):
        # Invert X karena frame di-mirror
        return np.array([(1.0 - landmark.x) * w, landmark.y * h], dtype=np.float32)

    def _get_norm(self, landmark):
        return np.array([1.0 - landmark.x, landmark.y], dtype=np.float32)

    def _is_peace_sign_left(self, hand_landmarks):
        """
        Deteksi Tanda Peace Lebar ✌️ pada Tangan Kiri:
        - Telunjuk (Index) & Jari Tengah (Middle) terangkat/terbuka.
        - Jari Manis (Ring) & Kelingking (Pinky) tertekuk/tertutup.
        - Ada jarak/celah lebar di antara telunjuk & tengah membentuk huruf 'V'.
        """
        wrist = self._get_norm(hand_landmarks.landmark[LM_WRIST])
        
        idx_tip = self._get_norm(hand_landmarks.landmark[LM_INDEX_TIP])
        mid_tip = self._get_norm(hand_landmarks.landmark[LM_MIDDLE_TIP])
        rng_tip = self._get_norm(hand_landmarks.landmark[LM_RING_TIP])
        pnk_tip = self._get_norm(hand_landmarks.landmark[LM_PINKY_TIP])

        idx_pip = self._get_norm(hand_landmarks.landmark[LM_INDEX_PIP])
        mid_pip = self._get_norm(hand_landmarks.landmark[LM_MIDDLE_PIP])
        rng_pip = self._get_norm(hand_landmarks.landmark[LM_RING_PIP])
        pnk_pip = self._get_norm(hand_landmarks.landmark[LM_PINKY_PIP])

        # Telunjuk & Tengah lurus terangkat
        idx_extended = np.linalg.norm(idx_tip - wrist) > np.linalg.norm(idx_pip - wrist) * 1.10
        mid_extended = np.linalg.norm(mid_tip - wrist) > np.linalg.norm(mid_pip - wrist) * 1.10

        # Manis & Kelingking tertekuk
        rng_folded = np.linalg.norm(rng_tip - wrist) < np.linalg.norm(rng_pip - wrist) * 1.15
        pnk_folded = np.linalg.norm(pnk_tip - wrist) < np.linalg.norm(pnk_pip - wrist) * 1.15

        # Celah lebar antara telunjuk & tengah membentuk 'V'
        v_spread = np.linalg.norm(idx_tip - mid_tip) >= 0.035

        return idx_extended and mid_extended and rng_folded and pnk_folded and v_spread

    def _is_pinch_right(self, hand_landmarks):
        """Deteksi cubitan jempol & telunjuk tangan kanan (Pinch 🤏)."""
        t = self._get_norm(hand_landmarks.landmark[LM_THUMB_TIP])
        i = self._get_norm(hand_landmarks.landmark[LM_INDEX_TIP])
        return np.linalg.norm(t - i) < SLING_PINCH_DIST

    def _is_open_palm_reset(self, hand_landmarks):
        """
        Deteksi  Telapak Tangan Terbuka (Open Palm / STOP Pose):
        Kelima jari (Jempol, Telunjuk, Tengah, Manis, Kelingking) terbuka lebar dan tegak.
        """
        wrist = self._get_norm(hand_landmarks.landmark[LM_WRIST])

        tips = [LM_INDEX_TIP, LM_MIDDLE_TIP, LM_RING_TIP, LM_PINKY_TIP]
        pips = [LM_INDEX_PIP, LM_MIDDLE_PIP, LM_RING_PIP, LM_PINKY_PIP]
        
        extended_count = 0
        for t, p in zip(tips, pips):
            t_pos = self._get_norm(hand_landmarks.landmark[t])
            p_pos = self._get_norm(hand_landmarks.landmark[p])
            if np.linalg.norm(t_pos - wrist) > np.linalg.norm(p_pos - wrist) * 1.15:
                extended_count += 1
                
        thumb_tip = self._get_norm(hand_landmarks.landmark[LM_THUMB_TIP])
        thumb_mcp = self._get_norm(hand_landmarks.landmark[LM_THUMB_MCP])
        thumb_extended = np.linalg.norm(thumb_tip - wrist) > np.linalg.norm(thumb_mcp - wrist) * 1.10

        return (extended_count >= 4) and thumb_extended

    def _detect_portal_pinch(self, hand_landmarks):
        """Deteksi sentuhan jempol & kelingking untuk ganti filter portal."""
        t = self._get_norm(hand_landmarks.landmark[LM_THUMB_TIP])
        p = self._get_norm(hand_landmarks.landmark[LM_PINKY_TIP])
        return np.linalg.norm(t - p) < PORTAL_TOUCH_DIST

    # ── ROI Portal Effect ────────────────────────────────────────────────────

    def _apply_portal_effect_roi(self, frame, corners, filter_name):
        """Menerapkan filter portal di dalam area kotak poligon (ROI)."""
        h, w = frame.shape[:2]
        pts = corners.astype(np.int32)

        xmin = max(0, int(np.min(pts[:, 0])))
        ymin = max(0, int(np.min(pts[:, 1])))
        xmax = min(w, int(np.max(pts[:, 0])) + 1)
        ymax = min(h, int(np.max(pts[:, 1])) + 1)

        rw = xmax - xmin
        rh = ymax - ymin

        if rw <= 8 or rh <= 8:
            return frame

        # Crop ROI
        roi = frame[ymin:ymax, xmin:xmax]
        filtered_roi = FilterEngine.apply(roi, filter_name)

        # Mask lokal poligon
        pts_local = pts - np.array([xmin, ymin])
        mask_roi  = np.zeros((rh, rw), dtype=np.uint8)
        cv2.fillPoly(mask_roi, [pts_local], 255)

        # Salin potongan yang difilter kembali ke dalam area portal
        cv2.copyTo(filtered_roi, mask_roi, roi)
        return frame

    # ── Render Visual Ketapel Peace ✌️ + Cubit 🤏 ───────────────────────────

    def _render_slingshot(self, frame, fork_p1, fork_p2, pull_p, power, ammo_name="THERMAL"):
        """
        Menggambar garpu ketapel dari ujung telunjuk & tengah tangan kiri,
        karet elastis bercahaya yang ditarik ke cubitan tangan kanan, dan laser bidik.
        """
        h, w = frame.shape[:2]
        fork_center = (fork_p1 + fork_p2) * 0.5
        handle_base = fork_center + (fork_center - pull_p) * 0.22

        overlay = frame.copy()

        # 1. Garis laser bidik ke depan (Trajectory Beam)
        aim_vec = fork_center - pull_p
        aim_len = math.sqrt(aim_vec[0]**2 + aim_vec[1]**2)
        if aim_len > 10:
            aim_dir = aim_vec / aim_len
            aim_end = fork_center + aim_dir * (w * 0.85)
            cv2.line(overlay, (int(fork_center[0]), int(fork_center[1])),
                     (int(aim_end[0]), int(aim_end[1])), COLOR_GREEN, 2, cv2.LINE_AA)

        # 2. Dua Karet Ketapel Elastis Menghubungkan Peace Sign ✌️ ke Cubitan 🤏
        band_thick = max(3, int(8 * power))
        cv2.line(overlay, (int(fork_p1[0]), int(fork_p1[1])),
                 (int(pull_p[0]), int(pull_p[1])), COLOR_SLING_GLOW, band_thick + 5, cv2.LINE_AA)
        cv2.line(overlay, (int(fork_p2[0]), int(fork_p2[1])),
                 (int(pull_p[0]), int(pull_p[1])), COLOR_SLING_GLOW, band_thick + 5, cv2.LINE_AA)

        # 3. Bola Energi di titik cubitan tangan kanan
        bullet_r = int(10 + 16 * power)
        cv2.circle(overlay, (int(pull_p[0]), int(pull_p[1])), bullet_r + 6, COLOR_ENERGY, -1, cv2.LINE_AA)
        cv2.circle(overlay, (int(pull_p[0]), int(pull_p[1])), bullet_r, COLOR_WHITE, -1, cv2.LINE_AA)

        # 4. Garpu Gagang Ketapel pada Tangan Kiri Peace ✌️
        cv2.line(overlay, (int(fork_p1[0]), int(fork_p1[1])),
                 (int(fork_p2[0]), int(fork_p2[1])), COLOR_GREEN, 6, cv2.LINE_AA)
        cv2.line(overlay, (int(fork_center[0]), int(fork_center[1])),
                 (int(handle_base[0]), int(handle_base[1])), COLOR_GREEN, 8, cv2.LINE_AA)

        cv2.addWeighted(overlay, 0.40, frame, 0.60, 0, frame)

        # Garis solid detail
        cv2.line(frame, (int(fork_p1[0]), int(fork_p1[1])),
                 (int(pull_p[0]), int(pull_p[1])), COLOR_WHITE, max(2, band_thick - 1), cv2.LINE_AA)
        cv2.line(frame, (int(fork_p2[0]), int(fork_p2[1])),
                 (int(pull_p[0]), int(pull_p[1])), COLOR_WHITE, max(2, band_thick - 1), cv2.LINE_AA)
        cv2.circle(frame, (int(fork_p1[0]), int(fork_p1[1])), 7, COLOR_GREEN, -1, cv2.LINE_AA)
        cv2.circle(frame, (int(fork_p2[0]), int(fork_p2[1])), 7, COLOR_GREEN, -1, cv2.LINE_AA)

        # Power Bar HUD di atas cubitan tangan kanan
        bx, by = int(pull_p[0]) - 80, int(pull_p[1]) - 35
        bar_w  = 160
        fill_w = int(bar_w * power)
        cv2.rectangle(frame, (bx, by), (bx + bar_w, by + 12), (20, 20, 20), -1)
        cv2.rectangle(frame, (bx, by), (bx + fill_w, by + 12), COLOR_GREEN, -1)
        cv2.rectangle(frame, (bx, by), (bx + bar_w, by + 12), COLOR_GREEN, 1)

        pct_text = f"KETAPEL {int(power * 100)}% -> {ammo_name}"
        draw_clean_text(frame, pct_text, (bx + 6, by - 6), scale=0.45, color=COLOR_GREEN, thick=1)

    # ── UI HUD Overlay ───────────────────────────────────────────────────────

    def _draw_hud(self, frame, fps, global_filter, portal_filter, mode_text):
        h, w = frame.shape[:2]

        draw_clean_text(frame, "RETROLENS AR SYSTEM", (16, 30),
                        scale=FONT_SCALE_SM, color=COLOR_GREEN, thick=1)
        draw_clean_text(frame, f"Filter Layar: {global_filter}", (16, 56),
                        scale=FONT_SCALE_SM, color=COLOR_GREEN, thick=1)
        draw_clean_text(frame, f"FPS: {fps:.1f}", (16, 82),
                        scale=FONT_SCALE_SM, color=COLOR_GREEN, thick=1)

        # Petunjuk Kontrol Bawah
        if mode_text:
            tw = cv2.getTextSize(mode_text, FONT, FONT_SCALE_MD, 2)[0][0]
            draw_clean_text(frame, mode_text, ((w - tw) // 2, h - 22),
                            scale=FONT_SCALE_MD, color=COLOR_GREEN, thick=2)
        else:
            guide = "Kiri Peace ✌️ + Kanan Cubit 🤏 -> KETAPEL | 2 Tangan Terbuka -> PORTAL | 1 Telapak Tangan  -> RESET"
            tw = cv2.getTextSize(guide, FONT, FONT_SCALE_SM, 1)[0][0]
            draw_clean_text(frame, guide, ((w - tw) // 2, h - 22),
                            scale=FONT_SCALE_SM, color=COLOR_GREEN, thick=1)

    # ── Main Loop ────────────────────────────────────────────────────────────

    def run(self):
        cv2.namedWindow(WINDOW_TITLE, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(WINDOW_TITLE, 1280, 720)

        print("=" * 72)
        print("  RETROLENS AR - Peace Slingshot, Portal & Open Palm Reset")
        print("  * 🏹 KETAPEL : Tangan Kiri Peace ✌️ + Tangan Kanan Cubit 🤏")
        print("  * 💥 TEMBAK  : Lepas cubitan tangan kanan -> Layar Sepenuhnya Terganti!")
        print("  * 🌀 PORTAL  : 2 Tangan terbuka membentuk 4 sudut kotak")
        print("  *  RESET   : Angkat 1 Telapak Tangan Terbuka  -> Reset Semua Filter")
        print("  * TEKAN Q / ESC untuk keluar")
        print("=" * 72)

        while True:
            ret, frame_raw = self.cap.read()
            if not ret or frame_raw is None:
                print("[ERROR] Kamera terputus.")
                break

            # Mirror frame
            frame = cv2.flip(frame_raw, 1)
            h, w  = frame.shape[:2]
            fps   = self._calc_fps()

            # Kirim downscaled frame ke thread deteksi
            small = cv2.resize(frame_raw, (DETECT_W, DETECT_H), interpolation=cv2.INTER_NEAREST)
            rgb_small = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
            with self._rgb_lock:
                self._latest_rgb = rgb_small
            self._detect_event.set()

            # Ambil hasil deteksi tangan
            with self._detect_lock:
                multi_hands = self._detection_res

            # Terapkan filter global saat ini pada frame
            current_global_filter = FILTERS[self.global_filter_idx]
            frame_render = FilterEngine.apply(frame, current_global_filter)

            mode_text = ""

            # ─────────────────────────────────────────────────────────────────
            # 1. DETEKSI RESET:  TELAPAK TANGAN TERBUKA (OPEN PALM / STOP)
            # ─────────────────────────────────────────────────────────────────
            # Aktif jika ada 1 tangan yang terbuka lebar 5 jari
            if multi_hands and len(multi_hands) == 1:
                hand = multi_hands[0]
                if self._is_open_palm_reset(hand):
                    now = time.time()
                    if (now - self.last_reset_t) >= RESET_COOLDOWN:
                        self.last_reset_t   = now
                        self.reset_banner_t = now + 1.5
                        
                        #  RESET SEMUA FILTER KE NORMAL
                        self.global_filter_idx   = 0   # NORMAL
                        self.portal_filter_idx   = 1   # THERMAL
                        self.shockwave           = None
                        self.is_aiming_slingshot = False
                        self.slingshot_power     = 0.0
                        self.ema.reset()
                        print("\n[ RESET!] Telapak Tangan Terbuka -> SEMUA FILTER DIRESET KE NORMAL!")

            # ─────────────────────────────────────────────────────────────────
            # 2. LOGIKA DETEKSI GESTURE: KETAPEL (PEACE ✌️ + CUBIT 🤏) vs PORTAL
            # ─────────────────────────────────────────────────────────────────

            if multi_hands and len(multi_hands) >= 2:
                # Urutkan tangan dari Kiri ke Kanan layar
                hands_sorted = sorted(multi_hands, key=lambda h_lm: (1.0 - h_lm.landmark[LM_WRIST].x))
                left_hand  = hands_sorted[0]
                right_hand = hands_sorted[1]

                # Cek apakah Tangan Kiri = Peace ✌️ dan Tangan Kanan = Cubit 🤏
                is_peace_left = self._is_peace_sign_left(left_hand)
                is_pinch_right = self._is_pinch_right(right_hand)

                # Titik Peace Kiri (Telunjuk & Tengah)
                lh_index  = self._get_px(left_hand.landmark[LM_INDEX_TIP], w, h)
                lh_middle = self._get_px(left_hand.landmark[LM_MIDDLE_TIP], w, h)
                lh_fork_center = (lh_index + lh_middle) * 0.5

                # Titik Cubitan Kanan
                rh_thumb = self._get_px(right_hand.landmark[LM_THUMB_TIP], w, h)
                rh_index = self._get_px(right_hand.landmark[LM_INDEX_TIP], w, h)
                rh_pinch_point = (rh_thumb + rh_index) * 0.5

                # Jarak antara Peace Kiri dan Cubitan Kanan
                pull_dist = np.linalg.norm(rh_pinch_point - lh_fork_center)

                # ── KONDISI 1: POSE KETAPEL (Kiri Peace ✌️ + Kanan Cubit 🤏 + Jarak Tarikan) ──
                if is_peace_left and is_pinch_right and (pull_dist >= SLING_MIN_PULL):
                    # Normalisasi power 0.0 - 1.0 (min 110px, max 360px)
                    power = float(np.clip((pull_dist - SLING_MIN_PULL) / 250.0, 0.0, 1.0))

                    self.is_aiming_slingshot = True
                    self.slingshot_power     = power
                    self.last_pull_pos       = rh_pinch_point
                    self.last_anchor_pos     = lh_fork_center

                    # Gambar visual ketapel dengan amunisi filter portal terakhir
                    portal_ammo = FILTERS[self.portal_filter_idx]
                    self._render_slingshot(frame_render, lh_index, lh_middle, rh_pinch_point, power, ammo_name=portal_ammo)
                    mode_text = f"🏹 KETAPEL AMUNISI [{portal_ammo}] - LEPAS CUBITAN UNTUK TEMBAK!"

                # ── KONDISI 2: POSE PORTAL 2 TANGAN (Bukan Peace Slingshot) ───
                else:
                    # Cek apakah baru saja menembakkan ketapel? (LEPAS CUBITAN -> FIRE!)
                    if self.is_aiming_slingshot and self.slingshot_power >= 0.20:
                        # Tembak filter yang terakhir kali tampil di dalam pose portal!
                        next_filter_idx  = self.portal_filter_idx
                        next_filter_name = FILTERS[next_filter_idx]
                        print(f"\n[BANG!] 🏹 KETAPEL DITEMBAK! Layar berganti ke filter portal terakhir: {next_filter_name}")

                        shot_origin = self.last_anchor_pos if self.last_anchor_pos is not None else (w // 2, h // 2)
                        self.shockwave = ShockwaveTransition(
                            origin=shot_origin,
                            new_filter=next_filter_name,
                            max_radius=int(math.sqrt(w**2 + h**2) * 1.2),
                            duration=0.60
                        )
                        self.global_filter_idx   = next_filter_idx
                        self.is_aiming_slingshot = False
                        self.slingshot_power     = 0.0

                    else:
                        # 4 Sudut Portal Terurut Sempurna (Kiri ke Kanan):
                        # p0 = Jempol Kiri, p1 = Telunjuk Kiri, p2 = Telunjuk Kanan, p3 = Jempol Kanan
                        lh_thumb = self._get_px(left_hand.landmark[LM_THUMB_TIP], w, h)
                        lh_index = self._get_px(left_hand.landmark[LM_INDEX_TIP], w, h)
                        rh_index = self._get_px(right_hand.landmark[LM_INDEX_TIP], w, h)
                        rh_thumb = self._get_px(right_hand.landmark[LM_THUMB_TIP], w, h)

                        p0 = lh_thumb
                        p1 = lh_index
                        p2 = rh_index
                        p3 = rh_thumb

                        raw_corners = np.array([p0, p1, p2, p3], dtype=np.float32)
                        smooth_corners = self.ema.update(raw_corners)

                        # 1. Terapkan filter portal di dalam kotak
                        portal_filter_name = FILTERS[self.portal_filter_idx]
                        frame_render = self._apply_portal_effect_roi(frame_render, smooth_corners, portal_filter_name)

                        # 2. Gambar outline poligon & 4 titik sudut bercahaya
                        render_portal_visuals(frame_render, smooth_corners)

                        # 3. Label di atas portal (Warna Hijau Bersih)
                        pts_int = smooth_corners.astype(np.int32)
                        cx  = int(np.mean(pts_int[:, 0]))
                        cy  = int(np.min(pts_int[:, 1])) - 14
                        cy  = max(cy, 22)
                        label = f"PORTAL: {portal_filter_name}"
                        lw    = cv2.getTextSize(label, FONT, FONT_SCALE_MD, 2)[0][0]
                        draw_clean_text(frame_render, label,
                                        (cx - lw // 2, cy),
                                        scale=FONT_SCALE_MD, color=COLOR_GREEN, thick=2)

                        # 4. Deteksi sentuhan jempol-kelingking untuk ganti filter portal
                        any_touch = self._detect_portal_pinch(left_hand) or self._detect_portal_pinch(right_hand)
                        now = time.time()
                        if any_touch and not self.was_touching:
                            if (now - self.last_switch_t) >= FILTER_COOLDOWN:
                                self.portal_filter_idx = (self.portal_filter_idx + 1) % len(FILTERS)
                                self.last_switch_t     = now
                                print(f"[INFO] Filter Portal berganti -> {FILTERS[self.portal_filter_idx]}")

                        self.was_touching = any_touch
                        if any_touch:
                            draw_clean_text(frame_render, "PINCH GANTI FILTER",
                                            (w - 200, h - 22),
                                            scale=FONT_SCALE_SM, color=COLOR_GREEN, thick=1)

            else:
                # Tangan dilepas/hilang saat sedang menarik ketapel (TEMBAK!)
                if self.is_aiming_slingshot and self.slingshot_power >= 0.20:
                    next_filter_idx  = self.portal_filter_idx
                    next_filter_name = FILTERS[next_filter_idx]
                    print(f"\n[BANG!] 🏹 KETAPEL DITEMBAK! Layar berganti ke filter portal terakhir: {next_filter_name}")

                    shot_origin = self.last_anchor_pos if self.last_anchor_pos is not None else (w // 2, h // 2)
                    self.shockwave = ShockwaveTransition(
                        origin=shot_origin,
                        new_filter=next_filter_name,
                        max_radius=int(math.sqrt(w**2 + h**2) * 1.2),
                        duration=0.60
                    )
                    self.global_filter_idx = next_filter_idx

                self.is_aiming_slingshot = False
                self.slingshot_power     = 0.0
                self.ema.reset()
                self.was_touching = False

            # ─────────────────────────────────────────────────────────────────
            # 3. RENDER SHOCKWAVE TRANSISI (JIKA AKTIF)
            # ─────────────────────────────────────────────────────────────────

            if self.shockwave is not None and self.shockwave.active:
                target_filtered = FilterEngine.apply(frame, self.shockwave.new_filter)
                frame_render    = self.shockwave.render(frame_render, target_filtered)
            elif self.shockwave is not None and not self.shockwave.active:
                self.shockwave = None

            # ─────────────────────────────────────────────────────────────────
            # 4. RENDER BANNER RESET (OPEN PALM )
            # ─────────────────────────────────────────────────────────────────
            if time.time() < self.reset_banner_t:
                reset_msg = " RESET! SEMUA FILTER DIRESET KE NORMAL"
                sm_w = cv2.getTextSize(reset_msg, FONT, FONT_SCALE_MD, 2)[0][0]
                # Kotak notifikasi elegan di tengah atas
                cv2.rectangle(frame_render, ((w - sm_w) // 2 - 20, 110),
                              ((w + sm_w) // 2 + 20, 155), (15, 15, 15), -1)
                cv2.rectangle(frame_render, ((w - sm_w) // 2 - 20, 110),
                              ((w + sm_w) // 2 + 20, 155), COLOR_GREEN, 2)
                draw_clean_text(frame_render, reset_msg, ((w - sm_w) // 2, 142),
                                scale=FONT_SCALE_MD, color=COLOR_GREEN, thick=2)

            # Render UI HUD (Satu Warna Hijau Bersih)
            self._draw_hud(frame_render, fps,
                           FILTERS[self.global_filter_idx],
                           FILTERS[self.portal_filter_idx],
                           mode_text)

            cv2.imshow(WINDOW_TITLE, frame_render)

            key = cv2.waitKey(1) & 0xFF
            if key in (ord('q'), ord('Q'), 27):
                break

        self._cleanup()

    def _cleanup(self):
        self._running = False
        self._detect_event.set()
        self._det_thread.join(timeout=1.0)
        self.cap.release()
        cv2.destroyAllWindows()
        print("[INFO] Aplikasi ditutup.")


# ─────────────────────────────────────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    cameras = PortalFilterApp.detect_cameras(max_index=6)

    if not cameras:
        print("\n[ERROR] Tidak ada kamera yang terdeteksi!")
        print("        Pastikan webcam terhubung dan driver sudah terinstall.")
        raise SystemExit(1)

    print("\n" + "=" * 50)
    print("  Kamera yang tersedia:")
    print("  " + "-" * 46)
    for cam in cameras:
        print(f"  [{cam['index']}]  Kamera index {cam['index']}  ({cam['width']}x{cam['height']})")
    print("=" * 50)

    if len(cameras) == 1:
        chosen = cameras[0]["index"]
        print(f"\n[INFO] Hanya ada 1 kamera, otomatis menggunakan index {chosen}.")
    else:
        valid_indices = [cam["index"] for cam in cameras]
        while True:
            try:
                raw = input(f"\nPilih index kamera {valid_indices}: ").strip()
                chosen = int(raw)
                if chosen in valid_indices:
                    break
                print(f"  [!] Index tidak valid. Pilih salah satu dari {valid_indices}.")
            except ValueError:
                print("  [!] Masukkan angka yang valid.")

    app = PortalFilterApp(camera_index=chosen)
    app.run()
