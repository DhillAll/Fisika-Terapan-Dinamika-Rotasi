#!/usr/bin/env python3
"""Simulasi pengaruh torsi pengencangan terhadap tegangan puntir baut M8 x 1,25.

Tugas Besar Fisika Terapan - Dinamika Rotasi
Fadhil Alauddin, Muhammad Almas Teja Permana

Rantai model (lihat laporan, Subbab Dasar Pemodelan Matematis):
  (1) torsi kunci            T     = r F sin(theta)            [Modul, Pers. 1.6]
  (2) torsi pada batang baut T_b   = eta T                     [asumsi pembagian torsi]
  (3) tegangan puntir maks.  tau   = 16 T_b / (pi d3^3)        [penampang lingkaran pejal]
  (4) faktor keamanan        n     = tau_y / tau,  tau_y = 0,577 R_e
  (5) torsi batas            T_bts = tau_y pi d3^3 / (16 eta n_min)

Satuan di dalam perhitungan: N, mm, MPa (= N/mm^2), torsi dalam N mm.
Torsi dilaporkan dalam N m (1 N m = 1000 N mm).

Cara menjalankan (dari folder utama proyek):
    python3 simulasi/simulasi_puntir.py
Semua keluaran ditulis ke folder data/. Ubah nilai pada blok PARAMETER saja.
"""
import csv
import math
import os

import numpy as np

# ============================== PARAMETER ==============================
# Geometri baut M8 x 1,25 (ISO 724)
D_NOMINAL = 8.0                      # mm, diameter nominal d
PITCH = 1.25                         # mm, kisar P
D3 = D_NOMINAL - 1.226869 * PITCH    # mm, diameter inti ulir luar d3 = 6,466 mm

# Material baut kelas 8.8, d <= 16 mm (ISO 898-1)
RE = 640.0                           # MPa, kekuatan luluh nominal R_e (R_p0,2)
FAKTOR_GESER = 0.577                 # tau_y = 0,577 R_e (kekuatan luluh geser)
N_MIN = 1.5                          # faktor keamanan minimum yang dipakai

# Pembagian torsi: fraksi torsi kunci yang memuntir batang baut
ETA_DASAR = 0.5
ETA_VARIASI = [0.4, 0.5, 0.6]

# Variasi kunci torsi (Modul, Contoh Soal 1.4)
R_VARIASI = [0.15, 0.20, 0.25]       # m, panjang lengan kunci
F_MAKS = 250.0                       # N, gaya tangan maksimum yang ditinjau
THETA_VARIASI = [90.0, 60.0, 30.0]   # derajat, sudut tarikan terhadap gagang
R_DASAR, F_DASAR = 0.20, 125.0       # m, N untuk kasus acuan

# Rentang torsi yang disimulasikan
T_MAKS = 50.0                        # N m
T_LANGKAH = 0.5                      # N m

# Ketidakpastian untuk propagasi (kasus acuan)
U_T_REL = 0.04                       # asumsi ketidakpastian relatif kunci torsi
U_ETA = 0.10                         # ketidakpastian mutlak eta (rentang 0,4-0,6)
U_D3 = 0.02                          # mm, ketidakpastian diameter inti

FOLDER_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
# =======================================================================

TAU_Y = FAKTOR_GESER * RE            # MPa


# ------------------------------- model --------------------------------
def torsi_kunci(r_m, F_N, theta_deg=90.0):
    """Torsi oleh kunci: T = r F sin(theta), hasil dalam N m."""
    return r_m * F_N * math.sin(math.radians(theta_deg))


def modulus_polar(d_mm=D3):
    """Modulus penampang polar W_p = pi d^3 / 16 (mm^3)."""
    return math.pi * d_mm ** 3 / 16.0


def tegangan_puntir(T_Nm, eta=ETA_DASAR, d_mm=D3):
    """Tegangan puntir maksimum di permukaan batang (MPa)."""
    return eta * T_Nm * 1000.0 / modulus_polar(d_mm)


