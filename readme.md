# Ice Sliding Puzzle Solver
**Tugas Kecil 3 IF2211 Strategi Algoritma — Semester II 2025/2026**

Sebuah program untuk memecahkan Ice Sliding Puzzle menggunakan algoritma pathfinding, dengan GUI berbasis Pygame dan antarmuka CLI.

---

## Deskripsi Program

Ice Sliding Puzzle adalah permainan logika di mana pemain (Z) harus menggerakkan karakter menuju titik tujuan (O) di atas permukaan es yang licin. Karakter tidak berhenti bergerak sampai menabrak dinding (X) atau batas papan.

Program ini mengimplementasikan:
- **UCS** (Uniform Cost Search)
- **GBFS** (Greedy Best-First Search)
- **A\*** (A-Star)
- **BFS** *(bonus)* — minimum jumlah langkah
- **IDA\*** *(bonus)* — iterative deepening A*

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
python main.py
```
atau jalankan langsung file puzzle:
```bash
python main.py test/test1.txt
```

### CLI (Terminal)
```bash
python main.py --cli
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
| `Z`    | Posisi aktor/pemain |
| `O`    | Titik tujuan |
| `X`    | Dinding/rintangan |
| `L`    | Lava (game over jika dilewati) |
| `*`    | Tile biasa |
| `0-9`  | Checkpoint (harus dilalui berurutan) |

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
├── bin/             — (kosong untuk Python)
└── README.md
```

---

## Author

| Nama | NIM |
|------|-----|
| Natanael I. Manurung  | 13524021  |
| Kurt Mikhael Purba    | 13524     |