#!/usr/bin/env python3
"""Mengubah keluaran CSV simulasi menjadi tabel LaTeX di folder tabel/.

Jalankan setelah simulasi_puntir.py:
    python3 simulasi/buat_tabel.py
Angka desimal ditulis dengan koma sesuai kaidah Bahasa Indonesia.
"""
import csv
import os

DASAR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DATA = os.path.join(DASAR, "data")
TABEL = os.path.join(DASAR, "tabel")


def baca(nama):
    with open(os.path.join(DATA, nama)) as f:
        return list(csv.DictReader(f))


def angka(x, desimal):
    """Format angka dengan koma desimal (pembulatan setengah ke atas)."""
    x = float(x)
    s = f"{x + (1e-9 if x >= 0 else -1e-9):.{desimal}f}"
    return s.replace(".", "{,}")


def tulis(nama, baris):
    # baris terakhir tanpa \\ agar dapat diikuti \\ di main.tex
    with open(os.path.join(TABEL, nama), "w") as f:
        f.write(" \\\\\n".join(baris) + "\n")


def main():
    os.makedirs(TABEL, exist_ok=True)

    # Tabel batas torsi untuk tiap eta
    rows = baca("torsi_batas.csv")
    tulis("torsi_batas.tex", [
        f"{angka(r['eta'], 1)} & {angka(r['T_luluh_Nm'], 1)} & {angka(r['T_izin_Nm'], 1)} & "
        f"{angka(r['F_izin_r0.15_N'], 0)} & {angka(r['F_izin_r0.20_N'], 0)} & "
        f"{angka(r['F_izin_r0.25_N'], 0)}" for r in rows])

    # Tabel konvergensi (dipilih sebagian baris)
    rows = baca("konvergensi.csv")
    pilih = [r for r in rows if r["N_cincin"] in {"2", "4", "8", "16", "64", "256", "1024"}]
    def ilmiah(x):
        m, e = f"{float(x) * (1 + 1e-9):.2e}".split("e")
        return f"${m.replace('.', '{,}')}\\times10^{{{int(e)}}}$"
    tulis("konvergensi.tex", [
        f"{r['N_cincin']} & {angka(r['T_numerik_Nmm'], 1)} & {ilmiah(r['galat_relatif'])}"
        for r in pilih])

    # Tabel propagasi ketidakpastian
    rows = baca("ketidakpastian.csv")
    label = {"kunci torsi": "Kunci torsi ($T$)", "fraksi torsi eta": "Fraksi torsi ($\\eta$)",
             "diameter inti d3": "Diameter inti ($d_3$)", "gabungan": "\\textbf{Gabungan}"}
    tulis("ketidakpastian.tex", [
        f"{label[r['sumber']]} & {angka(r['u_rel_persen'], 1)} & "
        f"{angka(r['pangsa_varians_persen'], 1)}" for r in rows])

    # Tabel tegangan pada beberapa torsi
    rows = baca("tau_vs_torsi.csv")
    pilih = [r for r in rows if float(r["T_Nm"]) in {5, 10, 15, 20, 25, 30, 35, 40}]
    tulis("tau_torsi.tex", [
        f"{angka(r['T_Nm'], 0)} & {angka(r['tau_eta0.4_MPa'], 1)} & "
        f"{angka(r['tau_eta0.5_MPa'], 1)} & {angka(r['tau_eta0.6_MPa'], 1)}" for r in pilih])

    print("Tabel LaTeX ditulis ke", os.path.normpath(TABEL))


if __name__ == "__main__":
    main()
