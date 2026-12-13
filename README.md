Brainix 🦖
Brainix adalah game edukasi desktop berbasis Python dan
Pygame. Pemain menjawab pertanyaan untuk menyerang boss pada setiap
level. Jawaban salah atau waktu habis membuat boss menyerang balik.
Fitur
- Tiga level dengan tantangan bertahap.
- Sistem pertarungan berbasis jawaban kuis.
- HP karakter pemain dan boss.
- Timer untuk setiap pertanyaan.
- Status level: TERKUNCI, TERBUKA, dan SELESAI.
- Bank soal dan progres disimpan dalam JSON.
- Halaman hasil dan pembahasan jawaban.
- Aset visual terpisah agar logo, background, karakter, boss, dan
  tombol dapat diganti.
Rancangan Level
  Level       Jumlah soal   Waktu per soal
  Level 1               5         35 detik
Level 2              10         25 detik
Level 3              15         15 detik

Level 1 tersedia sejak awal. Level 2 terbuka setelah Level 1
diselesaikan, dan Level 3 terbuka setelah Level 2 diselesaikan.
Aturan Permainan
1. Pilih level yang berstatus TERBUKA.
2. Jawab pertanyaan sebelum timer habis.
3. Jawaban benar mengurangi HP boss.
4. Jawaban salah atau waktu habis mengurangi HP pemain.
5. Pemain menang jika HP boss mencapai nol.
6. Jika semua soal habis tetapi HP boss masih tersisa, pemain kalah dan
   harus mengulang level.
7. Setelah permainan berakhir, hasil dan pembahasan soal ditampilkan.
Teknologi
- Python: bahasa pemrograman utama.
- Pygame: tampilan permainan, grafis, input, dan game loop.
- JSON: penyimpanan bank soal dan progres pemain.
Struktur Proyek
Struktur berikut mengikuti rancangan proyek Brainix. Sesuaikan nama file
dengan versi kode yang digunakan.
Brainix/
├── main.py
├── settings.py
├── screens/
│   ├── menu.py
│   ├── level_select.py
│   ├── game.py
│   ├── result.py
│   └── discussion.py
├── characters/
│   ├── dino.py
│   └── boss.py
├── systems/
│   ├── battle.py
│   ├── timer.py
│   ├── question.py
│   └── progress.py
├── data/
│   ├── questions.json
│   └── progress.json
└── assets/
    ├── logo/
    ├── background/
    ├── characters/
    ├── buttons/
    └── sounds/
  File/Folder                         Fungsi
  main.py                           Menjalankan aplikasi dan mengatur
perpindahan layar.

  settings.py                       Menyimpan pengaturan umum.

  screens/                          Tampilan menu, pemilihan level,
permainan, hasil, dan pembahasan.

  characters/                       Karakter pemain dan boss.

  systems/                          Logika pertarungan, timer, soal,
dan progres.

  data/                             Bank soal dan progres dalam format
JSON.
assets/                           Gambar dan suara aplikasi.
Persyaratan
- Python 3 yang kompatibel dengan versi Pygame proyek.
- PIP.
- Seluruh file proyek, termasuk folder data/ dan assets/.
Instalasi dan Menjalankan
1. Buka terminal atau PowerShell pada folder utama proyek.
2. Instal Pygame:
   python -m pip install pygame
3. Jalankan aplikasi:
   python main.py
Pada Windows, jika perintah python tidak dikenali, coba gunakan py:
py -m pip install pygame
py main.py
Pengelolaan Data
- data/questions.json menyimpan pertanyaan, pilihan jawaban, kunci
  jawaban, dan pembahasan sesuai struktur yang dibaca program.
- data/progress.json menyimpan progres level pemain.
Pertahankan nama dan struktur key JSON sesuai dengan kode program.
Cadangkan file sebelum mengubah data. Jangan menghapus atau mengubah
struktur JSON secara sembarangan karena dapat menyebabkan data gagal
dibaca.
Aset Visual
Letakkan aset pada folder yang sesuai dan pastikan nama file serta
formatnya cocok dengan path yang digunakan dalam kode. Kategori aset
Brainix meliputi:
- Logo Brainix.
- Background menu dan background permainan.
- Karakter pemain dan boss setiap level.
- Tombol dan elemen antarmuka.
- Efek suara atau musik.
Catatan Pengembangan
- Tambahkan soal dengan mengikuti struktur JSON yang digunakan
  program.
- Pastikan jumlah soal mencukupi kebutuhan setiap level.
- Pastikan semua gambar dan suara yang dipanggil kode tersedia.
- Uji timer, perhitungan HP, status level, dan penyimpanan progres
  setelah perubahan.
Pengembang
Nama: Muhammad Bachrelvi
      Emmanuel Saronia Waruwu
      Kenyo Octavianus
Program Studi: S1 Sains Data
Institusi: Universitas Negeri Surabaya
Mata Kuliah: Pemrograman Dasar
Brainix dikembangkan sebagai proyek pembelajaran untuk menerapkan dasar
pemrograman Python melalui game edukasi interaktif.
