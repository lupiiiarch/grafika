# Laporan Audit Modeling Karakter — FUN FACT TATA SURYA!

**Tanggal Audit:** 28 November 2026  
**Auditor:** Antigravity (Automated + Visual Inspection)  
**Blender Versi:** 5.3.0 (`D:\blender.exe`)  
**Script Audit:** `scripts/audit_characters.py`  
**Data Mentah:** `reports/audit_raw.json`

---

## 1. Daftar File Karakter yang Ditemukan

| File | Ukuran | Backup (.blend1) | Status |
|:---|:---|:---|:---|
| `assets/models/leo_bumi.blend` | 324,3 KB | ✅ Ada (323,7 KB) | ✅ TERSIMPAN |
| `assets/models/leo_astronaut.blend` | 386,2 KB | ✅ Ada (381,4 KB) | ✅ TERSIMPAN |
| `assets/models/mia_bumi.blend` | 347,6 KB | ✅ Ada (347,9 KB) | ✅ TERSIMPAN |
| `assets/models/mia_astronaut.blend` | 407,4 KB | ✅ Ada (405,5 KB) | ✅ TERSIMPAN |

Catatan: `.blend1` adalah *auto-backup* Blender dari iterasi sebelumnya — tidak perlu dihapus.

---

## 2. Preview Render Karakter

> Semua pratinjau dirender menggunakan engine **EEVEE Next** (800×800 px, latar biru-abu gelap, studio 3-point lighting).

| Karakter | File Preview | Status Visual |
|:---|:---|:---|
| `leo_bumi` | `renders/preview/char_leo_bumi.png` (575 KB) | ✅ Karakter lengkap terlihat jelas |
| `leo_astronaut` | `renders/preview/char_leo_astronaut.png` (587 KB) | ✅ Karakter lengkap, visor terlihat |
| `mia_bumi` | `renders/preview/char_mia_bumi.png` (578 KB) | ✅ Karakter lengkap terlihat jelas |
| `mia_astronaut` | `renders/preview/char_mia_astronaut.png` (593 KB) | ✅ Karakter lengkap, visor terlihat |

---

## 3. Objek di Dalam Setiap File Blender

| Karakter | Nama Objek Tubuh | Verts | Faces | Nama Armature | Nama Face Rig |
|:---|:---|:---|:---|:---|:---|
| `leo_bumi` | `leo_bumi_Body` | 6.426 | 6.554 | `leo_bumi_Rig` | `Face_Animated` |
| `leo_astronaut` | `leo_astronaut_Body` | 8.900 | 9.044 | `leo_astronaut_Rig` | `Face_Animated` |
| `mia_bumi` | `mia_bumi_Body` | 7.414 | 7.558 | `mia_bumi_Rig` | `Face_Animated` |
| `mia_astronaut` | `mia_astronaut_Body` | 9.832 | 9.990 | `mia_astronaut_Rig` | `Face_Animated` |

Verts lebih banyak pada kostum astronot karena tambahan geometri helm, *backpack*, sarung tangan, dan sepatu bot.

---

## 4. Pemeriksaan Armature / Rigging

Semua 4 karakter memiliki armature dengan **18 tulang** yang identik dan lengkap:

| Bone | Status (semua karakter) |
|:---|:---|
| `Root` | ✅ |
| `Pelvis` | ✅ |
| `Spine` | ✅ |
| `Chest` | ✅ |
| `Neck` | ✅ |
| `Head` | ✅ |
| `UpperArm.L` / `UpperArm.R` | ✅ |
| `Forearm.L` / `Forearm.R` | ✅ |
| `Hand.L` / `Hand.R` | ✅ |
| `Thigh.L` / `Thigh.R` | ✅ |
| `Shin.L` / `Shin.R` | ✅ |
| `Foot.L` / `Foot.R` | ✅ |

Modifier `ARMATURE` terpasang di semua mesh (Body dan Face_Animated) dengan `use_vertex_groups=True`.

