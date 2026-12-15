# Pengaruh Torsi Pengencangan terhadap Tegangan Puntir pada Baut Berulir M8

Tugas Besar Fisika Terapan (Dinamika Rotasi). Penulis: Fadhil Alauddin dan Muhammad Almas Teja Permana.

Isi proyek ini dibagi ke dalam beberapa folder:

| Folder / berkas | Isi |
|---|---|
| `main.tex` | Naskah laporan (LaTeX, dikompilasi dengan pdfLaTeX) |
| `simulasi/simulasi_puntir.py` | Model dan simulasi numerik (Python 3 + NumPy) |
| `simulasi/buat_tabel.py` | Mengubah keluaran CSV menjadi tabel LaTeX |
| `gnuplot/grafik.gp` | Skrip Gnuplot untuk lima grafik |
| `data/` | Keluaran simulasi (CSV) |
| `tabel/` | Tabel LaTeX hasil `buat_tabel.py` |
| `figures/` | Grafik hasil Gnuplot (format TikZ) dan paket `gnuplot-lua-tikz` |

## Menjalankan ulang seluruh hasil

Jalankan perintah berikut dari folder utama proyek. Kebutuhannya adalah Python 3 dengan NumPy dan Gnuplot 5 yang memiliki terminal `tikz`.

```bash
python3 simulasi/simulasi_puntir.py   # menulis data/*.csv dan mencetak ringkasan
python3 simulasi/buat_tabel.py        # menulis tabel/*.tex
gnuplot gnuplot/grafik.gp             # menulis figures/g1.tex ... g5.tex
pdflatex main.tex                     # atau tekan Recompile di Overleaf
```

Overleaf tidak menjalankan Python dan Gnuplot. Jika parameter diubah, jalankan ketiga perintah pertama di komputer sendiri, lalu unggah ulang isi folder `data/`, `tabel/` dan `figures/`.

## Mengubah parameter

Semua parameter ada di blok `PARAMETER` di bagian atas `simulasi/simulasi_puntir.py`:

- diameter dan kisar baut;
- kekuatan luluh `RE` dan faktor keamanan `N_MIN`;
- fraksi torsi `ETA_VARIASI`;
- panjang lengan kunci `R_VARIASI` dan sudut tarikan `THETA_VARIASI`;
- rentang torsi;
- nilai ketidakpastian.

## Pemeriksaan yang dijalankan program

1. **Perhitungan manual.** `data/contoh_manual.csv` harus sama dengan perhitungan tangan di laporan, yaitu τ = 235,4 MPa untuk T = 25 N m dan η = 0,5.
2. **Integrasi numerik.** Torsi dihitung ulang dengan menjumlahkan torsi cincin-cincin tipis pada penampang. Galat relatifnya harus turun kira-kira empat kali setiap jumlah cincin digandakan; hasilnya ada di `data/konvergensi.csv`.

## Keluaran program saat dijalankan

```
d3 = 6.4664 mm, W_p = 53.091 mm^3, tau_y = 369.3 MPa, tau_izin = 246.2 MPa
Kasus acuan: r = 0.2 m, F = 125.0 N -> T = 25.00 N m, tau = 235.4 MPa, n = 1.57
  eta = 0.4: T_luluh =  49.0 N m, T_izin(n=1.5) =  32.7 N m
  eta = 0.5: T_luluh =  39.2 N m, T_izin(n=1.5) =  26.1 N m
  eta = 0.6: T_luluh =  32.7 N m, T_izin(n=1.5) =  21.8 N m
Konvergensi: galat N=2 -> 1.25e-01, N=1024 -> 4.77e-07
Ketidakpastian gabungan tau (kasus acuan): 20.4 %
```
