import os
import pandas as pd

# Memastikan direktori kerja berada di folder utama project ('dashboard python alex')
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# ==============================================================================
# 0. TUJUAN ANALISIS DASHBOARD
# ==============================================================================
# Tujuan: Menganalisis kondisi makroekonomi global untuk ditampilkan di dashboard,
# meliputi: (1) KPI utama ekonomi global, (2) peringkat dan kontribusi PDB
# antarnegara, (3) tren pertumbuhan ekonomi per tahun, serta (4) perbandingan
# pertumbuhan ekonomi berdasarkan kelompok pendapatan negara dan dekade.

# ==============================================================================
# 1. PERSIAPAN DATA & FOLDER OUTPUT
# ==============================================================================
df = pd.read_csv("data/05_hasil_data_bersih.csv")

# Membuat folder khusus untuk menyimpan seluruh hasil analisis (.csv)
folder_output = "hasil_analisis"
os.makedirs(folder_output, exist_ok=True)

# Memastikan kolom GDP (Billion USD) tersedia
if "GDP (Billion USD)" not in df.columns and "GDP (Current USD)" in df.columns:
    df["GDP (Billion USD)"] = (df["GDP (Current USD)"] / 1e9).round(2)

# ==============================================================================
# 2. PEMETAAN PERAN KOLOM (4 KATEGORI)
# ==============================================================================
kolom_identitas = ["country_id", "country_name"]
kolom_waktu = ["year"]
kolom_kategori = ["country_name"]  # Akan ditambah kategori turunan (Dekade & Kelas Pendapatan)
kolom_angka = [
    col for col in df.select_dtypes(include=["float64", "int64"]).columns
    if col not in kolom_waktu
]

print("=== PEMETAAN PERAN KOLOM ===")
print("1. Identitas :", kolom_identitas)
print("2. Waktu     :", kolom_waktu)
print("3. Kategori  :", kolom_kategori)
print("4. Angka     :", kolom_angka)

