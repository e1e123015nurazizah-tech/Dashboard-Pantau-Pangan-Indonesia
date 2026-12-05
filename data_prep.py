"""
data_prep.py — Pengolahan data harga pangan bulanan.

Tahapan:
 1. Muat & validasi (tipe data, duplikat, harga <= 0, nilai kosong)
 2. Pengayaan (nama provinsi, pulau, nama komoditas, tanggal)
 3. Cakupan data per bulan -> bulan dengan provinsi terlalu sedikit ditandai
 4. Agregat nasional (median, P10, P90, min, maks) per komoditas per bulan
 5. Turunan: perubahan bulanan (MoM), tahunan (YoY), indeks terhadap median nasional
"""
from pathlib import Path

import pandas as pd

BASE = Path(__file__).parent / "data"
MIN_COV = 20  # minimal jumlah provinsi agar sebuah bulan dipakai untuk analisis lintas provinsi

# Kode provinsi mengikuti kode Kemendagri (sama dengan file GeoJSON peta)
PROV = {
    11: "Aceh", 12: "Sumatera Utara", 13: "Sumatera Barat", 14: "Riau", 15: "Jambi",
    16: "Sumatera Selatan", 17: "Bengkulu", 18: "Lampung", 19: "Kep. Bangka Belitung",
    21: "Kep. Riau", 31: "DKI Jakarta", 32: "Jawa Barat", 33: "Jawa Tengah",
    34: "DI Yogyakarta", 35: "Jawa Timur", 36: "Banten", 51: "Bali",
    52: "Nusa Tenggara Barat", 53: "Nusa Tenggara Timur", 61: "Kalimantan Barat",
    62: "Kalimantan Tengah", 63: "Kalimantan Selatan", 64: "Kalimantan Timur",
    65: "Kalimantan Utara", 71: "Sulawesi Utara", 72: "Sulawesi Tengah",
    73: "Sulawesi Selatan", 74: "Sulawesi Tenggara", 75: "Gorontalo",
    76: "Sulawesi Barat", 81: "Maluku", 82: "Maluku Utara", 91: "Papua", 92: "Papua Barat",
}
PULAU = {1: "Sumatera", 2: "Sumatera", 3: "Jawa", 5: "Bali & Nusa Tenggara",
         6: "Kalimantan", 7: "Sulawesi", 8: "Maluku", 9: "Papua"}

# kode -> (nama, kelompok, emoji)
KOM = {
    "beras": ("Beras", "Pangan pokok", "🍚"),
    "gula_pasir": ("Gula Pasir", "Pangan pokok", "🍬"),
    "minyak_goreng": ("Minyak Goreng", "Pangan pokok", "🛢️"),
    "telur_ayam": ("Telur Ayam", "Protein", "🥚"),
    "daging_ayam": ("Daging Ayam", "Protein", "🍗"),
    "daging_sapi": ("Daging Sapi", "Protein", "🥩"),
    "bawang_merah": ("Bawang Merah", "Bumbu & cabai", "🧅"),
    "bawang_putih": ("Bawang Putih", "Bumbu & cabai", "🧄"),
    "cabai_merah": ("Cabai Merah", "Bumbu & cabai", "🌶️"),
    "cabai_rawit": ("Cabai Rawit", "Bumbu & cabai", "🔥"),
}

BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def label_bulan(ts) -> str:
    ts = pd.Timestamp(ts)
    return f"{BULAN[ts.month - 1]} {ts.year}"


def build():
    """Mengembalikan (df, nas, cov, log)."""
    raw = pd.read_csv(BASE / "harga-pangan-bulanan.csv")
    log = {"Baris data mentah": len(raw)}

    # 1) validasi ---------------------------------------------------------
    log["Nilai kosong"] = int(raw.isna().sum().sum())
    df = raw.dropna()
    n_dup = int(df.duplicated(["month", "province_code", "commodity"]).sum())
    df = df.drop_duplicates(["month", "province_code", "commodity"])
    n_neg = int((df["price_idr_per_kg"] <= 0).sum())
    df = df[df["price_idr_per_kg"] > 0]
    log["Duplikat dibuang"] = n_dup
    log["Harga <= 0 dibuang"] = n_neg

    # 2) pengayaan --------------------------------------------------------
    df = df.rename(columns={"price_idr_per_kg": "harga"})
    df["tanggal"] = pd.to_datetime(df["month"] + "-01")
    df["provinsi"] = df["province_code"].map(PROV)
    df["pulau"] = (df["province_code"] // 10).map(PULAU)
    df["komoditas"] = df["commodity"].map(lambda c: KOM[c][0])
    df = df[["tanggal", "province_code", "provinsi", "pulau", "commodity", "komoditas", "harga"]]
    log["Baris setelah pembersihan"] = len(df)

    # 3) cakupan ----------------------------------------------------------
    cov = df.groupby("tanggal")["province_code"].nunique().rename("n_prov")
    df = df.merge(cov, on="tanggal")

    # 4) agregat nasional -------------------------------------------------
    g = df.groupby(["tanggal", "commodity"])["harga"]
    nas = g.agg(
        median="median", min="min", max="max", n="count",
        p10=lambda x: x.quantile(0.10), p90=lambda x: x.quantile(0.90),
    ).reset_index()
    nas = nas.merge(cov, on="tanggal")
    low = nas["n_prov"] < MIN_COV
    for c in ["median", "min", "max", "p10", "p90"]:
        nas.loc[low, c] = float("nan")  # bulan berliputan sedikit tidak mewakili nasional

    full = pd.date_range(df["tanggal"].min(), df["tanggal"].max(), freq="MS")

    # 5a) MoM / YoY nasional (median)
    pm = nas.pivot(index="tanggal", columns="commodity", values="median").reindex(full)
    pm.index.name = "tanggal"
    mom_n = (pm / pm.shift(1) - 1) * 100
    yoy_n = (pm / pm.shift(12) - 1) * 100
    nas = (
        nas.merge(mom_n.stack().rename("mom").reset_index(), on=["tanggal", "commodity"], how="left")
        .merge(yoy_n.stack().rename("yoy").reset_index(), on=["tanggal", "commodity"], how="left")
    )

    # 5b) MoM / YoY per provinsi
    piv = df.pivot_table(index="tanggal", columns=["province_code", "commodity"], values="harga").reindex(full)
    piv.index.name = "tanggal"
    keys = ["tanggal", "province_code", "commodity"]
    mom_p = ((piv / piv.shift(1) - 1) * 100).stack(["province_code", "commodity"]).rename("mom").reset_index()
    yoy_p = ((piv / piv.shift(12) - 1) * 100).stack(["province_code", "commodity"]).rename("yoy").reset_index()
    df = df.merge(mom_p, on=keys, how="left").merge(yoy_p, on=keys, how="left")

    # 5c) indeks terhadap median nasional (100 = median)
    df = df.merge(nas[["tanggal", "commodity", "median"]], on=["tanggal", "commodity"], how="left")
    df["indeks_nas"] = df["harga"] / df["median"] * 100
    df = df.drop(columns="median")

    n_low = int((cov < MIN_COV).sum())
    log["Baris di bulan kurang lengkap"] = int((df["n_prov"] < MIN_COV).sum())
    log["Bulan dalam data"] = len(cov)
    log[f"Bulan dengan < {MIN_COV} provinsi (dikeluarkan dari analisis)"] = n_low
    log["Periode"] = f"{label_bulan(cov.index.min())} – {label_bulan(cov.index.max())}"
    return df, nas, cov, log
