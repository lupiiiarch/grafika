# Laporan Analisis Awal Proyek — FUN FACT TATA SURYA!

**Tanggal Analisis:** 28 November 2026  
**Lokasi Proyek:** `d:\SEMESTER 5\PRAKTIK GRAFIKA KOMPUTER\FUN_FACT_TATA_SURYA`  
**Target Produksi:** Video animasi edukasi 3D menggunakan **Blender** dan **Python**.  
> **Pembaruan Standar Produksi (28 Nov 2026):** Seluruh audio asli Leo & Mia dipertahankan tanpa perubahan tempo/pitch/pemotongan dialog. Durasi video final mengikuti [dialogue_timeline.json](file:///d:/SEMESTER%205/PRAKTIK%20GRAFIKA%20KOMPUTER/FUN_FACT_TATA_SURYA/dialogue_timeline.json) (**~365,18 detik / ~6 menit 5 detik**). Lihat [production_standards.md](file:///d:/SEMESTER%205/PRAKTIK%20GRAFIKA%20KOMPUTER/FUN_FACT_TATA_SURYA/reports/production_standards.md).

---

## 1. Struktur Folder Proyek

### Kondisi Awal (Sebelum Inisialisasi)
Saat proyek dibuka, hanya tersedia 3 folder utama berisi aset mentah:
- `assets/characters/`
- `audio/original/`
- `storyboard/`

### Kondisi Setelah Dilengkapi
Struktur folder telah dilengkapi tanpa menghapus atau menimpa file yang sudah ada:

```text
FUN_FACT_TATA_SURYA/
├── assets/
│   ├── characters/          # [TERSEDIA] Model sheet referensi Leo & Mia (4 PNG)
│   ├── models/              # [DIBUAT] Penyimpanan model 3D (.blend) karakter, roket, planet, properti
│   └── textures/            # [DIBUAT] Tekstur planet, HDRI luar angkasa, material
├── audio/
│   ├── original/            # [TERSEDIA] Audio dialog asli (leo_full.wav, mia_full.wav) — tidak diubah
│   ├── segments/            # [DIBUAT] Potongan audio per baris dialog hasil segmentasi
│   └── bgm_sfx/             # [DIBUAT] Musik latar (BGM) dan efek suara (SFX)
├── renders/
│   ├── preview/             # [DIBUAT] Render uji coba / viewport preview per scene
│   └── final/               # [DIBUAT] Hasil render final (frame/video)
├── reports/                 # [DIBUAT] Laporan analisis dan progres produksi
├── scenes/                  # [DIBUAT] File scene Blender (.blend) per scene (Scene 1–9)
├── scripts/                 # [DIBUAT] Skrip otomatisasi Python (audio, rigging, animasi, render)
└── storyboard/              # [TERSEDIA] Naskah lengkap (naskah_video.txt)
```

---

## 2. Daftar Aset yang Berhasil Ditemukan

### A. Gambar Referensi Karakter (`assets/characters/`)
Keempat file merupakan **3-view Model Sheet (Front, Side, Back)** berformat PNG (RGB, tanpa alpha transparan), berukuran **1200 × 896 piksel**:

| Nama File | Ukuran File | Resolusi & Mode | Deskripsi Visual Karakter |
| :--- | :--- | :--- | :--- |
| `leo_bumi.png` | 894.654 bytes (~874 KB) | 1200×896 PNG (RGB) | **Model Sheet : Leo (Pakaian Bumi)** — Anak laki-laki berambut cokelat, topi bisbol biru dipakai terbalik, kaos biru bersaku dada, sarung tangan *fingerless* cokelat, celana pendek kuning, kaus kaki putih, sepatu sneaker biru-putih. |
| `leo_astronaut.png` | 894.654 bytes | 1200×896 PNG (RGB) | **Astronaut Model Sheet : Leo** — Baju astronot putih-krem dengan aksen biru, oranye, dan kuning; panel kontrol dada dengan selang biru & tombol merah; unit *backpack* di punggung; sarung tangan biru; sepatu bot biru-kuning; helm bulat dengan visor kaca transparan. |
| `mia_bumi.png` | 824.393 bytes (~805 KB) | 1200×896 PNG (RGB) | **Model Sheet : Mia (Pakaian Bumi)** — Anak perempuan berambut cokelat diikat kuncir kuda tinggi bergelombang dengan ikat rambut merah/coral, kaos biru muda berkerah & saku kuning, celana pendek kuning bertali coral, kaus kaki putih, sepatu sneaker *high-top* merah-oranye. |
| `mia_astronaut.png` | 904.774 bytes (~884 KB) | 1200×896 PNG (RGB) | **Astronaut Model Sheet : Mia** — Baju astronot putih-krem dengan aksen biru, oranye, dan kuning; panel kontrol dada; *backpack* di punggung; kantong paha biru di sisi kanan; sarung tangan biru; sepatu bot biru-oranye; helm kaca transparan dengan dua kuncir rambut samping mencuat di bawah *ear-comm*. |

### B. Audio Dialog (`audio/original/`)
- `leo_full.wav` (8.636.204 bytes / ~8,24 MB)
- `mia_full.wav` (9.075.884 bytes / ~8,66 MB)

### C. Naskah & Storyboard (`storyboard/`)
- `naskah_video.txt` (17.256 bytes, 92 baris)

---

## 3. Informasi Teknis Kedua File Audio

Pemeriksaan dilakukan secara *read-only* menggunakan modul standar Python `wave`:

| Properti Teknis | `leo_full.wav` | `mia_full.wav` |
| :--- | :--- | :--- |
| **Format / Kompresi** | WAV PCM (`NONE` / uncompressed) | WAV PCM (`NONE` / uncompressed) |
| **Jumlah Channel** | 1 (Mono) | 1 (Mono) |
| **Sample Rate** | 24.000 Hz | 24.000 Hz |
| **Bit Depth** | 16-bit (2 bytes/sample) | 16-bit (2 bytes/sample) |
| **Total Frames** | 4.318.080 frames | 4.537.920 frames |
| **Durasi Total** | **179,92 detik** (2 menit 59,92 detik) | **189,08 detik** (3 menit 9,08 detik) |
| **Ukuran File** | 8.636.204 bytes (~8,24 MB) | 9.075.884 bytes (~8,66 MB) |

> **Catatan:** Total gabungan durasi kedua file audio mentah adalah **369,00 detik** (6 menit 9 detik), yang kemungkinan mencakup jeda antar-kalimat. Perlu dilakukan segmentasi berbasis deteksi keheningan (*silence detection*) atau transkripsi berstempel waktu untuk memetakan tiap segmen ke 44 baris dialog dalam rentang 5 menit (300 detik).

---

## 4. Ringkasan Isi Naskah dan Pembagian 9 Scene

Naskah `storyboard/naskah_video.txt` berisi **44 baris dialog/segmen** (gabungan dialog Leo dan Mia, ditandai `[ASLI]` dan `[BARU]`) yang terbagi menjadi **9 Scene** berdurasi total **05:00**:

| Scene | Rentang Waktu | Fokus Materi & Aksi Utama |
| :--- | :--- | :--- |
| **Scene 1** | `00:00 – 00:30` | **Pembukaan & Fakta Tata Surya** — Leo & Mia (pakaian Bumi) di samping roket 3D di atas Bumi; membahas 99,86% massa tata surya adalah Matahari, 8 planet hanya 0,14%, serta kecepatan tata surya mengelilingi Bima Sakti (828.000 km/jam). |
| **Scene 2** | `00:30 – 00:45` | **Persiapan & Peluncuran Roket** — Transformasi ke baju astronot (*Zaaap!*), hitung mundur *Liftoff*, menembus Garis Kármán (100 km), suara di ruang hampa, dan fenomena *Cold Welding*. |
| **Scene 3** | `00:45 – 01:20` | **Matahari** — Ukuran Matahari (muat 1 juta Bumi), fusi 600 juta ton hidrogen/detik, waktu tempuh foton dari inti ke permukaan (100.000 tahun) dan ke Bumi (8 menit 20 detik). |
| **Scene 4** | `01:20 – 02:10` | **Merkurius & Venus** — Merkurius mengorbit 88 hari, menyusut >14 km karena inti mendingin, kawah kutub berisi es abadi; Venus planet terpanas (465°C), rotasi terbalik (*retrograde*: 1 hari = 243 hari Bumi > 1 tahun = 225 hari), hujan asam sulfat, dan salju logam timbal/bismut. |
| **Scene 5** | `02:10 – 03:00` | **Bumi & Mars** — Bumi bukan nama dewa mitologi, ekuator menggembung +43 km, tabrakan purba Theia pembentuk Bulan; Mars dengan *Olympus Mons* (3x Everest, seluas Prancis) dan fenomena *sunset* berwarna biru. |
| **Scene 6** | `03:00 – 03:40` | **Jupiter** — *Great Red Spot* (badai abadi lebih besar dari Bumi), rotasi tercepat (9 jam 55 menit), samudra hidrogen metalik cair, dan hujan berlian dari metana & petir. |
| **Scene 7** | `03:40 – 04:20` | **Saturnus** — Cincin dari miliaran es & batu, lebar 282.000 km namun tebal rata-rata hanya 10 meter, massa jenis lebih ringan dari air (dapat mengapung), dan badai **Hexagon** di kutub utara. |
| **Scene 8** | `04:20 – 04:50` | **Uranus & Neptunus** — Uranus berputar miring 98° (42 tahun siang / 42 tahun malam, suhu -224°C); Neptunus berangin supersonik hingga 2.000 km/jam dengan 1 tahun = 165 tahun Bumi (1846 → 2011). |
| **Scene 9** | `04:50 – 05:00` | **Penutup (Outro)** — Rekap singkat di kokpit roket bersama deretan 8 planet 3D dan ajakan interaksi di kolom komentar. |

---

## 5. Status Kesiapan Blender dan Python

| Komponen | Status | Detail Hasil Pemeriksaan |
| :--- | :--- | :--- |
| **Python** | **TERSEDIA** | **Python 3.13.2** terdeteksi melalui `python` dan `py` di PATH. |
| **Library Python Terpasang** | **SEBAGIAN TERSEDIA** | Tersedia: `numpy` (2.4.4), `scipy` (1.17.1), `pillow` (12.2.0), `matplotlib` (3.10.9), `pandas` (3.0.2), `requests` (2.33.1), `tqdm` (4.67.3), serta modul standar `wave`. |
| **Blender** | **BELUM TERSEDIA** | Tidak ditemukan di PATH, `C:\Program Files\Blender Foundation`, `AppData\Local\Programs`, maupun `D:\`. |
| **FFmpeg / FFprobe** | **BELUM TERSEDIA** | Tidak ditemukan di PATH sistem. |
| **Package Manager (`winget`)** | **TERSEDIA** | `winget v1.30.310` tersedia untuk mempermudah instalasi Blender dan FFmpeg. |

---

## 6. Daftar Kebutuhan Instalasi Tambahan

Untuk menjalankan alur kerja produksi 3D berbasis Blender + Python secara penuh, berikut komponen yang perlu diinstal:

1. **Blender (Wajib)** — Disarankan versi **Blender 4.2 LTS** atau versi stabil terbaru (misalnya via `winget install BlenderFoundation.Blender` atau installer resmi dari blender.org) untuk pemodelan 3D, *rigging*, animasi, *lighting*, *camera*, dan *rendering* (Cycles/EEVEE), sekaligus menyediakan Python internal Blender (`bpy`).
2. **FFmpeg (Wajib)** — Untuk pemrosesan audio/video, konversi format, dan penggabungan hasil render frame + trek audio menjadi video MP4 final (misalnya via `winget install Gyan.FFmpeg`).
3. **Library Python Tambahan (Opsional/Pendukung Otomatisasi):**
   - `soundfile` atau `pydub` (untuk memotong dan mengekspor segmen WAV per baris dialog dengan mudah).
   - `faster-whisper` atau `openai-whisper` (jika ingin mendeteksi *timestamp* setiap kalimat di `leo_full.wav` dan `mia_full.wav` secara otomatis untuk sinkronisasi animasi & *lip-sync*).
   - **Rhubarb Lip Sync** (opsional, *CLI tool* untuk menghasilkan data *viseme/mouth shape* otomatis dari segmen audio WAV ke *shape keys* mulut karakter di Blender).

---

## 7. Kendala yang Ditemukan

1. **Blender dan FFmpeg belum terinstal** di sistem, sehingga belum dapat menjalankan skrip `bpy` atau melakukan *rendering* / *muxing* video.
2. **Audio masih berupa dua file utuh (`leo_full.wav` dan `mia_full.wav`)**, belum terpecah menjadi 44 klip segmen per dialog dan belum memiliki *timestamp* eksak untuk sinkronisasi ke *timeline* 5 menit (300 detik / 7.200–9.000 frame tergantung FPS).
3. **Aset 3D belum tersedia:** Model 3D karakter Leo & Mia (versi Bumi dan Astronot), roket 3D, 8 planet + Matahari + Bulan, serta aset tekstur luar angkasa, BGM, dan SFX belum dibuat/dikumpulkan.
4. **Catatan inkonsistensi pada header `naskah_video.txt`:** Bagian atas naskah (`baris 1–41`) masih memuat catatan rencana lama berbasis *Three.js / 2.5D* yang merujuk ke nama file `1.png`–`4.jpg`. Hal ini tidak memengaruhi isi naskah 9 scene (`baris 44–92`), namun implementasi produksi akan mengikuti arsitektur baru (**Blender 3D + Python**) dan referensi karakter aktual (`assets/characters/*.png`).

---

## 8. Rekomendasi Tahapan Pengerjaan Berikutnya

Setelah Anda menyetujui laporan ini, berikut urutan tahapan kerja yang disarankan:

1. **Tahap 1 — Instalasi Lingkungan:** Menginstal **Blender** dan **FFmpeg**, lalu memverifikasi eksekusi Blender secara *headless* (`blender --background --python ...`).
2. **Tahap 2 — Analisis & Segmentasi Audio:** Membuat skrip Python di `scripts/` untuk mendeteksi jeda/kalimat pada `leo_full.wav` dan `mia_full.wav`, memetakan ke 44 baris naskah, memotong ke `audio/segments/`, dan menyusun *timeline* presisi (FPS 24 atau 30) agar total durasi tepat 5 menit.
3. **Tahap 3 — Pemodelan & Rigging Karakter 3D:** Membuat model 3D karakter **Leo** dan **Mia** (versi Bumi & Astronot) di Blender berdasarkan *model sheet* `assets/characters/`, lengkap dengan *Armature* (tulang tubuh & tangan penunjuk), *Shape Keys* ekspresi wajah & *lip-sync*.
4. **Tahap 4 — Pembuatan Aset Lingkungan & Properti 3D:** Membuat aset Matahari, 8 planet dengan fitur khas masing-masing (es Merkurius, *Olympus Mons* Mars, *Great Red Spot* Jupiter, cincin & Hexagon Saturnus, kemiringan Uranus, dll.), roket 3D, serta *starfield/skybox* di `assets/models/`.
5. **Tahap 5 — Penyusunan 9 Scene & Animasi:** Merakit `scenes/scene_01.blend` hingga `scene_09.blend` (atau *master scene*), menganimasikan karakter, kamera, *lighting*, dan efek teks kinetik sesuai tabel koreografi naskah.
6. **Tahap 6 — Test Render, Final Render & Compositing:** Melakukan *preview render* beresolusi rendah di `renders/preview/`, lalu *final render* di `renders/final/` dan menggabungkannya dengan audio dialog + BGM/SFX menggunakan FFmpeg/Blender VSE.

