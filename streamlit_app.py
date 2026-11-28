"""Telco Churn Explorer: dasbor untuk memahami siapa yang berhenti berlangganan."""
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

CSV_NAME = "WA_Fn-UseC_-Telco-Customer-Churn.csv"
BASE_DIR = Path(__file__).resolve().parent
# Cari CSV di folder data/ atau di folder yang sama dengan skrip ini
DATA_PATH = next((p for p in (BASE_DIR / "data" / CSV_NAME, BASE_DIR / CSV_NAME)
                  if p.exists()), None)
SEGMENTS = {
    "Kontrak": "Contract",
    "Layanan internet": "InternetService",
    "Metode pembayaran": "PaymentMethod",
    "Kelompok masa langganan (bulan)": "TenureGroup",
    "Tagihan tanpa kertas": "PaperlessBilling",
    "Dukungan teknis": "TechSupport",
    "Pensiunan/Senior": "SeniorCitizen",
}

st.set_page_config(page_title="Telco Churn Explorer",
                   page_icon=":material/analytics:", layout="wide")


@st.cache_data
def load_data(path):
    """Baca CSV, bersihkan, dan tambah kolom bantu."""
    df = pd.read_csv(path)
    # 11 baris punya TotalCharges kosong (pelanggan baru, tenure 0)
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce").fillna(0)
    df["ChurnFlag"] = (df["Churn"] == "Yes").astype(int)
    df["SeniorCitizen"] = df["SeniorCitizen"].map({0: "Tidak", 1: "Ya"})
    df["TenureGroup"] = pd.cut(df["tenure"], bins=[-1, 12, 24, 48, 72],
                               labels=["0-12", "13-24", "25-48", "49-72"]).astype(str)
    return df


def apply_filters(df):
    """Tampilkan filter di sidebar dan kembalikan data yang terfilter."""
    with st.sidebar:
        st.header("Filter pelanggan")
        contracts = sorted(df["Contract"].unique())
        internet = sorted(df["InternetService"].unique())
        sel_contract = st.multiselect("Kontrak", contracts, default=contracts)
        sel_internet = st.multiselect("Layanan internet", internet, default=internet)
        tenure = st.slider("Masa langganan (bulan)", 0, 72, (0, 72))
        lo, hi = float(df["MonthlyCharges"].min()), float(df["MonthlyCharges"].max())
        charges = st.slider("Tagihan bulanan ($)", lo, hi, (lo, hi))
    mask = (
        df["Contract"].isin(sel_contract)
        & df["InternetService"].isin(sel_internet)
        & df["tenure"].between(*tenure)
        & df["MonthlyCharges"].between(*charges)
    )
    return df[mask]


def churn_by_segment(df, column):
    """Hitung jumlah pelanggan dan tingkat churn per kategori."""
    g = df.groupby(column).agg(Pelanggan=("ChurnFlag", "size"),
                               Churn=("ChurnFlag", "sum")).reset_index()
    g["TingkatChurn"] = g["Churn"] / g["Pelanggan"] * 100
    return g


def segment_chart(summary, column, overall):
    """Bar chart tingkat churn per segmen dengan garis rata-rata keseluruhan."""
    base = alt.Chart(summary)
    bars = base.mark_bar().encode(
        x=alt.X(f"{column}:N", sort="-y", title=None),
        y=alt.Y("TingkatChurn:Q", title="Tingkat churn (%)"),
        color=alt.Color("TingkatChurn:Q", legend=None,
                        scale=alt.Scale(scheme="orangered")),
        tooltip=[alt.Tooltip(f"{column}:N", title="Kategori"),
                 alt.Tooltip("Pelanggan:Q", title="Pelanggan"),
                 alt.Tooltip("Churn:Q", title="Churn"),
                 alt.Tooltip("TingkatChurn:Q", title="Tingkat churn (%)", format=".1f")],
    )
    rule = alt.Chart(pd.DataFrame({"y": [overall]})).mark_rule(
        strokeDash=[6, 4], color="gray").encode(y="y:Q")
    return (bars + rule).properties(height=380)


def main():
    st.title("Telco Churn Explorer")
    st.caption("Temukan segmen pelanggan mana yang paling sering berhenti berlangganan "
               "agar strategi retensi bisa difokuskan.")

    if DATA_PATH is None:
        st.error(f"File `{CSV_NAME}` tidak ditemukan di repository. "
                 "Letakkan di folder `data/` atau di folder yang sama dengan `streamlit_app.py`.")
        st.stop()

    df = apply_filters(load_data(DATA_PATH))
    if df.empty:
        st.warning("Tidak ada pelanggan yang sesuai filter. Longgarkan filter di sidebar.")
        st.stop()

    overall = df["ChurnFlag"].mean() * 100
    lost = df.loc[df["ChurnFlag"] == 1, "MonthlyCharges"].sum()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Pelanggan", f"{len(df):,}")
    c2.metric("Tingkat churn", f"{overall:.1f}%")
    c3.metric("Rata-rata tagihan bulanan", f"${df['MonthlyCharges'].mean():.2f}")
    c4.metric("Pendapatan bulanan hilang", f"${lost:,.0f}")

    tab1, tab2, tab3 = st.tabs(["Churn per segmen", "Profil numerik", "Data"])

    with tab1:
        label = st.selectbox("Bandingkan berdasarkan", list(SEGMENTS))
        column = SEGMENTS[label]
        summary = churn_by_segment(df, column)
        st.altair_chart(segment_chart(summary, column, overall))
        st.caption("Garis putus-putus = tingkat churn rata-rata pada data terfilter.")
        top = summary.sort_values("TingkatChurn", ascending=False).iloc[0]
        st.info(f"Segmen dengan churn tertinggi: **{top[column]}** "
                f"({top['TingkatChurn']:.1f}% dari {int(top['Pelanggan']):,} pelanggan).")
        st.dataframe(summary.rename(columns={column: label, "TingkatChurn": "Tingkat churn (%)"})
                     .round(1), hide_index=True)

    with tab2:
        metric = st.radio("Variabel", ["tenure", "MonthlyCharges", "TotalCharges"],
                          horizontal=True)
        box = alt.Chart(df).mark_boxplot(extent="min-max").encode(
            x=alt.X("Churn:N", title="Berhenti berlangganan?"),
            y=alt.Y(f"{metric}:Q", title=metric),
            color=alt.Color("Churn:N", legend=None),
        ).properties(height=380)
        st.altair_chart(box)
        st.dataframe(df.groupby("Churn")[metric].describe().round(2))

    with tab3:
        st.dataframe(df.drop(columns=["ChurnFlag"]), hide_index=True)
        st.download_button("Unduh data terfilter (CSV)",
                           df.drop(columns=["ChurnFlag"]).to_csv(index=False),
                           file_name="telco_churn_filtered.csv", mime="text/csv")


main()
