# Laporan Kesiapan Software — FUN FACT TATA SURYA!

**Tanggal Pemeriksaan:** 28 November 2026  
**Rujukan Awal:** [initial_project_analysis.md](file:///d:/SEMESTER%205/PRAKTIK%20GRAFIKA%20KOMPUTER/FUN_FACT_TATA_SURYA/reports/initial_project_analysis.md)

---

## 1. Ringkasan Status Kesiapan Software

| Software / Komponen | Status | Versi Terdeteksi | Eksekusi via Terminal | Keterangan |
| :--- | :--- | :--- | :--- | :--- |
| **Blender** | **TERSEDIA** | **5.3.0** (`blender-v5.3-release`, build `2026-11-10`) | **Bisa** via `D:\blender.exe` | Ditemukan di `D:\blender.exe`, belum masuk `PATH` sistem (`where.exe blender` tidak menemukan). Mode `--background --python-expr` berjalan normal (`exit code 0`). |
| **Python (Blender Internal)** | **TERSEDIA** | **3.13.13** | **Bisa** via `D:\blender.exe --background` | Modul `bpy` (`5.3.0`) siap digunakan untuk otomatisasi pemodelan, rigging, animasi, dan rendering. |
| **Python (Sistem)** | **TERSEDIA** | **3.13.2** | **Bisa** via `python` | Terdaftar di `PATH` sistem. |
| **FFmpeg & FFprobe** | **BELUM TERSEDIA** | — | **Tidak bisa** | Tidak ditemukan di `PATH`, `C:\ffmpeg`, `C:\Program Files`, `WinGet\Packages`, `scoop\apps`, maupun `D:\`. |

---

## 2. Detail Pemeriksaan Terminal

### A. Blender
- **Lokasi Executable:** `D:\blender.exe`
- **Versi:** `Blender 5.3.0` (commit `02f0899d78e3`, platform Windows Release)
- **Uji Coba CLI Headless:**
  - Perintah `& "D:\blender.exe" --version` dan `& "D:\blender.exe" --background --python-expr "import bpy, sys; print('BPY_VERSION:', bpy.app.version_string); print('BLENDER_PYTHON:', sys.version.split()[0])"` berhasil dijalankan dan keluar normal (`Blender quit`, `exit code 0`).
- **Catatan:** Karena belum ada di `PATH`, skrip otomatisasi perlu memanggil `D:\blender.exe` secara eksplisit atau menambahkan `D:\` ke Environment Variable `PATH` (atau membuat alias).

### B. Python
- **Versi Python Sistem:** `Python 3.13.2`
- **Versi Python Internal Blender:** `Python 3.13.13`

### C. FFmpeg / FFprobe
- **Hasil Pencarian:** `where.exe ffmpeg` dan `where.exe ffprobe` gagal menemukan executable; pemindaian folder umum juga tidak menemukan `ffmpeg.exe`.

---

## 3. Pemeriksaan Dependensi Python untuk Pengolahan Audio

Pemeriksaan dilakukan pada lingkungan Python sistem (`Python 3.13.2`):

| Paket / Modul | Status | Versi | Fungsi untuk Proyek |
| :--- | :--- | :--- | :--- |
| `wave` (stdlib) | **TERSEDIA** | Bawaan Python | Membaca & memotong file WAV PCM 16-bit (`leo_full.wav`, `mia_full.wav`) tanpa dependensi eksternal. |
| `numpy` | **TERSEDIA** | `2.4.4` | Pemrosesan array sinyal audio, perhitungan energi RMS, dan deteksi keheningan (*silence detection*). |
| `scipy` | **TERSEDIA** | `1.17.1` | Pemfilteran sinyal / analisis envelope audio untuk segmentasi kalimat yang akurat. |
| `pillow` | **TERSEDIA** | `12.2.0` | Pengolahan gambar referensi & tekstur. |
| `pydub` | **BELUM TERINSTAL** | — | Manipulasi audio tingkat tinggi (memerlukan FFmpeg untuk format selain WAV). |
| `soundfile` | **BELUM TERINSTAL** | — | Baca/tulis audio berbasis `libsndfile`. |
| `librosa` | **BELUM TERINSTAL** | — | Analisis fitur audio lanjutan. |
| `webrtcvad` | **BELUM TERINSTAL** | — | *Voice Activity Detection* (opsional; sudah dapat digantikan dengan `numpy` + `scipy`). |
| `faster-whisper` | **BELUM TERINSTAL** | — | Transkripsi otomatis berstempel waktu (Speech-to-Text) untuk mencocokkan segmen audio ke 44 baris naskah secara otomatis. |
| `openai-whisper` | **BELUM TERINSTAL** | — | Alternatif transkripsi otomatis (membutuhkan `torch` & FFmpeg). |
| `SpeechRecognition` | **BELUM TERINSTAL** | — | Pengenalan ucapan (opsional). |
| `torch` / `torchaudio` | **BELUM TERINSTAL** | — | Backend deep learning jika memakai Whisper. |

> **Kesimpulan Audio Python:** Dengan `wave` + `numpy` + `scipy` yang sudah terinstal, **segmentasi audio WAV berbasis deteksi jeda/energi RMS sudah dapat langsung dijalankan**. Namun, **FFmpeg tetap wajib diinstal** untuk proses *muxing* video/audio hasil render Blender menjadi MP4 final (dan dibutuhkan jika ingin menggunakan `pydub` atau `whisper`).

---

## 4. Panduan Instalasi Software yang Belum Tersedia

### 1. Instalasi FFmpeg (Wajib)
Karena `winget` (`v1.30.310`) sudah tersedia di sistem, cara termudah adalah melalui PowerShell:

```powershell
winget install Gyan.FFmpeg
```

Setelah instalasi selesai:
1. Tutup dan buka kembali terminal/VS Code agar `PATH` terbarui.
2. Verifikasi dengan perintah:
   ```powershell
   ffmpeg -version
   ffprobe -version
   ```

*(Alternatif manual: unduh build Windows dari https://www.gyan.dev/ffmpeg/builds/, ekstrak ke `C:\ffmpeg`, lalu tambahkan `C:\ffmpeg\bin` ke System Environment Variables → `Path`.)*

### 2. (Opsional) Menambahkan Blender ke `PATH`
Agar `blender` bisa dipanggil langsung dari terminal tanpa mengetik `D:\blender.exe`:
- Tambahkan `D:\` ke Environment Variable `Path` (atau biarkan tetap di `D:\blender.exe` dan konfigurasikan path tersebut di skrip Python proyek).

### 3. (Opsional) Instalasi Library Python Tambahan untuk Audio & Auto-Timestamp
Jika ingin menggunakan transkripsi otomatis untuk mencocokkan segmen audio ke 44 baris naskah:

```powershell
pip install faster-whisper soundfile pydub
```

*(Catatan: Untuk kebutuhan dasar pemotongan WAV dan deteksi jeda, `wave` + `numpy` + `scipy` yang sudah ada sudah mencukupi tanpa instalasi tambahan.)*

---

## 5. Status Kesiapan Sebelum Tahap Berikutnya

- **Siap:** Python `3.13.2` (`wave`, `numpy`, `scipy`, `pillow`) dan Blender `5.3.0` (`D:\blender.exe`, `bpy` + Python `3.13.13`) sudah berfungsi melalui terminal.
- **Belum Siap:** **FFmpeg** belum terinstal.
- **Langkah Selanjutnya (Menunggu Konfirmasi Anda):**
  1. Instalasi **FFmpeg** (bisa langsung dijalankan via `winget install Gyan.FFmpeg` jika Anda setuju).
  2. Setelah FFmpeg siap (atau paralel untuk analisis WAV), lanjut ke **Tahap Segmentasi & Pemetaan Audio** (`leo_full.wav` & `mia_full.wav` → 44 segmen dialog sesuai `naskah_video.txt`), sebelum masuk ke pemodelan karakter 3D di Blender.

