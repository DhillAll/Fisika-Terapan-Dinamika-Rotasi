# Grafik laporan "Pengaruh Torsi Pengencangan terhadap Tegangan Puntir pada Baut M8"
# Jalankan dari folder utama proyek setelah simulasi:   gnuplot gnuplot/grafik.gp
# Keluaran: figures/g1.tex ... g5.tex (TikZ), dipanggil dengan \input di main.tex.

set terminal tikz size 12cm,7.2cm fontscale 0.8 color
set datafile separator ','
set key autotitle columnhead
set decimalsign ','
set grid lt 0 lc rgb '#bbbbbb'
set key top left box opaque Left reverse width 2 spacing 1.2
set style line 1 lc rgb '#1f5fa8' lw 3 dt 1
set style line 2 lc rgb '#d1481f' lw 3 dt 2
set style line 3 lc rgb '#2c8a4a' lw 3 dt 4
set style line 8 lc rgb '#555555' lw 2 dt 3
set style line 9 lc rgb '#b00020' lw 2 dt 3

# Nilai batas (harus sama dengan simulasi_puntir.py)
TAU_Y   = 0.577*640.0          # MPa, kekuatan luluh geser
TAU_IZN = TAU_Y/1.5            # MPa, tegangan izin (n = 1,5)

# ---------------------------------------------------------------------------
# G1. Tegangan puntir terhadap torsi pengencangan untuk tiga nilai eta
set output 'figures/g1.tex'
set xlabel 'Torsi pengencangan $T$ (N\,m)'
set ylabel 'Tegangan puntir $\tau$ (MPa)'
set xrange [0:50]; set yrange [0:600]
set label 1 sprintf('$\tau_y=%.0f$ MPa', TAU_Y) at 1.5,TAU_Y+18 front
set label 2 sprintf('$\tau_{\mathrm{izin}}=%.0f$ MPa', TAU_IZN) at 1.5,TAU_IZN+18 front
plot 'data/tau_vs_torsi.csv' u 1:2 w l ls 3 t '$\eta=0{,}4$', \
     ''                      u 1:3 w l ls 1 t '$\eta=0{,}5$', \
     ''                      u 1:4 w l ls 2 t '$\eta=0{,}6$', \
     TAU_Y   w l ls 9 notitle, \
     TAU_IZN w l ls 8 notitle
unset label 1; unset label 2

# ---------------------------------------------------------------------------
# G2. Tegangan puntir terhadap gaya tangan untuk tiga panjang lengan kunci
set output 'figures/g2.tex'
set xlabel 'Gaya tangan $F$ (N), tarikan tegak lurus gagang'
set ylabel 'Tegangan puntir $\tau$ (MPa)'
set xrange [0:250]; set yrange [0:500]
set label 2 sprintf('$\tau_{\mathrm{izin}}=%.0f$ MPa', TAU_IZN) at 175,TAU_IZN+15 front
plot 'data/tau_vs_gaya.csv' u 1:3 w l ls 3 t '$r=0{,}15$ m', \
     ''                     u 1:5 w l ls 1 t '$r=0{,}20$ m', \
     ''                     u 1:7 w l ls 2 t '$r=0{,}25$ m', \
     TAU_IZN w l ls 8 notitle
unset label 2

# ---------------------------------------------------------------------------
# G3. Torsi dan tegangan puntir terhadap sudut tarikan (r = 0,20 m; F = 125 N)
set output 'figures/g3.tex'
set xlabel 'Sudut tarikan terhadap gagang $\theta$ (derajat)'
set ylabel 'Tegangan puntir $\tau$ (MPa)'
set y2label 'Torsi kunci $T$ (N\,m)'
set xrange [0:180]; set yrange [0:300]; set y2range [0:300.0/235.445*25]
set xtics 0,30,180
set ytics nomirror; set y2tics 0,5,30
set key bottom center Left reverse width 2
set label 2 sprintf('$\tau_{\mathrm{izin}}=%.0f$ MPa', TAU_IZN) at 5,TAU_IZN+10 front
plot 'data/tau_vs_sudut.csv' u 1:3 w l ls 1 t '$\tau$ (sumbu kiri)', \
     ''                      u 1:2 axes x1y2 w l ls 2 t '$T$ (sumbu kanan)', \
     TAU_IZN w l ls 8 notitle
unset label 2; unset y2label; unset y2tics; set ytics mirror; set xtics autofreq
set key top left

# ---------------------------------------------------------------------------
# G4. Sebaran tegangan geser pada penampang inti (kasus acuan)
set output 'figures/g4.tex'
set xlabel 'Jarak dari sumbu baut $\rho$ (mm)'
set ylabel 'Tegangan geser $\tau(\rho)$ (MPa)'
set xrange [-3.5:3.5]; set yrange [-260:260]
set xzeroaxis lt 1 lc rgb '#000000'
plot 'data/sebaran_tegangan.csv' u 1:2 w lp ls 1 pt 7 ps 0.6 t 'kasus acuan, $T=25$ N\,m, $\eta=0{,}5$'
unset xzeroaxis

# ---------------------------------------------------------------------------
# G5. Konvergensi integrasi numerik (jumlah cincin)
set output 'figures/g5.tex'
set logscale xy
set format y '$10^{%T}$'
set xlabel 'Jumlah cincin $N$'
set ylabel 'Galat relatif torsi'
set xrange [1.5:1500]; set yrange [1e-7:1]
set key top right Left reverse width 2
plot 'data/konvergensi.csv' u 1:3 w lp ls 1 pt 7 ps 0.9 t 'hasil numerik', \
     0.5/x**2 w l ls 8 t 'acuan $\propto N^{-2}$'
unset logscale; set format y '%g'

unset output
