import os
import pandas as pd

# Memastikan proses baca dan simpan file selalu terjadi di dalam folder 'data'
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# 1. Membaca hasil dari Tahap 1
df = pd.read_csv("01_hasil_hapus_duplikat.csv")

# 2. Menghapus spasi berlebih pada nama-nama header kolom
df.columns = df.columns.str.strip()

# 3. Merapikan spasi dan menyamakan format huruf pada nama negara (Title Case)
df["country_name"] = df["country_name"].astype(str).str.strip().str.title()

# 4. Merapikan spasi dan menyamakan kode negara menjadi huruf kapital (UPPER)
df["country_id"] = df["country_id"].astype(str).str.strip().str.upper()

# 5. Memastikan kolom teks lainnya (jika ada) juga bersih dari spasi dan memakai Title Case
kolom_teks = [
    col for col in df.select_dtypes(include=["object", "string"]).columns
    if col not in ["country_name", "country_id"]
]
for col in kolom_teks:
    df[col] = df[col].astype(str).str.strip().str.title()

# 6. Menampilkan contoh hasil standarisasi
print("=== TAHAP 2: STANDARISASI TEKS ===")
print(df[["country_name", "country_id", "year"]].head())

# 7. Menyimpan hasil ke CSV baru tanpa kolom index Python
df.to_csv("02_hasil_standarisasi_teks.csv", index=False)
print("Berhasil disimpan: 02_hasil_standarisasi_teks.csv")