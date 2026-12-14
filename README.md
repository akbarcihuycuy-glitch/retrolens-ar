# 🌌 RETROLENS AR — Tri-Gesture Augmented Reality System

An interactive, real-time Augmented Reality (AR) system built with Python, OpenCV, and MediaPipe. It features conflict-free tri-gesture hand tracking, a full-screen shockwave transition effect, and an anti-jitter live filter portal designed for low-latency performance.

<!-- Record a short 5–10s GIF of your gestures and uncomment the line below -->
<!-- ![RETROLENS AR Demo](assets/demo.gif) -->

---

## 🌟 Key Features

1. **🏹 Peace-Slingshot Gesture**
   - **Left Hand:** Wide Peace / V-Sign ✌️ (acts as the slingshot fork).
   - **Right Hand:** Pinch 🤏 (Thumb & Index finger) and pull back to charge.
   - **Laser Aiming & Power Bar:** Real-time draw strength indicator loaded with the last selected portal filter as ammo.
   - **Release to Fire:** Let go of the right-hand pinch to trigger a **Shockwave** particle blast that sweeps across and switches the full-screen filter.

2. **🌀 4-Corner Bounding Portal**
   - Hold up **both open hands** facing the camera to form a live 4-corner AR portal between your thumbs and index fingers.
   - Features a neon cyber glow outline and **Exponential Moving Average (EMA)** anti-jitter smoothing.
   - **Switch Portal Filter:** Touch your **Thumb & Pinky** on either hand to cycle through filters inside the portal (`1.5s` cooldown).

3. **✋ Open Palm Reset (STOP Pose)**
   - Raise **one open palm** with all 5 fingers spread wide toward the camera.
   - Instantly resets all active filters back to the **NORMAL** camera view with an on-screen HUD notification.

4. **🎨 7 Real-Time Visual Filters**
   - `NORMAL` — Original webcam feed
   - `THERMAL` — Thermal vision using OpenCV Jet colormap
   - `CYBER_NEON` — Futuristic Magma neon blend
   - `SEPIA` — Classic vintage sepia tone
   - `NEGATIVE` — Digital color inversion
   - `PIXELATE` — Retro mosaic / pixelation effect
   - `GRAYSCALE` — Crisp monochrome view

5. **⚡ Low-Latency Architecture & Clean Cyber HUD**
   - Asynchronous **MediaPipe Hands** inference running on a dedicated background thread (`model_complexity=0`, `320x180` detection input).
   - Native Windows Media Foundation (MSMF) capture with DirectShow fallback (`30–60 FPS`, MJPG).
   - Single-pass Cyber Green HUD rendering without text ghosting.

 ## 🤝 Contributing

Contributions are welcome! Please read the [Contributing Guidelines](CONTRIBUTING.md) before submitting a Pull Request, or check out our [open issues](https://github.com/akbarcihuycuy-glitch/retrolens-ar/issues) (especially those labeled `good first issue`) to get started.
---

## 📋 Prerequisites

- **Python:** 3.8 – 3.11
- **Webcam:** Minimum 720p resolution (1280×720 recommended)
- **OS:** Windows 10 / 11 (macOS and Linux supported via OpenCV)

---

## 🚀 Installation & Usage

### 1. Clone the Repository
```bash
git clone [https://github.com/akbarcihuycuy-glitch/retrolens-ar.git](https://github.com/akbarcihuycuy-glitch/retrolens-ar.git)
cd retrolens-ar
```

---

## 📁 Project Structure

```text
retrolens/
├── __init__.py       # Package exports
├── config.py         # Constants, landmark indices, colors, filter list
├── filters.py        # FilterEngine
├── effects.py        # ShockwaveTransition, EMAFilter, HUD drawing helpers
└── app.py            # PortalFilterApp, camera setup, and main() loop
portal_filter.py      # Thin entry point keeping backward compatibility
```