> **Catatan:** Hierarki tulang: `Root → Pelvis → Spine → Chest → Neck → Head`. Lengan dan kaki berasal dari `Pelvis` dan `Chest`. Ini sesuai untuk animasi kartun.

---

## 5. Pemeriksaan Shape Keys Lip-Sync & Ekspresi

Objek `Face_Animated` di semua karakter memiliki **14 shape keys** yang identik:

| Shape Key | Deskripsi | Nilai Default | Status |
|:---|:---|:---|:---|
| `Basis` | Pose netral / mulut tertutup | 1.0 | ✅ |
| `viseme_X` | Rest / diam | 0.0 | ✅ |
| `viseme_A` | Bilabial tertutup (M, B, P) | 0.0 | ✅ |
| `viseme_B` | Konsonan semi-terbuka (K, S, T, D, N, R, G...) | 0.0 | ✅ |
| `viseme_C` | Vokal mid-terbuka (E, I) | 0.0 | ✅ |
| `viseme_D` | Vokal terbuka lebar (A) | 0.0 | ✅ |
| `viseme_E` | Vokal bulat-mid (O) | 0.0 | ✅ |
| `viseme_F` | Vokal maju-bulat (U, W) | 0.0 | ✅ |
| `viseme_G` | Labio-dental (F, V) | 0.0 | ✅ |
| `viseme_H` | Lateral alveolar (L) | 0.0 | ✅ |
| `smile` | Ekspresi senang | 0.0 | ✅ |
| `surprised` | Ekspresi terkejut | 0.0 | ✅ |
| `blink_L` | Kedipan kelopak mata kiri | 0.0 | ✅ |
| `blink_R` | Kedipan kelopak mata kanan | 0.0 | ✅ |

Semua nilai non-Basis = **0.0** (benar — tidak ada shape key yang aktif secara default).

### Pemetaan Viseme ke Shape Keys (untuk `viseme_timeline.json`)

| Kode Viseme (`viseme_timeline.json`) | Shape Key di Blender | Fonem Indonesia |
|:---|:---|:---|
| `X` | `viseme_X` | Jeda / diam |
| `A` | `viseme_A` | M, B, P |
| `B` | `viseme_B` | K, G, T, D, S, N, R, C, J, NG, NY |
| `C` | `viseme_C` | E, I |
| `D` | `viseme_D` | A |
| `E` | `viseme_E` | O |
| `F` | `viseme_F` | U, W |
| `G` | `viseme_G` | F, V |
| `H` | `viseme_H` | L |

---

## 6. Pemeriksaan Material

### leo_bumi — 13 material
Semua alpha=1.0 (opak penuh), roughness sesuai karakter kartun. ✅

### leo_astronaut — 16 material (tambahan: Suit_White, Suit_Blue, Suit_Orange, Suit_Yellow, Helmet_Visor, Coral_Red)
| Material Kunci | Alpha | Transmission | Roughness | Blend Method | Status |
|:---|:---|:---|:---|:---|:---|
| `Helmet_Visor` | **0.14** | 0.0 | 0.05 | `BLEND` | ✅ Transparan (wajah terlihat) |
| `Suit_White` | 1.0 | 0.0 | 0.42 | HASHED | ✅ |
| `Suit_Blue` | 1.0 | 0.0 | 0.38 | HASHED | ✅ |
| `Suit_Orange` | 1.0 | 0.0 | 0.40 | HASHED | ✅ |
| `Suit_Yellow` | 1.0 | 0.0 | 0.40 | HASHED | ✅ |

### mia_bumi — 13 material
Tambahan `Mia_SkyBlue` dan `Coral_Red` (scrunchie, tali celana). ✅

### mia_astronaut — 13 material (Helmet_Visor alpha=0.14 ✅)
Material sama dengan Leo astronaut, perbedaan sabuk (`Suit_Yellow` pada Mia). ✅

---

## 7. Pemeriksaan Bounding Box & Proporsi

