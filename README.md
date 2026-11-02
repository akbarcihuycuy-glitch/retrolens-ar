# 🌌 RETROLENS AR - Tri-Gesture Augmented Reality System

Sistem Augmented Reality (AR) interaktif berbasis Python, OpenCV, dan MediaPipe dengan deteksi gestur tangan cerdas tanpa bentrok (*conflict-free tri-gesture*), efek transisi *shockwave*, serta portal filter real-time berkecepatan tinggi (*zero-latency*).

---

## 🌟 Fitur Utama

1. **🏹 Pose Ketapel (Peace-Slingshot)**
   - **Tangan Kiri**: Tanda Peace / V-Sign lebar ✌️ (berfungsi sebagai garpu ketapel).
   - **Tangan Kanan**: Mencubit (*Pinch* 🤏 Jempol & Telunjuk) lalu menarik ke belakang.
   - **Laser Aiming & Power Bar**: Indikator kekuatan tarikan dan amunisi filter yang diambil dari portal terakhir.
   - **Tembak (*Release*)**: Lepaskan cubitan tangan kanan $\rightarrow$ Menghasilkan efek ledakan *Shockwave* yang menyapu dan mengganti filter seluruh layar!

2. **🌀 Pose Portal 4-Sudut (Bounding Portal)**
   - Acungkan **2 tangan terbuka** menghadap kamera untuk membentuk kotak portal AR di antara kedua tangan.
   - Kotak portal memiliki efek batas *neon cyber glow* dan *anti-jitter smoothing (EMA)*.
   - **Ganti Filter Portal**: Sentuhkan ujung **Jempol & Kelingking** (Pinch 🤙) untuk mengganti filter di dalam portal (Cooldown: 1.5 detik).

3. **✋ Reset Telapak Tangan (Open Palm / STOP Pose)**
   - Angkat **1 telapak tangan terbuka** dengan 5 jari terbentang lebar menghadap kamera.
   - Seketika seluruh filter layar di-reset kembali ke tampilan kamera **NORMAL** dengan notifikasi visual.

4. **🎨 7 Filter Visual Real-Time**
   - `NORMAL`: Tampilan kamera asli.
   - `THERMAL`: Filter termal dengan colormap Jet.
   - `CYBER_NEON`: Filter futuristik perpaduan neon Magma.
   - `SEPIA`: Efek vintage klasik.
   - `NEGATIVE`: Inversi warna digital.
   - `PIXELATE`: Efek retro pixel/mozaik.
   - `GRAYSCALE`: Tampilan monokrom hitam-putih tajam.

5. **⚡ Arsitektur Zero-Latency & Clean Cyber HUD**
   - Menggunakan backend **Windows Media Foundation (MSMF)** dengan fallback DirectShow (30-60 FPS).
   - Inferensi **MediaPipe Hands Asynchronous** di background thread terpisah (~2ms per frame).
   - Tampilan HUD *Cyber Green* bersih dan tajam tanpa efek bayangan ganda (*no ghosting*).

---

## 📋 Prasyarat Sistem (Prerequisites)

- **Python**: Versi 3.8, 3.9, 3.10, atau 3.11
- **Webcam / Kamera USB**: Resolusi minimal 720p (disarankan 1280x720)
- **Sistem Operasi**: Windows 10 / 11 (Mendukung macOS / Linux dengan OpenCV)

---

## 🚀 Panduan Instalasi & Menjalankan

### 1. Buka Terminal / Command Prompt
Buka terminal dan arahkan ke folder proyek:
```bash
cd python_augmented_reality
```

### 2. (Opsional) Buat & Aktifkan Virtual Environment
Sangat disarankan menggunakan virtual environment agar dependensi terisolasi dengan rapi:

**Windows (PowerShell / Command Prompt):**
```bash
# Membuat virtual environment bernama 'venv'
python -m venv venv

# Mengaktifkan venv di PowerShell
.\venv\Scripts\Activate.ps1

# ATAU jika menggunakan Command Prompt (CMD)
.\venv\Scripts\activate.bat
```

### 3. Instalasi Dependensi
Jalankan perintah berikut untuk menginstal seluruh pustaka yang dibutuhkan:
```bash
pip install -r requirements.txt
```
*Atau secara manual:*
```bash
pip install opencv-python mediapipe numpy
```

### 4. Menjalankan Aplikasi
Jalankan skrip utama:
```bash
python portal_filter.py
```

---

## 🎮 Cara Menggunakan & Kontrol Gestur

Saat aplikasi berjalan, sistem akan mendeteksi webcam yang tersedia. Jika terdapat lebih dari 1 kamera, masukkan nomor indeks kamera yang ingin digunakan.

### 🕹️ Ringkasan Gestur Tangan

| Gestur | Posisi Tangan | Efek & Fungsi |
| :--- | :--- | :--- |
| **🏹 Ketapel** | • **Kiri**: Tanda Peace ✌️<br>• **Kanan**: Cubit 🤏 (Jempol + Telunjuk) | Menarik karet ketapel bercahaya & mengisi amunisi filter. |
| **💥 Tembak** | Lepaskan cubitan tangan kanan saat membidik | Menembakkan gelombang kejut (*Shockwave*) & mengganti filter seluruh layar. |
| **🌀 Portal** | **2 Tangan Terbuka** (Jempol & Telunjuk kedua tangan) | Membuka kotak portal AR 4-sudut dengan filter preview di dalamnya. |
| **🔄 Ganti Filter Portal** | Sentuh **Jempol & Kelingking** (salah satu tangan) | Mengganti mode filter di dalam kotak portal (cooldown 1.5 detik). |
| **✋ Reset Cepat** | **1 Tangan Terbuka** (5 jari terentang menghadap kamera) | Mereset filter seluruh layar kembali ke mode **NORMAL**. |

---

### ⌨️ Kontrol Keyboard

| Tombol | Aksi |
| :---: | :--- |
| <kbd>Q</kbd> | Keluar dari aplikasi |
| <kbd>Esc</kbd> | Keluar dari aplikasi |

---

## 💡 Tips Penggunaan Maksimal

1. **Pencahayaan yang Baik**: Pastikan ruangan memiliki pencahayaan cukup agar MediaPipe dapat mendeteksi landmark tangan dengan presisi tinggi.
2. **Jarak dari Kamera**: Duduk/berdiri sekitar **0.5 - 1.5 meter** dari webcam agar kedua tangan dapat terlihat utuh di dalam frame kamera.
3. **Kamera Sibuk**: Jika muncul pesan error bahwa kamera tidak bisa dibuka, pastikan tidak ada aplikasi lain (seperti Zoom, OBS, Teams, atau Browser) yang sedang menggunakan webcam Anda.

---

## 📂 Struktur File

```
python_augmented_reality/
├── portal_filter.py     # Kode utama aplikasi AR, deteksi gestur, & render filter
├── requirements.txt     # Daftar paket dependensi Python
└── README.md            # Dokumentasi & panduan lengkap penggunaan
```

---

## 🛠️ Teknologi yang Digunakan

- **[Python](https://www.python.org/)**: Bahasa pemrograman utama.
- **[OpenCV (cv2)](https://opencv.org/)**: Pengolahan citra real-time, efek filter warna, rendering HUD, dan pipeline video.
- **[MediaPipe Hands](https://developers.google.com/mediapipe)**: Machine learning model pelacak landmark tangan 21-titik real-time berkecepatan tinggi.
- **[NumPy](https://numpy.org/)**: Operasi matriks dan kalkulasi vektor matematika multi-dimensi.
