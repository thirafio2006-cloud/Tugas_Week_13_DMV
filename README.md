# Telco Churn Explorer (Streamlit)

Aplikasi web interaktif untuk menjawab satu pertanyaan bisnis: **segmen pelanggan mana yang paling sering berhenti berlangganan (churn)?**
Dibangun dengan Python dan Streamlit, memakai dataset publik *Telco Customer Churn*.

## Apa itu aplikasi ini?

Telco Churn Explorer adalah dasbor analisis data. Pengguna cukup memilih filter dan kategori pembanding, lalu aplikasi langsung menghitung dan menampilkan tingkat churn, jumlah pelanggan, serta pendapatan yang hilang. Tidak perlu menulis kode untuk menjelajahi data.

## Kegunaan

- **Tim retensi dan pemasaran:** menemukan segmen berisiko tinggi agar promo dan perbaikan layanan tepat sasaran.
- **Manajemen:** melihat dampak finansial churn lewat indikator pendapatan bulanan yang hilang.
- **Analis dan mahasiswa:** contoh alur kerja data lengkap (baca data, bersihkan, ringkas, visualisasi, unduh hasil) dalam kurang dari 150 baris Python.

## Fitur

| Bagian | Isi |
| --- | --- |
| Filter sidebar | Kontrak, layanan internet, masa langganan (bulan), tagihan bulanan |
| Indikator utama | Jumlah pelanggan, tingkat churn, rata-rata tagihan bulanan, pendapatan bulanan hilang |
| Tab **Churn per segmen** | Bar chart tingkat churn per kategori, garis rata-rata, sorotan segmen tertinggi, tabel ringkasan |
| Tab **Profil numerik** | Boxplot `tenure`, `MonthlyCharges`, atau `TotalCharges` untuk pelanggan churn vs bertahan |
| Tab **Data** | Tabel data terfilter dan tombol unduh CSV |

Segmen yang dapat dibandingkan: kontrak, layanan internet, metode pembayaran, kelompok masa langganan, tagihan tanpa kertas, dukungan teknis, dan status senior.

## Tentang data

File `data/WA_Fn-UseC_-Telco-Customer-Churn.csv` berisi **7.043 pelanggan** sebuah perusahaan telekomunikasi fiktif dengan **21 kolom**. Setiap baris adalah satu pelanggan, dan kolom target adalah `Churn` (`Yes` = berhenti dalam sebulan terakhir).

| Kelompok | Kolom | Keterangan |
| --- | --- | --- |
| Identitas | `customerID` | ID unik pelanggan |
| Demografi | `gender`, `SeniorCitizen`, `Partner`, `Dependents` | Jenis kelamin, status senior (0/1), punya pasangan, punya tanggungan |
| Layanan | `PhoneService`, `MultipleLines`, `InternetService`, `OnlineSecurity`, `OnlineBackup`, `DeviceProtection`, `TechSupport`, `StreamingTV`, `StreamingMovies` | Layanan yang diambil pelanggan |
| Akun | `tenure`, `Contract`, `PaperlessBilling`, `PaymentMethod` | Lama berlangganan (bulan), jenis kontrak, tagihan tanpa kertas, metode pembayaran |
| Biaya | `MonthlyCharges`, `TotalCharges` | Tagihan bulanan dan total tagihan (USD) |
| Target | `Churn` | Yes / No |

**Pembersihan yang dilakukan aplikasi** (fungsi `load_data`):
- `TotalCharges` terbaca sebagai teks karena 11 baris kosong. Baris itu adalah pelanggan baru dengan `tenure = 0`, jadi diubah ke angka dan diisi 0.
- `Churn` diubah menjadi kolom biner `ChurnFlag` (1 = churn) untuk menghitung tingkat churn.
- `SeniorCitizen` dipetakan ke `Tidak`/`Ya` agar mudah dibaca.
- `tenure` dikelompokkan menjadi `0-12`, `13-24`, `25-48`, dan `49-72` bulan (`TenureGroup`).

## Hasil yang diperoleh

Ringkasan dari seluruh data (tanpa filter):

