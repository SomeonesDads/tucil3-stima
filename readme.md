# Ice Sliding Puzzle Solver
**Tugas Kecil 3 IF2211 Strategi Algoritma — Semester II 2025/2026**

Sebuah program untuk memecahkan Ice Sliding Puzzle menggunakan algoritma pathfinding, dengan GUI berbasis Pygame dan antarmuka CLI.

---

## Deskripsi Program

Ice Sliding Puzzle adalah permainan logika di mana pemain harus menggerakkan karakter dari titik awal menuju titik keluar di atas permukaan es yang licin. Pin (dalam visualisasi warna biru) hanya dapat bergerak secara horizontal atau vertikal, namun karena permukaan licin, karakter tidak akan berhenti bergerak sampai menabrak dinding atau rintangan (dalam visualisasi warna putih).

Program ini mengimplementasikan algoritma Pathfinding berikut untuk mencari solusi:
- **UCS** (Uniform Cost Search)
- **GBFS** (Greedy Best-First Search)
- **A\*** (A-Star)
- **BFS** *(bonus)*
- **IDA\*** *(bonus)*
- **DFS** *(bonus)*
- **IDDFS** *(bonus)*

Heuristik yang tersedia:
- **H1** — Manhattan Distance
- **H2** — Chebyshev Distance
- **H3** — Combined (Manhattan + checkpoint penalty)

---

## Requirements

- Python **3.10+**
- `pygame` (untuk GUI)

### Instalasi

```bash
pip install pygame
```

---

## Cara Menjalankan

### GUI (Antarmuka Grafis) — Default
```bash
python src/main.py
```
atau jalankan langsung file puzzle:
```bash
python src/main.py test/test1.txt
```

### CLI (Terminal)
```bash
python src/main.py --cli
```
atau langsung:
```bash
cd src
python cli.py
```

---

## Cara Menggunakan

### GUI
1. Klik **Load File** untuk memilih file puzzle `.txt`
2. Pilih **Algorithm** (A*, UCS, GBFS, BFS, IDA*)
3. Pilih **Heuristic** (H1/H2/H3) jika diperlukan
4. Klik **Solve** untuk menjalankan solver
5. Gunakan tombol playback atau tombol keyboard:
   - `←` / `→` — mundur/maju satu langkah
   - `Space` — play/pause otomatis
   - `Home` — kembali ke awal
   - `End` — langsung ke akhir
   - Tombol **Jump to Step** — lompat langsung ke iterasi / langkah spesifik (X)
6. Klik **Save Solution** untuk menyimpan solusi ke file `.txt`

### CLI
Ikuti prompt di terminal untuk:
1. Masukkan path file input
2. Pilih algoritma
3. Pilih heuristik
4. Lihat solusi dan visualisasi langkah
5. Lakukan playback interaktif (arrow keys jika tersedia curses)
6. Simpan solusi ke file

---

## Format File Input

```
N M
(N baris papan)
(N baris cost)
```

Keterangan simbol:
| Simbol | Keterangan |
|--------|-----------|
| `Z`    | Posisi aktor/pemain (awal mula pergerakan) |
| `O`    | Titik tujuan (harus berhenti tepat di titik ini setelah semua checkpoint dilalui) |
| `X`    | Dinding/rintangan (Aktor akan berhenti tepat sebelum batu. Tile ini tidak dilewati) |
| `L`    | Lava (Melewati lava akan langsung game over meskipun tidak berhenti di atasnya) |
| `*`    | Tile biasa (path yang bisa dilewati) |
| `0-9`  | Checkpoint (harus dilalui secara berurutan, misal 0 dulu, baru 1, dst. Melanggar urutan = game over. Setelah dilewati, tile ini akan berlaku seperti tile `*` biasa) |

**Aturan Tambahan:**
- Apabila aktor bergerak menuju tepi papan yang tidak dibatasi dinding (`X`) maka akan jatuh (out-of-bounds) dan *game over*.
- Cost movement dihitung berdasarkan total cost setiap tile yang dilalui selama pergerakan, *kecuali* tile posisi awal meluncur. Tile tempat aktor berhenti tetap dihitung cost-nya. Cost dari tile `X` dan `L` yang ada pada input diabaikan karena tile tersebut tidak pernah sah dilewati.

### Contoh:
```
7 7
XXXXXXX
X0****X
X**X**X
X****OX
X1***LX
XZ**X*X
XXXXXXX
999 999 999 999 999 999 999
999 3 5 2 8 1 999
999 7 4 999 6 9 999
999 2 8 3 5 4 999
999 6 1 7 2 999 999
999 9 3 4 999 8 999
999 999 999 999 999 999 999
```

---

## Struktur Repository

```
Tucil3_NIM1_NIM2/
├── main.py          — Entry point utama
├── src/
│   ├── puzzle.py    — Logic permainan, parsing, Board & State
│   ├── algorithms.py— UCS, GBFS, A*, BFS, IDA* + heuristik
│   ├── cli.py       — Antarmuka CLI dengan ANSI color
│   └── gui.py       — Antarmuka GUI dengan Pygame
├── test/
│   ├── test1.txt    — Contoh dari spesifikasi
│   ├── test2.txt    — Puzzle 5x5 sederhana
│   └── test3.txt    — Puzzle 9x9 dengan checkpoint
├── doc/             — Laporan PDF
└── README.md
```

---

## Author

| Nama | NIM |
|------|-----|
| Natanael I. Manurung  | 13524021  |
| Kurt Mikhael Purba    | 13524065  |
