import os
import pandas as pd

# Memastikan proses baca dan simpan file selalu terjadi di dalam folder 'data'
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# 1. Membaca hasil dari Tahap 3
df_clean = pd.read_csv("03_hasil_hapus_kolom_kosong.csv")

# 2. Mengurutkan data berdasarkan kode negara dan tahun agar deret waktu berurutan
df_clean = df_clean.sort_values(["country_id", "year"]).reset_index(drop=True)

# 3. Mengisi celah 1 tahun yang kosong di tengah per negara dengan interpolasi linear
kolom_float = df_clean.select_dtypes(include="float64").columns
df_clean[kolom_float] = df_clean.groupby("country_id")[kolom_float].transform(
    lambda s: s.interpolate(method="linear", limit=1, limit_area="inside")
)

# 4. Menampilkan laporan hasil interpolasi
print("=== TAHAP 4: INTERPOLASI MISSING VALUES ===")
print("Ukuran data saat ini:", df_clean.shape)

# 5. Menyimpan hasil ke CSV baru tanpa kolom index Python
df_clean.to_csv("04_hasil_interpolasi.csv", index=False)
print("Berhasil disimpan: 04_hasil_interpolasi.csv")