# ==============================================================================
# 3. KOLOM TURUNAN (DARI KOLOM WAKTU & KATEGORI)
# ==============================================================================
# Karena dataset berskala tahunan, kolom Waktu diturunkan menjadi pengelompokan Dekade
df["Tahun"] = df["year"]
df["Dekade"] = (df["year"] // 10 * 10).astype(str) + "-an"

# Membuat kolom kategori tingkat pendapatan per negara berdasarkan rata-rata GDP per Capita
# (digunakan untuk analisis grouping & tabel silang dua kategori)
rata_gdp_kapita = df.groupby("country_id")["GDP per Capita (Current USD)"].transform("mean")
df["Kelompok_Pendapatan"] = pd.qcut(
    rata_gdp_kapita,
    q=4,
    labels=["1. Rendah", "2. Menengah Bawah", "3. Menengah Atas", "4. Tinggi"]
)

# ==============================================================================
# 4. PERHITUNGAN KPI UTAMA (3-5 KPI UNTUK KARTU ANGKA DASHBOARD)
# ==============================================================================
tahun_terbaru = int(df["year"].max())
df_terbaru = df[df["year"] == tahun_terbaru]

kpi_df = pd.DataFrame([
    {
        "KPI": "Total Negara / Entitas Unik",
        "Nilai": int(df["country_id"].nunique()),
        "Satuan": "Negara/Entitas"
    },
    {
        "KPI": "Total Tahun Pengamatan",
        "Nilai": int(df["year"].nunique()),
        "Satuan": f"Tahun ({int(df['year'].min())}-{tahun_terbaru})"
    },
    {
        "KPI": f"Total Akumulasi GDP ({tahun_terbaru})",
        "Nilai": round(df_terbaru["GDP (Billion USD)"].sum(), 2),
        "Satuan": "Billion USD"
    },
    {
        "KPI": "Rata-rata Pertumbuhan GDP Tahunan",
        "Nilai": round(df["GDP Growth (% Annual)"].mean(), 2),
        "Satuan": "% per Tahun"
    },
    {
        "KPI": "Rata-rata Inflasi CPI Global",
        "Nilai": round(df["Inflation (CPI %)"].mean(), 2),
        "Satuan": "%"
    }
])

print("\n=== HASIL 5 KPI UTAMA ===")
print(kpi_df.to_string(index=False))
kpi_df.to_csv(f"{folder_output}/01_kpi_utama.csv", index=False)

# ==============================================================================
# 5. PENGELOMPOKAN (GROUPING) & PERINGKAT PORSI TERBESAR
# ==============================================================================
# Grouping berdasarkan kategori Negara: menghitung total dan rata-rata, diurutkan dari terbesar
grouping_negara = (
    df.groupby(["country_id", "country_name"], as_index=False)
    .agg(
        Total_GDP_Billion_USD=("GDP (Billion USD)", "sum"),
        Rata_GDP_Billion_USD=("GDP (Billion USD)", "mean"),
        Rata_GDP_Per_Capita=("GDP per Capita (Current USD)", "mean"),
        Rata_Pertumbuhan_GDP_Pct=("GDP Growth (% Annual)", "mean"),
        Rata_Inflasi_CPI_Pct=("Inflation (CPI %)", "mean")
    )
    .sort_values(by="Total_GDP_Billion_USD", ascending=False)
    .reset_index(drop=True)
)

# Menghitung porsi/kontribusi (%) tiap negara terhadap total keseluruhan
total_seluruh_gdp = grouping_negara["Total_GDP_Billion_USD"].sum()
grouping_negara["Porsi_GDP_Pct"] = (
    (grouping_negara["Total_GDP_Billion_USD"] / total_seluruh_gdp) * 100
).round(2)

# Pembulatan angka hasil agregasi
kolom_num_group = grouping_negara.select_dtypes(include="float64").columns
grouping_negara[kolom_num_group] = grouping_negara[kolom_num_group].round(2)

print("\n=== TOP 5 NEGARA DENGAN TOTAL & PORSI GDP TERBESAR ===")
print(grouping_negara.head(5).to_string(index=False))
grouping_negara.to_csv(f"{folder_output}/02_grouping_peringkat_negara.csv", index=False)

# ==============================================================================
# 6. ANALISIS TREN & PERTUMBUHAN PER TAHUN (PCT_CHANGE)
# ==============================================================================
tren_tahunan = (
    df.groupby("year", as_index=False)
    .agg(
        Total_GDP_Billion_USD=("GDP (Billion USD)", "sum"),
        Rata_GDP_Per_Capita=("GDP per Capita (Current USD)", "mean"),
        Rata_Pertumbuhan_GDP_Pct=("GDP Growth (% Annual)", "mean"),
        Rata_Inflasi_CPI_Pct=("Inflation (CPI %)", "mean")
    )
    .sort_values(by="year")
    .reset_index(drop=True)
)

# Menghitung pertumbuhan total GDP dari tahun ke tahun (YoY) menggunakan pct_change()
tren_tahunan["Pertumbuhan_Total_GDP_YoY_Pct"] = (
    tren_tahunan["Total_GDP_Billion_USD"].pct_change() * 100
).round(2)

kolom_num_tren = tren_tahunan.select_dtypes(include="float64").columns
tren_tahunan[kolom_num_tren] = tren_tahunan[kolom_num_tren].round(2)

# Mencari periode (tahun) dengan nilai tertinggi
tahun_gdp_tertinggi = tren_tahunan.loc[tren_tahunan["Total_GDP_Billion_USD"].idxmax()]
tahun_growth_tertinggi = tren_tahunan.loc[tren_tahunan["Rata_Pertumbuhan_GDP_Pct"].idxmax()]

print("\n=== PERIODE TERTINGGI ===")
print(f"Tahun Total GDP Tertinggi   : {int(tahun_gdp_tertinggi['year'])} ({tahun_gdp_tertinggi['Total_GDP_Billion_USD']} Billion USD)")
print(f"Tahun Pertumbuhan Tertinggi : {int(tahun_growth_tertinggi['year'])} ({tahun_growth_tertinggi['Rata_Pertumbuhan_GDP_Pct']}%)")
tren_tahunan.to_csv(f"{folder_output}/03_tren_pertumbuhan_tahunan.csv", index=False)

# ==============================================================================
# 7. TABEL SILANG DUA KATEGORI (PIVOT TABLE UNTUK HEATMAP DASHBOARD)
# ==============================================================================
pivot_kategori = pd.pivot_table(
    df,
    values="GDP Growth (% Annual)",
    index="Kelompok_Pendapatan",
    columns="Dekade",
    aggfunc="mean",
    observed=False
).round(2).reset_index()

print("\n=== TABEL SILANG (PIVOT TABLE): RATA-RATA PERTUMBUHAN GDP (%) ===")
print(pivot_kategori.to_string(index=False))
pivot_kategori.to_csv(f"{folder_output}/04_pivot_kategori_dekade.csv", index=False)

print(f"\nSeluruh tabel analisis berhasil disimpan ke folder '{folder_output}/'.")