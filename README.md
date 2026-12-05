# Pantau Pangan Indonesia

Dashboard interaktif harga 10 bahan pokok di 34 provinsi (Agu 2017 – Nov 2026), dibuat dengan Python + Streamlit.

## Menjalankan
```bash
python -m venv venv
venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```
Buka http://localhost:8501

## Halaman (navigasi di sidebar kiri)
| Halaman | Isi | Visualisasi |
|---|---|---|
| Ringkasan Harga | Harga bulan ini, perubahan, posisi dalam riwayat, cek provinsi | Kartu angka, animasi GIF, pie chart (provinsi yang harganya naik), tabel dengan sparkline, bar posisi |
| Peta Sebaran Harga | Perbandingan antarprovinsi dari waktu ke waktu | Peta animasi + peringkat + detail provinsi |
| Tren Harga | Perjalanan harga dan perbandingan antarbahan pokok | Grafik garis, batang perubahan |
| Pola Musiman | Bulan mahal/murah dan fluktuasi | Batang per bulan, batang fluktuasi |
| Perbandingan Antarpulau | Beda harga antarwilayah | Batang + titik per pulau, area selisih |
| Kalkulator Belanja | Biaya belanja sebulan per provinsi | Input + batang per provinsi |
| Data dan Metodologi | Sumber, 10 tahap preprocessing, istilah | Alur, tabel, grafik kelengkapan |

## Struktur
```
app.py        navigasi + 7 halaman
ui.py         tema (satu keluarga warna teal), CSS, komponen HTML, peta animasi SVG
data_prep.py  pengolahan data (validasi, cakupan, median nasional, perubahan bulanan/tahunan)
data/         harga-pangan-bulanan.csv + indonesia-prov.geojson
assets/       pangan.gif (animasi beranda)
.streamlit/config.toml   tema
```

## Catatan
- Font Plus Jakarta Sans dimuat dari Google Fonts; tanpa internet dipakai font cadangan.
- 17 dari 115 bulan hanya memuat 1–17 provinsi dan tidak dipakai untuk analisis lintas provinsi (`MIN_COV = 20` di `data_prep.py`).
- Kode provinsi memakai Kemendagri (91 = Papua, 92 = Papua Barat).