def faktor_keamanan(tau_MPa):
    return TAU_Y / tau_MPa if tau_MPa > 0 else float("inf")


def torsi_batas(eta, n=1.0, d_mm=D3):
    """Torsi kunci (N m) yang membuat tau = tau_y / n."""
    return TAU_Y / n * modulus_polar(d_mm) / (eta * 1000.0)


# --------------------------- verifikasi -------------------------------
def torsi_dari_cincin(tau_maks, d_mm, N):
    """Torsi dihitung ulang sebagai jumlah torsi N cincin tipis.

    Penampang dibagi menjadi N cincin berjari-jari rho dan tebal d_rho.
    Gaya geser cincin dF = tau(rho) * 2 pi rho d_rho bekerja pada lengan rho,
    sehingga torsinya dT = rho dF (Modul, Pers. 1.6-1.7 dengan sin = 1).
    Tegangan bertambah linear terhadap jari-jari: tau(rho) = tau_maks rho / R.
    """
    R = d_mm / 2.0
    d_rho = R / N
    rho = (np.arange(N) + 0.5) * d_rho          # titik tengah tiap cincin
    tau = tau_maks * rho / R
    return float(np.sum(rho * tau * 2.0 * math.pi * rho * d_rho))   # N mm


def simpan_csv(nama, header, baris):
    with open(os.path.join(FOLDER_DATA, nama), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(baris)


# ------------------------------ simulasi ------------------------------
def main():
    os.makedirs(FOLDER_DATA, exist_ok=True)
    Wp = modulus_polar()
    print(f"d3 = {D3:.4f} mm, W_p = {Wp:.3f} mm^3, tau_y = {TAU_Y:.1f} MPa, "
          f"tau_izin = {TAU_Y / N_MIN:.1f} MPa")

    # (1) tau terhadap T untuk tiga nilai eta
    T = np.arange(0.0, T_MAKS + 1e-9, T_LANGKAH)
    baris = []
    for t in T:
        baris.append([f"{t:.1f}"] + [f"{tegangan_puntir(t, e):.3f}" for e in ETA_VARIASI])
    simpan_csv("tau_vs_torsi.csv", ["T_Nm"] + [f"tau_eta{e:.1f}_MPa" for e in ETA_VARIASI], baris)

    # (2) tau terhadap gaya tangan untuk tiga panjang lengan (theta = 90 deg)
    F = np.arange(0.0, F_MAKS + 1e-9, 5.0)
    baris = []
    for f in F:
        isi = [f"{f:.0f}"]
        for r in R_VARIASI:
            t = torsi_kunci(r, f)
            isi += [f"{t:.3f}", f"{tegangan_puntir(t):.2f}"]
        baris.append(isi)
    hdr = ["F_N"]
    for r in R_VARIASI:
        hdr += [f"T_r{r:.2f}_Nm", f"tau_r{r:.2f}_MPa"]
    simpan_csv("tau_vs_gaya.csv", hdr, baris)

    # (3) tau terhadap sudut tarikan (r, F acuan)
    baris = []
    for th in np.arange(0.0, 180.0 + 1e-9, 2.0):
        t = torsi_kunci(R_DASAR, F_DASAR, th)
        baris.append([f"{th:.0f}", f"{t:.3f}", f"{tegangan_puntir(t):.2f}"])
    simpan_csv("tau_vs_sudut.csv", ["theta_deg", "T_Nm", "tau_MPa"], baris)

    # (4) gaya tangan minimum untuk mencapai torsi batas (n = 1,5)
    baris = []
    for e in ETA_VARIASI:
        tb1, tb = torsi_batas(e), torsi_batas(e, N_MIN)
        isi = [f"{e:.1f}", f"{tb1:.2f}", f"{tb:.2f}"]
        for r in R_VARIASI:
            isi.append(f"{tb / r:.1f}")
        baris.append(isi)
    simpan_csv("torsi_batas.csv",
               ["eta", "T_luluh_Nm", "T_izin_Nm"] + [f"F_izin_r{r:.2f}_N" for r in R_VARIASI], baris)

    # (5) sebaran tegangan pada penampang (kasus acuan)
    T0 = torsi_kunci(R_DASAR, F_DASAR)
    tau0 = tegangan_puntir(T0)
    R = D3 / 2.0
    # rho negatif = sisi seberang sumbu; tanda negatif menyatakan arah geser berlawanan
    baris = [[f"{rho:.3f}", f"{tau0 * rho / R:.2f}"] for rho in np.linspace(-R, R, 41)]
    simpan_csv("sebaran_tegangan.csv", ["rho_mm", "tau_MPa"], baris)

    # (6) verifikasi numerik: konvergensi jumlah cincin
    baris = []
    for N in [2, 4, 8, 16, 32, 64, 128, 256, 512, 1024]:
        Tn = torsi_dari_cincin(tau0, D3, N)
        galat = abs(Tn - ETA_DASAR * T0 * 1000.0) / (ETA_DASAR * T0 * 1000.0)
        baris.append([N, f"{Tn:.4f}", f"{galat:.3e}"])
    simpan_csv("konvergensi.csv", ["N_cincin", "T_numerik_Nmm", "galat_relatif"], baris)

    # (7) contoh perhitungan manual (kasus acuan dan tarikan miring 60 deg)
    baris = []
    for th in [90.0, 60.0]:
        t = torsi_kunci(R_DASAR, F_DASAR, th)
        tau = tegangan_puntir(t)
        baris.append([f"{th:.0f}", f"{t:.3f}", f"{ETA_DASAR * t:.3f}", f"{tau:.3f}",
                      f"{faktor_keamanan(tau):.3f}"])
    simpan_csv("contoh_manual.csv", ["theta_deg", "T_Nm", "T_b_Nm", "tau_MPa", "n"], baris)

    # (8) propagasi ketidakpastian pada kasus acuan
    #     tau = eta T 16/(pi d3^3)  ->  (u/tau)^2 = (uT/T)^2 + (u_eta/eta)^2 + (3 u_d/d)^2
    sumber = {"kunci torsi": U_T_REL,
              "fraksi torsi eta": U_ETA / ETA_DASAR,
              "diameter inti d3": 3 * U_D3 / D3}
    gab = math.sqrt(sum(v ** 2 for v in sumber.values()))
    baris = [[k, f"{100 * v:.2f}", f"{100 * v ** 2 / gab ** 2:.1f}"] for k, v in sumber.items()]
    baris.append(["gabungan", f"{100 * gab:.2f}", "100.0"])
    simpan_csv("ketidakpastian.csv", ["sumber", "u_rel_persen", "pangsa_varians_persen"], baris)

    # ringkasan di layar
    print(f"Kasus acuan: r = {R_DASAR} m, F = {F_DASAR} N -> T = {T0:.2f} N m, "
          f"tau = {tau0:.1f} MPa, n = {faktor_keamanan(tau0):.2f}")
    for e in ETA_VARIASI:
        print(f"  eta = {e:.1f}: T_luluh = {torsi_batas(e):5.1f} N m, "
              f"T_izin(n={N_MIN}) = {torsi_batas(e, N_MIN):5.1f} N m")
    print(f"Konvergensi: galat N=2 -> {abs(torsi_dari_cincin(tau0, D3, 2) / (ETA_DASAR * T0 * 1000) - 1):.2e}, "
          f"N=1024 -> {abs(torsi_dari_cincin(tau0, D3, 1024) / (ETA_DASAR * T0 * 1000) - 1):.2e}")
    print(f"Ketidakpastian gabungan tau (kasus acuan): {100 * gab:.1f} %")
    print(f"Berkas CSV ditulis ke {os.path.normpath(FOLDER_DATA)}")


if __name__ == "__main__":
    main()
