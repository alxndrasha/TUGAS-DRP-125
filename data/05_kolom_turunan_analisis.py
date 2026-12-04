import os
import pandas as pd

# Memastikan proses baca dan simpan file selalu terjadi di dalam folder 'data'
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# 1. Membaca hasil dari Tahap 4
df_clean = pd.read_csv("04_hasil_interpolasi.csv")

# 2. Menambah kolom turunan agar angka lebih mudah dibaca di dashboard
df_clean["GDP (Billion USD)"] = (df_clean["GDP (Current USD)"] / 1e9).round(2)
df_clean["Fiscal Balance (% of GDP)"] = (
    df_clean["Government Revenue (% of GDP)"] - df_clean["Government Expense (% of GDP)"]
).round(2)

# 3. Menampilkan ringkasan akhir dan statistik deskriptif data bersih
print("=== TAHAP 5: KOLOM TURUNAN & RINGKASAN AKHIR ===")
print("Ukuran akhir setelah cleaning:", df_clean.shape)
print("Jumlah negara tersisa       :", df_clean["country_id"].nunique())
print("\nStatistik Deskriptif Kolom Turunan:")
print(df_clean[["GDP (Billion USD)", "Fiscal Balance (% of GDP)"]].describe().round(2))

# 4. Menyimpan hasil akhir data bersih tanpa kolom index Python
df_clean.to_csv("05_hasil_data_bersih.csv", index=False)
print("\nBerhasil disimpan: 05_hasil_data_bersih.csv")