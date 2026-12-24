import os
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Dashboard Ekonomi Global (World Bank)",
    layout="wide",
)

# Membaca file bersih dari folder 'data' relatif terhadap lokasi app.py
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "05_hasil_data_bersih.csv")


@st.cache_data
def load_data():
    df = pd.read_csv(DATA_PATH)
    df.columns = [c.strip() for c in df.columns]
    return df


df = load_data()

# Deteksi otomatis kolom negara, tahun, dan seluruh indikator angka
kolom_negara = "country_name" if "country_name" in df.columns else df.columns[0]
kolom_tahun = (
    "year"
    if "year" in df.columns
    else next(
        (c for c in df.columns if "year" in c.lower() or "tahun" in c.lower()),
        df.columns[1],
    )
)
df[kolom_tahun] = pd.to_numeric(df[kolom_tahun], errors="coerce")

kolom_indikator = [
    c for c in df.select_dtypes(include="number").columns if c != kolom_tahun
]

if not kolom_indikator:
    st.error("Tidak ditemukan kolom angka pada dataset bersih.")
    st.stop()

st.title("Dashboard Indikator Ekonomi Global")
st.caption("Sumber data: World Bank Economic Indicators (`data/05_hasil_data_bersih.csv`)")

# --- SIDEBAR FILTER INTERAKTIF ---
st.sidebar.header("Filter Data")

semua_negara = sorted(df[kolom_negara].dropna().astype(str).unique())
kandidat_default = ["indonesia", "malaysia", "singapore", "thailand", "viet nam"]
default_negara = [n for n in semua_negara if n.lower() in kandidat_default]
if not default_negara:
    default_negara = semua_negara[:5]

negara_terpilih = st.sidebar.multiselect(
    "Pilih Negara:",
    options=semua_negara,
    default=default_negara,
)

tahun_valid = df[kolom_tahun].dropna()
tahun_min = int(tahun_valid.min())
tahun_max = int(tahun_valid.max())
rentang_tahun = st.sidebar.slider(
    "Rentang Tahun:",
    min_value=tahun_min,
    max_value=tahun_max,
    value=(max(tahun_min, min(2015, tahun_max)), tahun_max),
)

indikator_default = "GDP Growth (% Annual)"
idx_default = (
    kolom_indikator.index(indikator_default)
    if indikator_default in kolom_indikator
    else 0
)
indikator_utama = st.sidebar.selectbox(
    "Pilih Indikator Utama:",
    options=kolom_indikator,
    index=idx_default,
)

# Filter DataFrame
df_tahun = df[df[kolom_tahun].between(rentang_tahun[0], rentang_tahun[1])].copy()
df_filter = df_tahun[df_tahun[kolom_negara].astype(str).isin(negara_terpilih)].copy()

if not negara_terpilih or df_filter.empty:
    st.warning("Pilih minimal satu negara yang memiliki data pada rentang tahun ini.")
    st.stop()

# --- KPI UTAMA (DINAMIS MENGIKUTI FILTER) ---
st.subheader("Ringkasan KPI")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="Jumlah Negara Dipilih",
        value=f"{df_filter[kolom_negara].nunique()}",
    )

with col2:
    data_valid = df_filter[indikator_utama].dropna()
    nilai_rata = f"{data_valid.mean():,.2f}" if not data_valid.empty else "N/A"
    st.metric(
        label=f"Rata-rata {indikator_utama}",
        value=nilai_rata,
    )

with col3:
    if not data_valid.empty:
        baris_max = df_filter.loc[data_valid.idxmax()]
        st.metric(
            label=f"Tertinggi: {baris_max[kolom_negara]} ({int(baris_max[kolom_tahun])})",
            value=f"{baris_max[indikator_utama]:,.2f}",
        )
    else:
        st.metric(label="Tertinggi", value="N/A")

with col4:
    if not data_valid.empty:
        baris_min = df_filter.loc[data_valid.idxmin()]
        st.metric(
            label=f"Terendah: {baris_min[kolom_negara]} ({int(baris_min[kolom_tahun])})",
            value=f"{baris_min[indikator_utama]:,.2f}",
        )
    else:
        st.metric(label="Terendah", value="N/A")

st.divider()

# --- VISUALISASI BERBASIS PERTANYAAN ---
tab1, tab2, tab3, tab4 = st.tabs([
    "1. Tren per Tahun",
    "2. Perbandingan & Peringkat",
    "3. Hubungan 2 Indikator",
    "4. Tabel Pivot & Data Bersih",
])