| Karakter | X (lebar total) | Y (kedalaman) | Z (tinggi total) |
|:---|:---|:---|:---|
| `leo_bumi` Body | 0.710 m | 0.442 m | 1.168 m |
| `leo_astronaut` Body | 0.732 m | 0.461 m | 1.188 m |
| `mia_bumi` Body | 0.710 m | 0.449 m | 1.188 m |
| `mia_astronaut` Body | 0.732 m | 0.461 m | 1.187 m |

Proporsi konsisten: Leo dan Mia hampir identik tingginya (~1.17–1.19 m dalam unit Blender). Kostum astronot menambah lebar kecil (~0.022 m sisi kanan-kiri) karena padding bahu + sarung tangan. ✅

Face_Animated (`Face_Animated` pada semua karakter): bb_min Z=0.880, bb_max Z=1.018 — tepat di area wajah, tidak overlap dengan tubuh. ✅

---

## 8. Pemeriksaan Transparansi Visor Helm

- `leo_astronaut`: `Helmet_Visor` alpha=**0.14**, `blend_method="BLEND"` → wajah terlihat dari luar visor ✅
- `mia_astronaut`: `Helmet_Visor` alpha=**0.14**, `blend_method="BLEND"` → wajah terlihat dari luar visor ✅
- Helm menggunakan geometri cangkang berlubang di bagian depan (front window cut) → tidak ada shell opaque yang menutupi muka ✅

---

## 9. Temuan Masalah

**Tidak ada masalah kritis yang ditemukan.** Audit Blender mengembalikan `0 issues` untuk semua 4 karakter.

### Catatan Perbaikan yang Sudah Dilakukan Selama Sesi Ini
| Iterasi | Masalah | Solusi |
|:---|:---|:---|
| 1 | Kamera preview terlalu dekat — hanya lengan terlihat | Kamera diposisikan ke posisi ¾ depan yang benar |
| 2 | `Face_Animated` BB Z sangat besar (−2391 s.d. +11587) karena shape keys non-zero | Semua shape key non-Basis di-reset ke `value=0.0` |
| 3 | Visor helm terlalu opak (alpha=0.22, transmission=0.85 justru menyebabkan artefak putih) | Diganti ke alpha=0.14, transmission=0.0 (pure alpha blend) |

---

## 10. Kesimpulan & Status

| Aspek | Status |
|:---|:---|
| File .blend tersimpan (4/4) | ✅ LULUS |
| Preview render tersimpan (4/4) | ✅ LULUS |
| Armature 18 tulang lengkap (4/4) | ✅ LULUS |
| Modifier Armature terpasang di semua mesh | ✅ LULUS |
| Shape keys lip-sync (14 keys × 4 karakter) | ✅ LULUS |
| Semua shape key non-Basis = 0.0 (default bersih) | ✅ LULUS |
| Visor transparan (alpha=0.14) | ✅ LULUS |
| Material opak tidak bocor alpha | ✅ LULUS |
| Proporsi tubuh konsisten antar 4 karakter | ✅ LULUS |
| Pemetaan viseme → shape key terdokumentasi | ✅ LULUS |
| Isu kritis yang belum diselesaikan | ✅ NIHIL |

---

## 11. Rekomendasi Tahap Berikutnya

Modeling, rigging, dan facial rig keempat karakter telah **diverifikasi melalui Blender dan lolos seluruh pemeriksaan**. Karakter siap untuk tahap berikutnya:

1. **Tahap 3 — Pembuatan Aset Lingkungan 3D**: Matahari, 8 planet + Bulan, roket, *starfield/skybox*, dan aset edukatif per scene (Olympus Mons, Great Red Spot, cincin Saturnus, dsb.) — simpan di `assets/models/`.
2. **Tahap 4 — Penyusunan Scene Blender** (Scene 1–9): Merakit karakter + lingkungan ke dalam file scene terpisah (`scenes/scene_01.blend` dst.) dengan animasi, kamera, dan pencahayaan sesuai `dialogue_timeline.json`.
3. **Tahap 5 — Baking Lip-Sync**: Menggunakan `viseme_timeline.json` untuk menganimasikan shape key `viseme_X`–`viseme_H` pada `Face_Animated` per dialog secara otomatis via skrip Python.

