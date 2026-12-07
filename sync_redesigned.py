import os
from datetime import datetime

import pandas as pd
import plotly.express as px
import psycopg2
import streamlit as st


# ============================================================
# 1. KONFIGURASI APLIKASI
# ============================================================
st.set_page_config(
    page_title="KOPI-SUMUT | Coffee Business Intelligence",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Identitas visual KOPI-SUMUT: hijau perkebunan, krem, dan cokelat kopi.
st.markdown(
    """
    <style>
    :root {
        --kopi-green: #173F35;
        --kopi-green-2: #245B49;
        --kopi-cream: #F5F2E9;
        --kopi-paper: #FFFEFA;
        --kopi-brown: #8B5E3C;
        --kopi-gold: #D5A84B;
        --kopi-muted: #68766E;
        --kopi-border: #E6E2D7;
    }

    .stApp {
        background: var(--kopi-cream);
        color: #20352E;
    }

    [data-testid="stAppViewContainer"] > .main {
        background: var(--kopi-cream);
    }

    .block-container {
        max-width: 1440px;
        padding-top: 1.6rem;
        padding-bottom: 3rem;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #143B32 0%, #1D4B3D 100%);
        border-right: 1px solid rgba(255,255,255,0.08);
    }

    [data-testid="stSidebar"] * {
        color: #F7F3E9;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        padding: 0.45rem 0.6rem;
        border-radius: 9px;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        background: rgba(255,255,255,0.10);
    }

    [data-testid="stSidebar"] [data-testid="stButton"] button {
        background: #E8D8B8;
        color: #173F35;
        border: 0;
        border-radius: 10px;
        font-weight: 700;
    }

    [data-testid="stMetric"] {
        background: var(--kopi-paper);
        border: 1px solid var(--kopi-border);
        border-radius: 16px;
        padding: 1.1rem 1.15rem;
        box-shadow: 0 4px 16px rgba(35, 54, 43, 0.045);
    }

    [data-testid="stMetricLabel"] {
        color: var(--kopi-muted);
        font-weight: 600;
    }

    [data-testid="stMetricValue"] {
        color: var(--kopi-green);
        font-weight: 800;
    }

    [data-testid="stMetricDelta"] {
        color: var(--kopi-green-2);
    }

    div[data-testid="stVerticalBlock"] > div:has(> [data-testid="stPlotlyChart"]) {
        background: var(--kopi-paper);
        border: 1px solid var(--kopi-border);
        border-radius: 16px;
        padding: 0.5rem 0.65rem 0.1rem 0.65rem;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid var(--kopi-border);
        border-radius: 12px;
        overflow: hidden;
    }

    [data-testid="stTextInput"] input,
    [data-testid="stSelectbox"] div,
    [data-testid="stMultiSelect"] div {
        border-radius: 10px;
    }

    .kopi-brand {
        padding: 0.65rem 0.2rem 1.1rem 0.2rem;
        border-bottom: 1px solid rgba(255,255,255,0.16);
        margin-bottom: 1.1rem;
    }

    .kopi-brand-title {
        color: #FFF9EA;
        font-size: 1.55rem;
        font-weight: 850;
        letter-spacing: 0.03em;
        line-height: 1.1;
    }

    .kopi-brand-subtitle {
        color: #D7E4D9;
        font-size: 0.72rem;
        letter-spacing: 0.11em;
        margin-top: 0.42rem;
        text-transform: uppercase;
    }

    .kopi-hero {
        background: linear-gradient(115deg, #143B32 0%, #245B49 66%, #356B50 100%);
        border-radius: 22px;
        padding: 1.65rem 1.8rem;
        margin: 0.15rem 0 1.45rem 0;
        color: #FFF9EA;
        box-shadow: 0 10px 28px rgba(20, 59, 50, 0.13);
        position: relative;
        overflow: hidden;
    }

    .kopi-hero:after {
        content: "☕";
        position: absolute;
        right: 2.4rem;
        top: 0.45rem;
        font-size: 5.2rem;
        opacity: 0.13;
        transform: rotate(-12deg);
    }

    .kopi-eyebrow {
        color: #E6C987;
        font-size: 0.72rem;
        font-weight: 800;
        letter-spacing: 0.16em;
        text-transform: uppercase;
        margin-bottom: 0.45rem;
    }

    .kopi-hero h1 {
        color: #FFF9EA;
        font-size: clamp(1.65rem, 3vw, 2.35rem);
        line-height: 1.12;
        margin: 0;
        font-weight: 850;
    }

    .kopi-hero p {
        color: #E4ECE2;
        font-size: 0.98rem;
        margin: 0.65rem 0 0 0;
        max-width: 780px;
        line-height: 1.55;
    }

    .kopi-section-title {
        color: var(--kopi-green);
        font-size: 1.15rem;
        font-weight: 800;
        margin: 0.7rem 0 0.15rem 0;
    }

    .kopi-section-caption {
        color: var(--kopi-muted);
        font-size: 0.86rem;
        margin-bottom: 0.9rem;
    }

    .kopi-info-card {
        background: var(--kopi-paper);
        border: 1px solid var(--kopi-border);
        border-left: 4px solid var(--kopi-gold);
        border-radius: 13px;
        padding: 0.9rem 1rem;
        color: #40534A;
        line-height: 1.5;
        margin: 0.45rem 0 1rem 0;
    }

    .kopi-sidebar-note {
        background: rgba(255,255,255,0.08);
        border: 1px solid rgba(255,255,255,0.13);
        border-radius: 12px;
        padding: 0.8rem;
        color: #E8EFE7;
        font-size: 0.78rem;
        line-height: 1.5;
        margin-top: 1rem;
    }

    .kopi-footer {
        color: #7A867E;
        font-size: 0.75rem;
        text-align: center;
        border-top: 1px solid var(--kopi-border);
        margin-top: 2.5rem;
        padding-top: 1rem;
    }

    div.stDownloadButton > button {
        background: var(--kopi-green);
        color: white;
        border: 0;
        border-radius: 10px;
        font-weight: 700;
    }

    div.stDownloadButton > button:hover {
        background: var(--kopi-green-2);
        color: white;
    }

    @media (max-width: 700px) {
        .block-container {
            padding-top: 1rem;
            padding-left: 1rem;
            padding-right: 1rem;
        }
        .kopi-hero {
            padding: 1.2rem;
            border-radius: 16px;
        }
        .kopi-hero:after {
            right: 0.8rem;
            font-size: 3.5rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 2. KONEKSI DATABASE DAN FUNGSI BANTUAN
# ============================================================
def get_database_url():
    """Ambil URL Neon dari environment variable atau Streamlit Secrets."""
    database_url = os.getenv("DATAWAREHOUSE_URL")
    if database_url:
        return database_url

    try:
        return st.secrets["datawarehouse"]["url"]
    except Exception as exc:
        raise RuntimeError(
            "Koneksi database pusat belum dikonfigurasi. "
            "Tambahkan DATAWAREHOUSE_URL pada GitHub Actions "
            "atau [datawarehouse].url pada Streamlit Secrets."
        ) from exc


@st.cache_data(ttl=300, show_spinner=False)
def read_data(query, params=None):
    """Jalankan query baca ke Neon dan cache hasilnya selama 5 menit."""
    conn = None
    try:
        conn = psycopg2.connect(
            get_database_url(),
            connect_timeout=20,
            sslmode="require",
            application_name="KOPI_SUMUT_STREAMLIT",
        )
        with conn.cursor() as cur:
            cur.execute(query, params)
            columns = [description[0] for description in cur.description]
            rows = cur.fetchall()
        df = pd.DataFrame(rows, columns=columns)

        for column in df.columns:
            if column.startswith(("total_", "luas_", "hasil_", "produktivitas")):
                df[column] = pd.to_numeric(df[column], errors="coerce")
        return df
    finally:
        if conn is not None:
            conn.close()


def section_heading(title, caption=None):
    st.markdown(f'<div class="kopi-section-title">{title}</div>', unsafe_allow_html=True)
    if caption:
        st.markdown(f'<div class="kopi-section-caption">{caption}</div>', unsafe_allow_html=True)


def style_chart(fig, height=420):
    """Samakan gaya seluruh grafik agar konsisten dengan identitas aplikasi."""
    fig.update_layout(
        template="plotly_white",
        height=height,
        paper_bgcolor="#FFFEFA",
        plot_bgcolor="#FFFEFA",
        font=dict(family="Arial, sans-serif", color="#34483E", size=12),
        title=dict(font=dict(size=17, color="#173F35"), x=0.02, xanchor="left"),
        margin=dict(l=18, r=22, t=62, b=25),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            title_text="",
        ),
        hoverlabel=dict(bgcolor="#173F35", font_color="#FFFFFF"),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#EAEDE6", zeroline=False)
    fig.update_yaxes(showgrid=False, zeroline=False)
    return fig


def show_empty(message):
    st.info(message, icon="ℹ️")


def format_number(value, decimals=2):
    try:
        return f"{float(value):,.{decimals}f}"
    except (TypeError, ValueError):
        return "0"


# ============================================================
# 3. SIDEBAR DAN NAVIGASI
# ============================================================
MENU_OPTIONS = [
    "Dashboard Utama",
    "Statistik Kabupaten",
    "Statistik Kecamatan",
    "Data Kecamatan",
    "Peta Persebaran Kopi",
]

with st.sidebar:
    st.markdown(
        """
        <div class="kopi-brand">
            <div class="kopi-brand-title">☕ KOPI-SUMUT</div>
            <div class="kopi-brand-subtitle">Coffee Business Intelligence</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("**MENU UTAMA**")
    menu = st.radio(
        "Navigasi",
        MENU_OPTIONS,
        label_visibility="collapsed",
    )
    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    if st.button("↻  Muat Ulang Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()
    st.markdown(
        """
        <div class="kopi-sidebar-note">
            <b>SUMATERA UTARA</b><br>
            Informasi luas lahan dan produksi kopi dari tujuh kabupaten
            yang telah terintegrasi dalam satu Data Warehouse.
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        "<div style='height:20px'></div><div style='font-size:0.7rem;color:#C5D6C8'>KOPI-SUMUT • DATA TERINTEGRASI</div>",
        unsafe_allow_html=True,
    )


# ============================================================
# 4. HEADER UTAMA DAN STATUS DATA
# ============================================================
st.markdown(
    """
    <div class="kopi-hero">
        <div class="kopi-eyebrow">SUMATERA UTARA • COFFEE BUSINESS INTELLIGENCE</div>
        <h1>Kenali Potensi. Temukan Peluang.</h1>
        <p>
            Platform informasi luas lahan dan hasil produksi kopi untuk membantu
            perusahaan, investor, eksportir, dan pelaku usaha mengenali potensi wilayah.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

try:
    cek = read_data("SELECT COUNT(*) AS jumlah FROM public.produksi_pusat")
except Exception as exc:
    st.error(f"Tidak dapat membaca database pusat: {type(exc).__name__}: {exc}")
    st.stop()

if cek.empty or int(cek.iloc[0]["jumlah"]) == 0:
    st.warning("Belum terdapat data pada database pusat.")
    st.stop()

st.markdown(
    '<div class="kopi-info-card">☕ <b>Data terintegrasi:</b> '
    'Informasi disajikan berdasarkan data yang tersedia pada Data Warehouse KOPI-SUMUT. '
    'Gunakan menu di sebelah kiri untuk menjelajahi potensi setiap wilayah.</div>',
    unsafe_allow_html=True,
)


# ============================================================
# 5. DASHBOARD UTAMA
# ============================================================
if menu == "Dashboard Utama":
    summary = read_data(
        """
        SELECT
            COUNT(*) AS total_kecamatan,
            COUNT(DISTINCT kabupaten) AS total_kabupaten,
            COALESCE(SUM(luas_lahan), 0) AS total_luas,
            COALESCE(SUM(hasil_produksi), 0) AS total_produksi,
            MAX(updated_at) AS terakhir_update
        FROM public.produksi_pusat
        """
    )
    row = summary.iloc[0]

    section_heading(
        "Gambaran Umum Perkebunan Kopi",
        "Ringkasan data luas lahan dan hasil produksi dari seluruh wilayah yang terintegrasi.",
    )

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Kabupaten Terintegrasi", f'{int(row["total_kabupaten"]):,}')
    col2.metric("Kecamatan Tercatat", f'{int(row["total_kecamatan"]):,}')
    col3.metric("Total Luas Lahan", f'{format_number(row["total_luas"])} ha')
    col4.metric("Total Produksi", f'{format_number(row["total_produksi"])} ton')

    if pd.notna(row["terakhir_update"]):
        last_update = pd.to_datetime(row["terakhir_update"]).strftime("%d %B %Y, %H:%M")
        st.caption(f"Terakhir diperbarui berdasarkan data sumber: {last_update}")

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    left, right = st.columns([1.35, 1])

    with left:
        df_top = read_data(
            """
            SELECT nama_kecamatan, kabupaten, hasil_produksi
            FROM public.produksi_pusat
            ORDER BY hasil_produksi DESC NULLS LAST
            LIMIT 10
            """
        )
        if not df_top.empty:
            fig = px.bar(
                df_top.sort_values("hasil_produksi", ascending=True),
                x="hasil_produksi",
                y="nama_kecamatan",
                color="kabupaten",
                orientation="h",
                title="10 Kecamatan dengan Produksi Kopi Tertinggi",
                labels={
                    "hasil_produksi": "Produksi (ton)",
                    "nama_kecamatan": "Kecamatan",
                    "kabupaten": "Kabupaten",
                },
                color_discrete_sequence=["#245B49", "#C18B4A", "#6D9B75", "#8B6045", "#D6B56D", "#467A70", "#A9B78B"],
            )
            fig.update_layout(showlegend=False)
            fig.update_traces(marker_line_width=0, hovertemplate="%{y}<br>Produksi: %{x:,.2f} ton<extra></extra>")
            st.plotly_chart(style_chart(fig, 460), use_container_width=True)
        else:
            show_empty("Belum ada data produksi untuk ditampilkan.")

    with right:
        df_ringkas = read_data(
            """
            SELECT
                kabupaten,
                COALESCE(SUM(hasil_produksi), 0) AS total_produksi
            FROM public.produksi_pusat
            GROUP BY kabupaten
            ORDER BY total_produksi DESC
            """
        )
        if not df_ringkas.empty:
            fig_region = px.pie(
                df_ringkas,
                names="kabupaten",
                values="total_produksi",
                hole=0.62,
                title="Kontribusi Produksi per Kabupaten",
                color_discrete_sequence=["#173F35", "#39765C", "#76A47B", "#C18B4A", "#D6B56D", "#8B6045", "#A9B78B"],
            )
            fig_region.update_traces(
                textposition="inside",
                textinfo="percent",
                marker=dict(line=dict(color="#FFFEFA", width=2)),
                hovertemplate="%{label}<br>%{value:,.2f} ton<extra></extra>",
            )
            st.plotly_chart(style_chart(fig_region, 460), use_container_width=True)
        else:
            show_empty("Belum ada rekap kabupaten untuk ditampilkan.")

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    section_heading("Ringkasan per Kabupaten", "Bandingkan skala lahan dan produksi dari setiap kabupaten.")
    df_summary = read_data(
        """
        SELECT
            kabupaten,
            COUNT(*) AS jumlah_kecamatan,
            COALESCE(SUM(luas_lahan), 0) AS total_luas_lahan,
            COALESCE(SUM(hasil_produksi), 0) AS total_produksi
        FROM public.produksi_pusat
        GROUP BY kabupaten
        ORDER BY total_produksi DESC
        """
    )
    st.dataframe(
        df_summary.rename(columns={
            "kabupaten": "Kabupaten",
            "jumlah_kecamatan": "Jumlah Kecamatan",
            "total_luas_lahan": "Luas Lahan (ha)",
            "total_produksi": "Produksi (ton)",
        }),
        use_container_width=True,
        hide_index=True,
    )


# ============================================================
# 6. STATISTIK KABUPATEN
# ============================================================
elif menu == "Statistik Kabupaten":
    df_kabupaten = read_data(
        """
        SELECT
            kabupaten,
            COUNT(*) AS total_kecamatan,
            COALESCE(SUM(luas_lahan), 0) AS total_luas_lahan,
            COALESCE(SUM(hasil_produksi), 0) AS total_produksi,
            ROUND(
                COALESCE(SUM(hasil_produksi), 0)
                / NULLIF(SUM(luas_lahan), 0), 2
            ) AS produktivitas
        FROM public.produksi_pusat
        GROUP BY kabupaten
        ORDER BY total_produksi DESC
        """
    )

    section_heading(
        "Statistik Per Kabupaten",
        "Bandingkan luas lahan, hasil produksi, dan produktivitas antarwilayah.",
    )

    if df_kabupaten.empty:
        show_empty("Data statistik kabupaten tidak tersedia.")
    else:
        col1, col2, col3 = st.columns(3)
        col1.metric("Kabupaten", f'{len(df_kabupaten):,}')
        col2.metric("Luas Lahan", f'{df_kabupaten["total_luas_lahan"].sum():,.2f} ha')
        col3.metric("Produksi", f'{df_kabupaten["total_produksi"].sum():,.2f} ton')

        left, right = st.columns(2)
        with left:
            fig_luas = px.bar(
                df_kabupaten.sort_values("total_luas_lahan", ascending=True),
                x="total_luas_lahan",
                y="kabupaten",
                orientation="h",
                title="Luas Lahan Kopi per Kabupaten",
                labels={"total_luas_lahan": "Luas Lahan (ha)", "kabupaten": "Kabupaten"},
                color_discrete_sequence=["#39765C"],
            )
            fig_luas.update_traces(marker_line_width=0, hovertemplate="%{y}<br>Luas: %{x:,.2f} ha<extra></extra>")
            st.plotly_chart(style_chart(fig_luas, 430), use_container_width=True)

        with right:
            fig_prod = px.bar(
                df_kabupaten.sort_values("total_produksi", ascending=True),
                x="total_produksi",
                y="kabupaten",
                orientation="h",
                title="Hasil Produksi Kopi per Kabupaten",
                labels={"total_produksi": "Produksi (ton)", "kabupaten": "Kabupaten"},
                color_discrete_sequence=["#B77B43"],
            )
            fig_prod.update_traces(marker_line_width=0, hovertemplate="%{y}<br>Produksi: %{x:,.2f} ton<extra></extra>")
            st.plotly_chart(style_chart(fig_prod, 430), use_container_width=True)

        section_heading("Rekapitulasi Kabupaten", "Tabel ringkasan untuk membandingkan setiap wilayah.")
        st.dataframe(
            df_kabupaten.rename(columns={
                "kabupaten": "Kabupaten",
                "total_kecamatan": "Jumlah Kecamatan",
                "total_luas_lahan": "Luas Lahan (ha)",
                "total_produksi": "Produksi (ton)",
                "produktivitas": "Produktivitas (ton/ha)",
            }),
            use_container_width=True,
            hide_index=True,
        )


# ============================================================
# 7. STATISTIK KECAMATAN
# ============================================================
elif menu == "Statistik Kecamatan":
    df_kec_all = read_data(
        """
        SELECT nama_kecamatan, kabupaten, luas_lahan, hasil_produksi
        FROM public.produksi_pusat
        ORDER BY kabupaten, nama_kecamatan
        """
    )

    section_heading(
        "Statistik Per Kecamatan",
        "Telusuri peringkat produksi dan hubungan luas lahan dengan hasil produksi.",
    )

    if df_kec_all.empty:
        show_empty("Data statistik kecamatan tidak tersedia.")
    else:
        col1, col2 = st.columns([1.2, 1])
        with col1:
            pilihan = st.selectbox(
                "Pilih Kabupaten",
                ["Semua Kabupaten"] + sorted(df_kec_all["kabupaten"].dropna().unique().tolist()),
            )
        if pilihan == "Semua Kabupaten":
            df_kec = df_kec_all.copy()
        else:
            df_kec = df_kec_all[df_kec_all["kabupaten"] == pilihan].copy()

        max_top = max(1, min(50, len(df_kec)))
        with col2:
            top_n = st.slider(
                "Jumlah kecamatan pada peringkat",
                min_value=1,
                max_value=max_top,
                value=min(15, max_top),
            )

        col1, col2, col3 = st.columns(3)
        col1.metric("Kecamatan Ditampilkan", f'{len(df_kec):,}')
        col2.metric("Total Luas Lahan", f'{df_kec["luas_lahan"].sum():,.2f} ha')
        col3.metric("Total Produksi", f'{df_kec["hasil_produksi"].sum():,.2f} ton')

        df_top = df_kec.sort_values("hasil_produksi", ascending=False).head(top_n)
        left, right = st.columns(2)
        with left:
            fig_rank = px.bar(
                df_top.sort_values("hasil_produksi", ascending=True),
                x="hasil_produksi",
                y="nama_kecamatan",
                color="kabupaten",
                orientation="h",
                title=f"{top_n} Kecamatan dengan Produksi Tertinggi",
                labels={
                    "hasil_produksi": "Produksi (ton)",
                    "nama_kecamatan": "Kecamatan",
                    "kabupaten": "Kabupaten",
                },
                color_discrete_sequence=["#245B49", "#C18B4A", "#6D9B75", "#8B6045", "#D6B56D", "#467A70", "#A9B78B"],
            )
            fig_rank.update_layout(showlegend=False)
            fig_rank.update_traces(marker_line_width=0)
            st.plotly_chart(style_chart(fig_rank, 450), use_container_width=True)

        with right:
            df_scatter = df_kec[df_kec["luas_lahan"] > 0].copy()
            if not df_scatter.empty:
                fig_scatter = px.scatter(
                    df_scatter,
                    x="luas_lahan",
                    y="hasil_produksi",
                    color="kabupaten",
                    hover_name="nama_kecamatan",
                    title="Hubungan Luas Lahan dan Produksi",
                    labels={
                        "luas_lahan": "Luas Lahan (ha)",
                        "hasil_produksi": "Produksi (ton)",
                        "kabupaten": "Kabupaten",
                    },
                    color_discrete_sequence=["#245B49", "#C18B4A", "#6D9B75", "#8B6045", "#D6B56D", "#467A70", "#A9B78B"],
                )
                fig_scatter.update_traces(marker=dict(size=11, opacity=0.82, line=dict(width=1, color="#FFFFFF")))
                st.plotly_chart(style_chart(fig_scatter, 450), use_container_width=True)
            else:
                show_empty("Belum terdapat kecamatan dengan luas lahan di atas nol pada pilihan ini.")


# ============================================================
# 8. DATA KECAMATAN
# ============================================================
elif menu == "Data Kecamatan":
    df_data = read_data(
        """
        SELECT
            kode_daerah,
            nama_kecamatan,
            kabupaten,
            luas_lahan,
            hasil_produksi,
            updated_at
        FROM public.produksi_pusat
        ORDER BY kabupaten, kode_daerah
        """
    )

    section_heading(
        "Database Produksi Kopi per Kecamatan",
        "Cari, saring, dan unduh data luas lahan serta hasil produksi dari wilayah yang terintegrasi.",
    )

    if df_data.empty:
        show_empty("Data kecamatan tidak tersedia.")
    else:
        col1, col2 = st.columns([1.4, 1])
        with col1:
            search = st.text_input(
                "Cari kecamatan atau kode daerah",
                placeholder="Contoh: Sidikalang atau DAI-001",
            )
        with col2:
            kabupaten_pilih = st.selectbox(
                "Filter kabupaten",
                ["Semua Kabupaten"] + sorted(df_data["kabupaten"].dropna().astype(str).unique().tolist()),
            )

        sembunyikan_nol = st.checkbox(
            "Sembunyikan kecamatan dengan luas lahan 0 ha",
            value=False,
        )

        df_tampil = df_data.copy()
        if search.strip():
            mask = (
                df_tampil["nama_kecamatan"].astype(str).str.contains(search.strip(), case=False, na=False)
                | df_tampil["kode_daerah"].astype(str).str.contains(search.strip(), case=False, na=False)
            )
            df_tampil = df_tampil[mask]

        if kabupaten_pilih != "Semua Kabupaten":
            df_tampil = df_tampil[df_tampil["kabupaten"] == kabupaten_pilih]

        if sembunyikan_nol:
            df_tampil = df_tampil[df_tampil["luas_lahan"] > 0]

        metric1, metric2, metric3 = st.columns(3)
        metric1.metric("Baris Ditemukan", f"{len(df_tampil):,}")
        metric2.metric("Total Luas Lahan", f'{df_tampil["luas_lahan"].sum():,.2f} ha')
        metric3.metric("Total Produksi", f'{df_tampil["hasil_produksi"].sum():,.2f} ton')
        st.caption(f"Menampilkan {len(df_tampil):,} dari {len(df_data):,} data kecamatan.")

        display_df = df_tampil.rename(columns={
            "kode_daerah": "Kode Daerah",
            "nama_kecamatan": "Kecamatan",
            "kabupaten": "Kabupaten",
            "luas_lahan": "Luas Lahan (ha)",
            "hasil_produksi": "Produksi (ton)",
            "updated_at": "Diperbarui",
        })
        st.dataframe(display_df, use_container_width=True, hide_index=True)

        csv_data = display_df.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "⬇  Unduh data yang ditampilkan (CSV)",
            data=csv_data,
            file_name="data_kopi_sumatera_utara.csv",
            mime="text/csv",
        )


# ============================================================
# 9. PETA PERSEBARAN KOPI
# ============================================================
elif menu == "Peta Persebaran Kopi":
    section_heading(
        "Peta Persebaran Kopi Sumatera Utara",
        "Gambaran lokasi representatif kabupaten dan besaran produksi kopi berdasarkan data yang terintegrasi.",
    )

    # Koordinat ini merupakan titik representatif/perkiraan pusat kabupaten,
    # bukan koordinat kebun atau batas administratif resmi.
    koordinat_kabupaten = {
        "Karo": (3.10, 98.50),
        "Dairi": (2.75, 98.25),
        "Humbang Hasundutan": (2.27, 98.50),
        "Tapanuli Utara": (2.02, 99.05),
        "Tapanuli Selatan": (1.55, 99.27),
        "Simalungun": (2.95, 99.00),
        "Mandailing Natal": (0.80, 99.45),
    }

    df_peta = read_data(
        """
        SELECT
            kabupaten,
            COUNT(*) AS total_kecamatan,
            COALESCE(SUM(luas_lahan), 0) AS total_luas_lahan,
            COALESCE(SUM(hasil_produksi), 0) AS total_produksi
        FROM public.produksi_pusat
        GROUP BY kabupaten
        ORDER BY total_produksi DESC
        """
    )

    df_peta["latitude"] = df_peta["kabupaten"].map(
        lambda name: koordinat_kabupaten.get(name, (None, None))[0]
    )
    df_peta["longitude"] = df_peta["kabupaten"].map(
        lambda name: koordinat_kabupaten.get(name, (None, None))[1]
    )
    tidak_terpetakan = df_peta[df_peta["latitude"].isna()]["kabupaten"].tolist()
    df_peta = df_peta.dropna(subset=["latitude", "longitude"])

    if df_peta.empty:
        show_empty("Data persebaran kopi tidak tersedia.")
    else:
        col1, col2, col3 = st.columns(3)
        col1.metric("Kabupaten Terpetakan", f"{len(df_peta):,}")
        col2.metric("Total Luas Lahan", f'{df_peta["total_luas_lahan"].sum():,.2f} ha')
        col3.metric("Total Produksi", f'{df_peta["total_produksi"].sum():,.2f} ton')

        df_peta["ukuran"] = (df_peta["total_produksi"].clip(lower=0) ** 0.5 * 300).clip(lower=80)

        st.markdown("### Peta produksi per kabupaten")
        st.map(
            df_peta,
            latitude="latitude",
            longitude="longitude",
            size="ukuran",
            zoom=6,
        )
        st.caption(
            "Ukuran titik menggambarkan besaran produksi. Titik pada peta merupakan "
            "perkiraan lokasi representatif pusat kabupaten, bukan lokasi kebun secara persis."
        )

        if tidak_terpetakan:
            st.warning("Kabupaten yang belum memiliki titik pada peta: " + ", ".join(tidak_terpetakan))

        section_heading("Rincian potensi wilayah", "Ringkasan luas lahan dan produksi pada kabupaten yang terpetakan.")
        st.dataframe(
            df_peta[["kabupaten", "total_kecamatan", "total_luas_lahan", "total_produksi"]].rename(columns={
                "kabupaten": "Kabupaten",
                "total_kecamatan": "Jumlah Kecamatan",
                "total_luas_lahan": "Luas Lahan (ha)",
                "total_produksi": "Produksi (ton)",
            }),
            use_container_width=True,
            hide_index=True,
        )


# ============================================================
# 10. FOOTER
# ============================================================
st.markdown(
    """
    <div class="kopi-footer">
        <b>KOPI-SUMUT</b> · Sistem Informasi Potensi Perkebunan Kopi Sumatera Utara<br>
        Informasi disajikan berdasarkan data yang tersedia pada Data Warehouse.
    </div>
    """,
    unsafe_allow_html=True,
)
