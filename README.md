# Sembilan Alam

Portfolio 3D bertema mitologi Nordik. Tokohnya adalah Awen versi Viking, yang berjalan dari pohon Yggdrasil ke sembilan alam ditemani Huginn, gagak Odin. Di tiap alam ada penghuni yang bisa diajak bicara dan pengalaman kerja atau project yang tersembunyi, 15 temuan semuanya.

| Kendali | Desktop | Ponsel |
| --- | --- | --- |
| Berjalan | Klik tempat tujuan, atau `W A S D` | Ketuk tempat tujuan |
| Lari, lompat | `Shift`, `Spasi` | |
| Melihat sekeliling | Geser | Geser |
| Membuka temuan | `E` | Ketuk tombolnya |
| Pindah ke alam berikutnya | Masuk ke gerbang cahaya, atau `N` | Masuk ke gerbang cahaya, atau ketuk tautannya |
| Minta petunjuk Huginn | `H` | Ketuk tautannya |
| Kembali ke pohon | `Esc` | Tombol kiri atas |

## Menjalankan

```bash
npm install
npm run dev       # http://localhost:5173
npm run build     # hasil ada di dist/, siap diunggah ke hosting statis mana pun
npm run preview   # mencoba hasil build
```

Blender hanya diperlukan untuk mengubah dunia 3D-nya. Model yang sudah jadi tersimpan di `public/world`.

## Mengubah isi

Semua teks, dalam bahasa Inggris dan Indonesia, ada di `src/content.ts`: profil, kontak, nama alam, 15 temuan, dan ucapan para penghuni (`says`). Gambar project ada di `public/img`. Kalau ukuran gambarnya bukan 591 x 1280, isi `size` pada temuan itu.

| Alam | Temuan |
| --- | --- |
| Asgard | PT In Fashion (kerja), Production Tracker |
| Vanaheim | Jus Masa Lalu, BAIKO |
| Alfheim | Kalani Blooms, InfoProduk.id |
| Midgard | Tentang saya, SiRada |
| Jotunheim | Storefront Web, Mbak Inem |
| Svartalfheim | PT Jangkar Teknologi Indonesia (kerja), Toolkit |
| Niflheim | Dimata IT Solutions (magang) |
| Muspelheim | AI Automation Ticketing |
| Helheim | m-TWIN |

## Mengubah dunia

Dunia dibuat dengan kode Python di `blender/`, satu berkas per alam di `blender/realms/`. Tidak ada berkas `.blend`.

```bash
npm run world -- midgard   # bangun ulang satu alam
npm run world -- folk      # tokoh utama, penghuni, dan hewan
npm run world -- wild      # gunung, tekstur, dan ranting yang dipakai semua alam
npm run world              # semuanya
```

Perlu Blender 5 dan ffmpeg. Kalau Blender tidak ditemukan otomatis, isi variabel `BLENDER` dengan lokasinya.

Urutannya: Python membentuk model, Cycles memanggang bayangan dan cahaya ke warna vertex, lalu `scripts/pack.mjs` menghaluskan permukaannya dan mengompresnya ke `public/world`. Gambar di `public/cards` adalah tangkapan layar dari situsnya sendiri, jadi perlu diganti manual kalau tampilan alam berubah. Titik temuan (`s.relic`) dan tempat mendarat (`s.spawn`) juga diatur di berkas alam. Id di `s.relic` harus sama dengan id di `src/content.ts`. Letak gerbang ke alam berikutnya diatur dengan `s.bifrost_gate(x, y)`, dan urutan alamnya ada di `ORDER` pada `src/ui/ui.ts`. Alam yang temuannya sudah lengkap dilewati.

| Berkas | Isi |
| --- | --- |
| `blender/common.py` | Medan, batu, pohon, bangunan, pemanggangan cahaya, ekspor |
| `blender/props.py` | Properti: kios, gerobak, meja pesta, jembatan, tangga, lentera, api unggun |
| `blender/realms/folk.py` | Tokoh utama, penghuni, dan hewan, lengkap dengan tulangnya |
| `blender/realms/wild.py` | Gunung, tekstur batu, salju, kayu, tanah, kain, dan ranting pohon |
| `blender/realms/ledge.py` | Batu tempat tokoh berdiri di halaman depan |

Menambah penghuni cukup satu baris di berkas alam, misalnya `s.folk("farmer", x, y, arah, "rake", "m_farmer")`. Kata terakhir adalah kunci ucapannya di `says`.

Saat alam dibangun, Blender juga menghitung bagian mana yang bisa dipijak dari titik mendarat. Kalau ada temuan yang tidak terjangkau dengan berjalan kaki, muncul tulisan `OUT OF REACH` di terminal.

## Struktur kode

| Lokasi | Isi |
| --- | --- |
| `src/main.ts` | Alur halaman, alamat `#midgard` dan sejenisnya, temuan |
| `src/engine/world.ts` | Kamera, berjalan, pohon dunia, perpindahan alam |
| `src/engine/person.ts` | Gerak badan: jalan, lari, lompat, dan kegiatan penghuni |
| `src/engine/huginn.ts` | Gagak yang menemani dan menunjukkan jalan |
| `src/engine/gate.ts` | Cahaya gerbang Bifröst ke alam berikutnya |
| `src/engine/ground.ts` | Pijakan, rintangan, dan pencarian rute |
| `src/engine/flora.ts` | Rumput |
| `src/engine/themes.ts` | Suasana tiap alam: langit, aurora, cahaya, kabut, salju, api, warna akhir |
| `src/engine/air.ts` | Kabut, langit, awan, dan aurora yang dipakai semua bahan |
| `src/engine/materials.ts` | Batu, kayu, salju, air, lava, es, dan bahan lain |
| `src/engine/wild.ts` | Gunung, cemara, tajuk pohon, laut, dan cahaya api |
| `src/engine/grade.ts` | Sentuhan akhir gambar: kontras, warna, vinyet |
| `src/ui/` | Panel, daftar karya, aksara runa |

## Sebelum online

Ganti `og:image` di `index.html` menjadi alamat lengkap, misalnya `https://domainmu.com/cards/midgard.jpg`. Tanpa itu, gambar pratinjau tidak muncul saat tautannya dibagikan.
