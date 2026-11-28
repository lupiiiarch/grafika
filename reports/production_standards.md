# Standar Produksi Final — FUN FACT TATA SURYA!

**Tanggal Penetapan:** 28 November 2026  
**Status:** **BERLAKU SEBAGAI STANDAR PRODUKSI RESMI**

---

## 1. Keputusan Produksi Audio & Durasi Video

Berdasarkan keputusan final pemilik proyek, seluruh audio dialog asli **Leo** dan **Mia** dipertahankan sepenuhnya:

1. **Audio Asli Tidak Diubah:**
   - File sumber `audio/original/leo_full.wav` dan `audio/original/mia_full.wav` tidak dipercepat, tidak diperlambat, tidak dipotong/dihapus dialognya, serta tidak diubah *pitch*, *tempo*, maupun karakter suaranya.
   - Seluruh 44 segmen WAV di `audio/segments/scene_01/` hingga `scene_09/` mempertahankan format asli (`24.000 Hz`, `16-bit PCM`, `Mono`).
2. **Naskah Tetap Utuh:**
   - Seluruh 44 baris dialog dalam 9 scene pada [naskah_video.txt](file:///d:/SEMESTER%205/PRAKTIK%20GRAFIKA%20KOMPUTER/FUN_FACT_TATA_SURYA/storyboard/naskah_video.txt) dipertahankan tanpa pengurangan maupun perubahan isi.
3. **Timeline & Durasi Video Mengikuti Audio:**
   - Acuan waktu utama produksi adalah [dialogue_timeline.json](file:///d:/SEMESTER%205/PRAKTIK%20GRAFIKA%20KOMPUTER/FUN_FACT_TATA_SURYA/dialogue_timeline.json) dan [viseme_timeline.json](file:///d:/SEMESTER%205/PRAKTIK%20GRAFIKA%20KOMPUTER/FUN_FACT_TATA_SURYA/viseme_timeline.json).
   - Total durasi ucapan murni adalah **361,68 detik** dan durasi timeline video terjadwal adalah **365,18 detik (~6 menit 5 detik)** (menggantikan target awal 5 menit / 300 detik).
4. **Sinkronisasi Animasi:**
   - *Lip-sync*, ekspresi wajah, kedipan mata, gestur menunjuk objek, transisi antar-scene, dan pergerakan kamera wajib mengikuti timestamp pada `dialogue_timeline.json` dan `viseme_timeline.json`.

---

## 2. Arsitektur Produksi 3D (Blender + Python)

- **Software Utama:** Blender `5.3.0` (`D:\blender.exe`) & Python `3.13`.
- **Karakter 3D:** 4 model *rigged* di `assets/models/`:
  - `leo_bumi.blend`
  - `leo_astronaut.blend`
  - `mia_bumi.blend`
  - `mia_astronaut.blend`
- **Aset Lingkungan & Properti:** Matahari, 8 planet + Bulan, roket 3D, serta elemen visual edukatif sesuai naskah 9 scene.
- **Output Render:** `renders/preview/` untuk uji coba dan `renders/final/` untuk hasil akhir yang digabungkan dengan audio menggunakan FFmpeg `9.1`.

