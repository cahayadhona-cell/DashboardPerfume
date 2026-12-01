from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------
# PAGE CONFIG & THEME
# ---------------------------------------------------------
st.set_page_config(
    page_title="Perfume Analytics Dashboard",
    page_icon="🌸",
    layout="wide",
)

st.markdown("""
<style>
    .stApp { background: #fbf8f3; }
    h1, h2, h3 { color: #493b2d; }
    [data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #eadfce;
        padding: 15px;
        border-radius: 12px;
    }
    div[data-testid="stSidebar"] { background: #f1e9dc; }
    .small-note { color: #766b5e; font-size: 0.9rem; }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# LOAD DATA
# ---------------------------------------------------------
DATA_FILE = Path(__file__).parent / "perfume_cleaned.csv"

@st.cache_data
def load_data(file_path: str) -> pd.DataFrame:
    data = pd.read_csv(file_path)
    # Ensure numeric fields remain numeric if CSV contains unusual values.
    numeric_candidates = [
        "longevity_hours", "sillage_score", "top_note_count", "price_usd",
        "concentration_percent", "price_per_concentration",
        "longevity_per_concentration", "value_score",
    ]
    for col in numeric_candidates:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors="coerce")
    return data

if not DATA_FILE.exists():
    st.error(
        "File perfume_cleaned.csv tidak ditemukan. Upload file CSV tersebut "
        "ke repository GitHub yang sama dengan app.py."
    )
    st.stop()

df = load_data(str(DATA_FILE))

required_columns = [
    "perfume_category", "fragrance_family", "brand_tier", "gender_target",
    "price_usd", "longevity_hours", "sillage_score",
    "concentration_percent", "top_note_count",
]
missing_columns = [c for c in required_columns if c not in df.columns]
if missing_columns:
    st.error(f"Kolom berikut tidak ditemukan di CSV: {', '.join(missing_columns)}")
    st.stop()

# ---------------------------------------------------------
# HEADER
# ---------------------------------------------------------
st.title("🌸 Perfume Analytics Dashboard")
st.markdown(
    "Dashboard analisis dataset parfum untuk mengeksplorasi kategori, "
    "karakteristik performa, harga, dan segmentasi brand."
)
st.caption(f"Dataset: {len(df):,} baris × {len(df.columns)} kolom")

# ---------------------------------------------------------
# SIDEBAR FILTERS
# ---------------------------------------------------------
st.sidebar.title("🔎 Filter Data")

def options_for(column):
    return sorted(df[column].dropna().astype(str).unique().tolist())

category_options = options_for("perfume_category")
family_options = options_for("fragrance_family")
brand_options = options_for("brand_tier")
gender_options = options_for("gender_target")

selected_categories = st.sidebar.multiselect(
    "Kategori parfum", category_options, default=category_options
)
selected_families = st.sidebar.multiselect(
    "Fragrance family", family_options, default=family_options
)
selected_brands = st.sidebar.multiselect(
    "Brand tier", brand_options, default=brand_options
)
selected_genders = st.sidebar.multiselect(
    "Gender target", gender_options, default=gender_options
)

filtered = df[
    df["perfume_category"].astype(str).isin(selected_categories)
    & df["fragrance_family"].astype(str).isin(selected_families)
    & df["brand_tier"].astype(str).isin(selected_brands)
    & df["gender_target"].astype(str).isin(selected_genders)
].copy()

if filtered.empty:
    st.warning("Tidak ada data yang sesuai dengan filter. Silakan ubah filter di sidebar.")
    st.stop()

st.sidebar.markdown("---")
st.sidebar.caption(f"Menampilkan {len(filtered):,} dari {len(df):,} baris")

# ---------------------------------------------------------
# KPI
# ---------------------------------------------------------
def safe_mean(column):
    return filtered[column].mean() if column in filtered.columns else float("nan")

k1, k2, k3, k4 = st.columns(4)
k1.metric("Jumlah data", f"{len(filtered):,}")
k2.metric("Rata-rata harga", f"${safe_mean('price_usd'):,.2f}")
k3.metric("Rata-rata longevity", f"{safe_mean('longevity_hours'):.2f} jam")
k4.metric("Rata-rata sillage", f"{safe_mean('sillage_score'):.2f} / 10")

st.markdown("---")

# ---------------------------------------------------------
# TABS
# ---------------------------------------------------------
tab_overview, tab_category, tab_performance, tab_price, tab_data = st.tabs([
    "📊 Overview",
    "🌺 Analisis Kategori",
    "⏳ Performa Parfum",
    "💰 Harga & Brand",
    "🗂️ Data Explorer",
])

with tab_overview:
    left, right = st.columns(2)

    with left:
        st.subheader("Distribusi kategori parfum")
        category_counts = (
            filtered["perfume_category"].value_counts()
            .rename_axis("Kategori").reset_index(name="Jumlah")
        )
        fig = px.pie(
            category_counts, names="Kategori", values="Jumlah",
            hole=0.48, color_discrete_sequence=px.colors.qualitative.Set2
        )
        fig.update_layout(margin=dict(t=20, b=20, l=10, r=10))
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Distribusi fragrance family")
        family_counts = (
            filtered["fragrance_family"].value_counts()
            .rename_axis("Fragrance family").reset_index(name="Jumlah")
        )
        fig = px.bar(
            family_counts, x="Fragrance family", y="Jumlah",
            color="Fragrance family", text="Jumlah",
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        fig.update_layout(showlegend=False, xaxis_title="", margin=dict(t=20, b=20))
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Ringkasan statistik")
    summary_cols = [
        c for c in [
            "price_usd", "longevity_hours", "sillage_score",
            "concentration_percent", "top_note_count"
        ] if c in filtered.columns
    ]
    st.dataframe(filtered[summary_cols].describe().T, use_container_width=True)

with tab_category:
    st.subheader("Perbandingan karakteristik tiap kategori")
    category_summary = (
        filtered.groupby("perfume_category", dropna=False)
        .agg(
            Jumlah=("perfume_category", "size"),
            Rata_rata_harga=("price_usd", "mean"),
            Rata_rata_longevity=("longevity_hours", "mean"),
            Rata_rata_konsentrasi=("concentration_percent", "mean"),
        )
        .reset_index()
    )
    st.dataframe(
        category_summary.style.format({
            "Rata_rata_harga": "${:,.2f}",
            "Rata_rata_longevity": "{:.2f}",
            "Rata_rata_konsentrasi": "{:.2f}%",
        }),
        use_container_width=True,
    )

    c1, c2 = st.columns(2)
    with c1:
        fig = px.bar(
            category_summary, x="perfume_category", y="Rata_rata_harga",
            color="perfume_category", text_auto=".2f",
            title="Rata-rata harga berdasarkan kategori",
            labels={"perfume_category": "Kategori", "Rata_rata_harga": "Harga (USD)"}
        )
        fig.update_layout(showlegend=False, xaxis_title="")
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig = px.bar(
            category_summary, x="perfume_category", y="Rata_rata_longevity",
            color="perfume_category", text_auto=".2f",
            title="Rata-rata longevity berdasarkan kategori",
            labels={"perfume_category": "Kategori", "Rata_rata_longevity": "Longevity (jam)"}
        )
        fig.update_layout(showlegend=False, xaxis_title="")
        st.plotly_chart(fig, use_container_width=True)

    fig = px.box(
        filtered, x="perfume_category", y="concentration_percent",
        color="perfume_category", points="outliers",
        title="Sebaran konsentrasi berdasarkan kategori",
        labels={"perfume_category": "Kategori", "concentration_percent": "Konsentrasi (%)"}
    )
    fig.update_layout(showlegend=False, xaxis_title="")
    st.plotly_chart(fig, use_container_width=True)

with tab_performance:
    st.subheader("Analisis performa parfum")
    p1, p2 = st.columns(2)

    with p1:
        fig = px.histogram(
            filtered, x="longevity_hours", nbins=30,
            title="Distribusi longevity (jam)",
            labels={"longevity_hours": "Longevity (jam)"}
        )
        st.plotly_chart(fig, use_container_width=True)

    with p2:
        fig = px.histogram(
            filtered, x="sillage_score", nbins=30,
            title="Distribusi sillage score",
            labels={"sillage_score": "Sillage score"}
        )
        st.plotly_chart(fig, use_container_width=True)

    fig = px.scatter(
        filtered, x="concentration_percent", y="longevity_hours",
        color="perfume_category", opacity=0.55,
        hover_data=["fragrance_family", "brand_tier", "price_usd"],
        title="Hubungan konsentrasi dan longevity",
        labels={
            "concentration_percent": "Konsentrasi (%)",
            "longevity_hours": "Longevity (jam)",
            "perfume_category": "Kategori",
        },
    )
    st.plotly_chart(fig, use_container_width=True)

    numeric_df = filtered.select_dtypes(include="number")
    if numeric_df.shape[1] >= 2:
        st.subheader("Korelasi antarvariabel numerik")
        corr = numeric_df.corr(numeric_only=True)
        fig = px.imshow(
            corr, text_auto=".2f", aspect="auto",
            color_continuous_scale="RdBu_r", zmin=-1, zmax=1,
        )
        st.plotly_chart(fig, use_container_width=True)

with tab_price:
    st.subheader("Analisis harga dan brand")
    c1, c2 = st.columns(2)

    with c1:
        fig = px.box(
            filtered, x="brand_tier", y="price_usd", color="brand_tier",
            points="outliers", title="Sebaran harga berdasarkan brand tier",
            labels={"brand_tier": "Brand tier", "price_usd": "Harga (USD)"}
        )
        fig.update_layout(showlegend=False, xaxis_title="")
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        brand_summary = (
            filtered.groupby("brand_tier", dropna=False)["price_usd"]
            .mean().reset_index(name="Rata-rata harga")
        )
        fig = px.bar(
            brand_summary, x="brand_tier", y="Rata-rata harga",
            color="brand_tier", text_auto=".2f",
            title="Rata-rata harga per brand tier",
            labels={"brand_tier": "Brand tier", "Rata-rata harga": "Harga (USD)"}
        )
        fig.update_layout(showlegend=False, xaxis_title="")
        st.plotly_chart(fig, use_container_width=True)

    pivot = pd.pivot_table(
        filtered, index="brand_tier", columns="perfume_category",
        values="price_usd", aggfunc="mean"
    )
    st.subheader("Rata-rata harga: brand tier × kategori")
    fig = px.imshow(
        pivot, text_auto=".1f", aspect="auto",
        color_continuous_scale="YlOrBr",
        labels={"color": "Harga (USD)", "x": "Kategori", "y": "Brand tier"}
    )
    st.plotly_chart(fig, use_container_width=True)

    if "price_segment" in filtered.columns:
        st.subheader("Distribusi segmen harga")
        seg = filtered["price_segment"].value_counts().rename_axis("Segmen").reset_index(name="Jumlah")
        fig = px.bar(seg, x="Segmen", y="Jumlah", color="Segmen", text="Jumlah")
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

with tab_data:
    st.subheader("Jelajahi data")
    st.write("Gunakan filter di sidebar untuk mempersempit data yang ditampilkan.")
    st.dataframe(filtered, use_container_width=True, height=450)

    csv_bytes = filtered.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Download data hasil filter (CSV)",
        data=csv_bytes,
        file_name="perfume_filtered_data.csv",
        mime="text/csv",
    )

    st.subheader("Informasi dataset")
    info = pd.DataFrame({
        "Kolom": filtered.columns,
        "Tipe data": [str(t) for t in filtered.dtypes],
        "Missing values": [int(filtered[c].isna().sum()) for c in filtered.columns],
    })
    st.dataframe(info, use_container_width=True)

st.markdown("---")
st.markdown(
    '<p class="small-note">Perfume Analytics Dashboard · Dibuat menggunakan Python, '
    'Pandas, Plotly, dan Streamlit.</p>',
    unsafe_allow_html=True,
)
