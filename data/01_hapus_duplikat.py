import os
import pandas as pd

# Memastikan proses baca dan simpan file selalu terjadi di dalam folder 'data'
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# 1. Membaca data mentah
df = pd.read_csv("world_bank_data_2025.csv")
jumlah_awal = len(df)

# 2. Menghapus baris duplikat penuh dan duplikat kombinasi negara-tahun
df_clean = df.drop_duplicates()
df_clean = df_clean.drop_duplicates(subset=["country_id", "year"], keep="first")

# 3. Menampilkan ringkasan hasil penghapusan duplikat
print("=== TAHAP 1: HAPUS DUPLIKAT ===")
print("Jumlah baris awal   :", jumlah_awal)
print("Jumlah baris akhir  :", len(df_clean))
print("Baris duplikat hapus:", jumlah_awal - len(df_clean))

# 4. Menyimpan hasil ke CSV baru tanpa kolom index Python
df_clean.to_csv("01_hasil_hapus_duplikat.csv", index=False)
print("Berhasil disimpan: 01_hasil_hapus_duplikat.csv")