with tab1:
    st.markdown(
        f"**Pertanyaan:** Bagaimana tren **{indikator_utama}** antarnegara terpilih pada periode **{rentang_tahun[0]}–{rentang_tahun[1]}**?"
    )
    pivot_tren = pd.pivot_table(
        df_filter,
        index=kolom_tahun,
        columns=kolom_negara,
        values=indikator_utama,
        aggfunc="mean",
    )
    df_tren_plot = (
        pivot_tren.reset_index()
        .melt(
            id_vars=kolom_tahun,
            var_name=kolom_negara,
            value_name=indikator_utama,
        )
        .dropna(subset=[indikator_utama])
    )

    if not df_tren_plot.empty:
        fig_tren = px.line(
            df_tren_plot,
            x=kolom_tahun,
            y=indikator_utama,
            color=kolom_negara,
            markers=True,
            labels={kolom_tahun: "Tahun", kolom_negara: "Negara"},
            title=f"Tren {indikator_utama} ({rentang_tahun[0]}–{rentang_tahun[1]})",
        )
        fig_tren.update_layout(hovermode="x unified")
        st.plotly_chart(fig_tren, use_container_width=True)
    else:
        st.info("Tidak ada data valid untuk indikator dan filter yang dipilih.")

with tab2:
    st.markdown(
        f"**Pertanyaan:** Negara mana yang mencatat rata-rata **{indikator_utama}** tertinggi atau terendah pada **{rentang_tahun[0]}–{rentang_tahun[1]}**?"
    )
    mode_banding = st.radio(
        "Cakupan perbandingan:",
        ["Negara terpilih", "Top 10 tertinggi (Global)", "Top 10 terendah (Global)"],
        horizontal=True,
    )

    sumber_banding = df_filter if mode_banding == "Negara terpilih" else df_tahun
    pivot_banding = (
        pd.pivot_table(
            sumber_banding,
            index=kolom_negara,
            values=indikator_utama,
            aggfunc="mean",
        )
        .dropna()
        .reset_index()
    )

    if mode_banding == "Top 10 tertinggi (Global)":
        pivot_banding = pivot_banding.nlargest(10, indikator_utama)
    elif mode_banding == "Top 10 terendah (Global)":
        pivot_banding = pivot_banding.nsmallest(10, indikator_utama)

    pivot_banding = pivot_banding.sort_values(by=indikator_utama, ascending=True)

    if not pivot_banding.empty:
        fig_bar = px.bar(
            pivot_banding,
            x=indikator_utama,
            y=kolom_negara,
            orientation="h",
            color=indikator_utama,
            color_continuous_scale="Tealgrn",
            labels={kolom_negara: "Negara"},
            title=f"Rata-rata {indikator_utama} ({mode_banding})",
        )
        st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.info("Data kosong untuk perbandingan ini.")

with tab3:
    indikator_x_default = "Inflation (CPI %)"
    idx_x = (
        kolom_indikator.index(indikator_x_default)
        if indikator_x_default in kolom_indikator
        else 0
    )
    col_a, col_b = st.columns(2)
    with col_a:
        indikator_x = st.selectbox(
            "Pilih Indikator Sumbu X:",
            options=kolom_indikator,
            index=idx_x,
        )
    with col_b:
        pakai_global = st.checkbox("Tampilkan semua negara (global)", value=False)

    st.markdown(
        f"**Pertanyaan:** Bagaimana pola hubungan antara **{indikator_x}** dan **{indikator_utama}** pada **{rentang_tahun[0]}–{rentang_tahun[1]}**?"
    )
    sumber_scatter = df_tahun if pakai_global else df_filter
    df_scatter = sumber_scatter.dropna(subset=[indikator_x, indikator_utama])

    if not df_scatter.empty:
        fig_scatter = px.scatter(
            df_scatter,
            x=indikator_x,
            y=indikator_utama,
            color=kolom_negara if not pakai_global else None,
            hover_name=kolom_negara,
            hover_data=[kolom_tahun],
            labels={kolom_negara: "Negara"},
            title=f"Sebaran {indikator_x} vs {indikator_utama}",
        )
        st.plotly_chart(fig_scatter, use_container_width=True)
    else:
        st.info("Data pasangan kedua indikator tidak tersedia pada filter ini.")

with tab4:
    st.markdown(f"**Tabel Pivot:** Rata-rata **{indikator_utama}** per Negara dan Tahun")
    pivot_tabel = pd.pivot_table(
        df_filter,
        index=kolom_tahun,
        columns=kolom_negara,
        values=indikator_utama,
        aggfunc="mean",
    ).round(2)
    st.dataframe(pivot_tabel, use_container_width=True)

    st.markdown("**Pratinjau Dataset Bersih Terfilter (`05_hasil_data_bersih.csv`)**")
    st.dataframe(df_filter, use_container_width=True)

    csv_unduh = df_filter.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Unduh Data Terfilter (CSV)",
        data=csv_unduh,
        file_name="data_world_bank_terfilter.csv",
        mime="text/csv",
    )