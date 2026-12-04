import os
import pandas as pd

# Memastikan proses baca dan simpan file selalu terjadi di dalam folder 'data'
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# 1. Membaca hasil dari Tahap 2
df = pd.read_csv("02_hasil_standarisasi_teks.csv")

# 2. Mencari dan menghapus kolom dengan persentase missing values > 70%
kolom_drop = df.columns[df.isna().mean() > 0.70].tolist()
df_clean = df.drop(columns=kolom_drop)

# 3. Menampilkan laporan kolom yang dihapus
print("=== TAHAP 3: HAPUS KOLOM TERLALU BANYAK KOSONG (> 70%) ===")
print("Kolom dihapus :", kolom_drop)
print("Sisa kolom    :", df_clean.shape[1])

# 4. Menyimpan hasil ke CSV baru tanpa kolom index Python
df_clean.to_csv("03_hasil_hapus_kolom_kosong.csv", index=False)
print("Berhasil disimpan: 03_hasil_hapus_kolom_kosong.csv")