- **Tingkat churn keseluruhan 26,5%**: 1.869 dari 7.043 pelanggan berhenti.
- **Pendapatan bulanan hilang sekitar $139.131**, atau sekitar 30,5% dari total tagihan bulanan ($456.117).
- **Kontrak** adalah pembeda terkuat: bulanan (*month-to-month*) 42,7%, satu tahun 11,3%, dua tahun 2,8%.
- **Layanan internet**: fiber optic 41,9%, DSL 19,0%, tanpa internet 7,4%.
- **Metode pembayaran**: *electronic check* 45,3%, jauh di atas transfer bank otomatis (16,7%) dan kartu kredit otomatis (15,2%).
- **Masa langganan**: pelanggan 0-12 bulan 47,4%, sedangkan 49-72 bulan hanya 9,5%. Median `tenure` pelanggan churn 10 bulan vs 38 bulan pada yang bertahan.
- **Dukungan teknis**: tanpa dukungan teknis 41,6%, dengan dukungan 15,2%.
- **Senior** 41,7% vs non-senior 23,6%; **tagihan tanpa kertas** 33,6% vs 16,3%.
- **Biaya**: median tagihan bulanan pelanggan churn lebih tinggi ($79,6 vs $64,4).
- **Kombinasi paling berisiko**: kontrak bulanan + fiber optic + masa langganan 12 bulan atau kurang (916 pelanggan) memiliki tingkat churn sekitar 70%. Kombinasi ini bisa dilihat dengan mengatur filter di sidebar.

**Kesimpulan praktis:** fokus retensi sebaiknya pada pelanggan baru berkontrak bulanan, terutama pengguna fiber optic dan pembayar *electronic check*, misalnya lewat insentif pindah ke kontrak tahunan, pembayaran otomatis, dan paket dukungan teknis.

> Catatan: angka di atas adalah hubungan deskriptif, bukan bukti sebab-akibat. Misalnya, tingginya churn pada fiber optic belum tentu karena teknologinya; bisa jadi karena harga, kualitas layanan, atau profil pelanggannya.

## Struktur repository

| File | Fungsi |
| --- | --- |
| `streamlit_app.py` | Aplikasi utama (entrypoint) |
| `requirements.txt` | Paket yang diinstal Streamlit Community Cloud |
| `data/WA_Fn-UseC_-Telco-Customer-Churn.csv` | Dataset (7.043 pelanggan); aplikasi juga membacanya jika berada di folder yang sama dengan `streamlit_app.py` |
| `.streamlit/config.toml` | Tema dan pengaturan server |
| `.gitignore` | Menjaga `.venv/` dan rahasia tidak masuk Git |
| `LICENSE` | Lisensi MIT |
| `README.md` | Dokumentasi ini |

## Jalankan di komputer

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Aplikasi terbuka di `http://localhost:8501`. Aplikasi mencari CSV di folder `data/` lalu di folder yang sama dengan `streamlit_app.py`, jadi bisa dijalankan dari mana saja.

## Deploy

1. Dorong folder ini ke repository GitHub publik (`main`).
2. Buka [share.streamlit.io](https://share.streamlit.io), klik **Create app**, lalu **Yup, I have an app**.
3. Pilih repository, branch `main`, dan main file path `streamlit_app.py`.
4. Opsional: di **Advanced settings** pilih Python 3.12.
5. Klik **Deploy**.

## Catatan kompatibilitas

`requirements.txt` memakai NumPy 2 bersama pandas dan pyarrow versi baru. Jika muncul error *"module compiled using NumPy 1.x cannot be run in NumPy 2"*, perbarui paket: `pip install -U numpy pandas pyarrow altair`, lalu mulai ulang proses Python.

Diuji dengan Streamlit 1.67.0, NumPy 2.5.5, pandas 3.1.1, dan Altair 6.3.0.

## Sumber data

Dataset *Telco Customer Churn* adalah contoh data publik dari IBM (data fiktif) yang banyak dipakai untuk latihan analisis churn.

## Lisensi

Kode dilisensikan di bawah MIT. Ganti "Nama Anda" di `LICENSE` dengan nama Anda.
