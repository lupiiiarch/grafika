# Katalog Aset Animasi 2D — *"Kenapa Cuma Bumi yang Bisa Dihuni?"*

Seluruh aset visual, audio, SVG, dan timeline dialog per kalimat sudah siap di folder `assets_2d/` dan `audio/scenes_2d/` tanpa perlu menebak path, ukuran, atau durasi saat *prompting* pembuatan animasi Remotion.

* **Resolusi Target:** `1920 × 1080` (`30 fps`)
* **Total Durasi Suara:** `124.604s` (**3.738 frame** @ 30 fps)
* **Katalog JSON:** [manifest.json](file:///d:/praktik%20Grafika%20Komputer/grafika/assets_2d/manifest.json)
* **Timeline 18 Kalimat + Emosi:** [dialogue_timeline_2d.json](file:///d:/praktik%20Grafika%20Komputer/grafika/assets_2d/dialogue_timeline_2d.json)
* **Timeline Lip-Sync Viseme + Blink + Gestur:** [viseme_timeline_2d.json](file:///d:/praktik%20Grafika%20Komputer/grafika/assets_2d/rig/viseme_timeline_2d.json)
* **Timestamp 6 Scene:** [scene_timestamps.json](file:///d:/praktik%20Grafika%20Komputer/grafika/audio/scenes_2d/scene_timestamps.json)

---

## 1. Puppet Rig 2D Berartikulasi (`assets_2d/rig/`) — Gerak Alami Per Bagian Tubuh
Untuk animasi gerakan tangan, bahu, siku, kepala, kedipan mata, dan *lip-sync* mulut yang natural, setiap karakter dipotong menjadi **8 bagian terpisah + kepala tanpa mulut** (`head_mouthless.png`) lengkap dengan koordinat sendi (`pivot_local`, `pivot_global`, `parent`, `z_index`) dan landmark wajah di `rig.json`:

* **Leo Rig:** [leo/rig.json](file:///d:/praktik%20Grafika%20Komputer/grafika/assets_2d/rig/leo/rig.json) (`646 × 1000`, `8` part PNG + `head_mouthless.png`)
* **Mia Rig:** [mia/rig.json](file:///d:/praktik%20Grafika%20Komputer/grafika/assets_2d/rig/mia/rig.json) (`534 × 1000`, `8` part PNG + `head_mouthless.png`)
* **Bagian Tubuh Masing-Masing:** `head.png`, `head_mouthless.png`, `torso.png`, `arm_r_upper.png`, `arm_r_lower.png`, `arm_l_upper.png`, `arm_l_lower.png`, `leg_r.png`, `leg_l.png`.
* **8 Bentuk Mulut Lip-Sync (`assets_2d/rig/mouths/`):** `mouth_X.svg` (diam), `mouth_A.svg` (`M/B/P`), `mouth_B.svg` (konsonan), `mouth_C.svg` (`E/I`), `mouth_D.svg` (`A`), `mouth_E.svg` (`O`), `mouth_F.svg` (`U/W`), `mouth_shocked.svg` (kaget).
* **Preview Verifikasi Sendi & Pose:** [_rig_test_preview.png](file:///d:/praktik%20Grafika%20Komputer/grafika/assets_2d/rig/_rig_test_preview.png)

*(Opsional jika butuh pose khusus full-frame, sprite ekspresi tetap tersedia di `assets_2d/characters/`.)*

---

## 1B. Karakter 2D Ekspresi Siap Pakai (`assets_2d/characters/`)
Semua PNG berlatar transparan (`RGBA`), tinggi seragam `900 px`, siap dipakai dengan animasi *idle breathing*, *talking bounce*, dan pergantian ekspresi otomatis per baris dialog.

| File | Dimensi | Dipakai Saat Emosi / Momen |
| :--- | :---: | :--- |
| `leo_normal.png` | `442 × 900` | Ceria, optimis, outro |
| `leo_hot_cough.png` | `411 × 900` | Kepanasan / batuk polusi (Scene 1) & kecewa Mars (Scene 4) |
| `leo_shocked.png` | `531 × 900` | Syok oven Venus (Scene 3) & panik jatuh Saturnus (Scene 5) |
| `leo_thinking.png` | `350 × 900` | Berandai-andai pindah planet (Scene 1) & tersadar (Scene 6) |
| `mia_normal.png` | `447 × 900` | Ceria / ajakan penutup (Scene 6) |
| `mia_explaining.png` | `476 × 900` | Mengajak buka browser & memaparkan data |
| `mia_surprised.png` | `444 × 900` | Memperingatkan bahaya Venus (Scene 3) & Saturnus (Scene 5) |
| `mia_warm.png` | `396 × 900` | Penjelasan hangat tentang Bumi (Scene 6) |

---

## 2. Latar Belakang Kota (`assets_2d/backgrounds/`)
Kedua latar memiliki **perspektif & posisi gedung/jalan identik 1:1** (`1920 × 1080`, `RGB`), sehingga bisa langsung di-*crossfade* mulus pada Scene 6.

| File | Dimensi | Kegunaan |
| :--- | :---: | :--- |
| `bg_city_polluted.png` | `1920 × 1080` | Scene 1 & awal Scene 6 (kabut asap, knalpot gelap, sampah menumpuk) |
| `bg_city_clean.png` | `1920 × 1080` | Akhir Scene 6 (langit biru cerah, pohon hijau, bebas asap & sampah) |

---

## 3. Planet 2D Transparan (`assets_2d/planets/`)
Semua berukuran `800 × 800` (`RGBA` transparan) untuk ditampilkan di kartu hasil pencarian dan halaman tab browser.

| File | Dimensi | Keterangan |
| :--- | :---: | :--- |
| `planet_earth.png` | `800 × 800` | Bumi biru cerah & awan putih |
| `planet_venus.png` | `800 × 800` | Venus oranye-kuning panas |
| `planet_mars.png` | `800 × 800` | Mars merah berkarat dengan kawah |
| `planet_saturn.png` | `800 × 800` | Saturnus kuning keemasan dengan cincin utuh |

---

## 4. Elemen UI & Ikon SVG (`assets_2d/svg/`)
* `stamp_ditolak.svg` — Stempel merah **`DITOLAK ✕`** (hentakan penutup tiap tab planet)
* `thermometer_hot.svg` — Termometer merah `465°C` (Scene 3 Venus)
* `thermometer_cold.svg` — Termometer biru es `-63°C` (Scene 4 Mars)
* `icon_acid_rain.svg` — Awan & tetes hujan asam sulfat (Scene 3 Venus)
* `icon_no_oxygen.svg` — Ikon `O2` dicoret (Scene 4 Mars)
* `icon_wind.svg` — Ikon angin supersonik `1.800 km/jam` (Scene 5 Saturnus)
* `icon_no_floor.svg` — Ikon orang jatuh tanpa lantai (Scene 5 Saturnus)
* `cursor_pointer.svg` — Kursor mouse UI browser
* `thought_bubble.svg` — Balon pikiran Leo di Scene 1

---

## 5. Audio: Dialog, SFX & BGM

### Voice Over per Scene (`audio/scenes_2d/`)
* `scene_01_kota_polusi.mp3` — `22.340s`
* `scene_02_browser_search.mp3` — `12.563s`
* `scene_03_venus.mp3` — `23.696s`
* `scene_04_mars.mp3` — `24.171s`
* `scene_05_saturnus.mp3` — `21.012s`
* `scene_06_penutup_bumi.mp3` — `20.822s`

### Efek Suara (`assets_2d/sfx/`) & Musik Latar (`assets_2d/bgm/`)
| File | Durasi | Momen Pakai |
| :--- | :---: | :--- |
| `sfx_whoosh.mp3` | `0.55s` | Transisi adegan / masuk layar |
| `sfx_click.mp3` | `0.14s` | Klik kartu / pindah tab browser |
| `sfx_typing.mp3` | `2.60s` | Mengetik di kolom pencarian (Scene 2) |
| `sfx_alarm_sizzle.mp3` | `1.60s` | Alarm & uap panas 465°C Venus (Scene 3) |
| `sfx_stamp.mp3` | `0.35s` | Hentakan stempel `DITOLAK ✕` (Scene 3, 4, 5) |
| `sfx_wind.mp3` | `2.40s` | Deru angin dingin Mars & angin Saturnus |
| `sfx_cartoon_fall.mp3` | `1.10s` | Efek melayang jatuh tanpa lantai di Saturnus (Scene 5) |
| `sfx_chime_warm.mp3` | `1.80s` | Momen hangat Bumi & outro (Scene 6) |
| `bgm_upbeat_soft.mp3` | `130.0s` | BGM lembut sepanjang video (`volume ~0.12–0.15` saat ada dialog) |

---

## 6. Contoh Prompt Akhir Siap Pakai (untuk Tahap Animasi Remotion)

> *"Buatkan proyek animasi 2D **Remotion** (`1920×1080`, `30 fps`, total `3738` frame / `124.604s`) di folder `video-2d/` dengan mengikuti [assets_2d/manifest.json](file:///d:/praktik%20Grafika%20Komputer/grafika/assets_2d/manifest.json), [assets_2d/dialogue_timeline_2d.json](file:///d:/praktik%20Grafika%20Komputer/grafika/assets_2d/dialogue_timeline_2d.json), dan [assets_2d/rig/viseme_timeline_2d.json](file:///d:/praktik%20Grafika%20Komputer/grafika/assets_2d/rig/viseme_timeline_2d.json).*
> *Gunakan **2D Puppet Rig** Leo (`assets_2d/rig/leo/rig.json`) dan Mia (`assets_2d/rig/mia/rig.json`) sehingga setiap bagian tubuh (`head_mouthless`, `torso`, `arm_upper`, `arm_lower`, `leg`) berotasi halus pada `pivot_local` sesuai `gesture_preset` tiap kalimat (`cough_fan`, `think_chin`, `wave_hi`, `point_explain`, `shocked_hands_up`, `warm_nod`, `nod_listen`), dipadukan dengan swap SVG mulut (`mouth_X..F`, `mouth_shocked`) sesuai `viseme_spans` serta kedipan kelopak mata sesuai `blinks`.*
> *Gunakan background `bg_city_polluted.png` & `bg_city_clean.png`, planet di `assets_2d/planets/`, ikon di `assets_2d/svg/`, audio dialog per scene di `audio/scenes_2d/`, SFX di `assets_2d/sfx/`, dan `bgm_upbeat_soft.mp3` (volume pelan `0.14`).*
> *Sinkronkan animasi UI browser (Scene 2–5), stempel `DITOLAK`, teks kata kunci (`kinetic_text`), dan subtitle bersih di bawah layar tepat sesuai timeline."*
