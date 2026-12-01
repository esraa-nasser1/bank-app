"""Bank Marketing Campaign dashboard: Portuguese bank telemarketing, 2008 - 2010.

Data: UCI Bank Marketing dataset (Moro et al., 2011), CC BY 4.0.
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

st.set_page_config(page_title="Bank Marketing BI Dashboard", page_icon="🏦", layout="wide")

DATA = Path(__file__).parent / "data" / "bank_marketing.csv"

MONTHS = ["jan", "feb", "mar", "apr", "may", "jun",
          "jul", "aug", "sep", "oct", "nov", "dec"]


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA, sep=";")
    df["Subscribed"] = df["y"].map({"yes": "Subscribed", "no": "Not subscribed"})
    df["month"] = pd.Categorical(df["month"], categories=MONTHS, ordered=True)
    return df


def pct_delta(cur: float, base: float):
    if base and base > 0:
        return f"{(cur - base) / base * 100:+.1f}% vs all campaigns"
    return None


df = load_data()

# ---------------- Sidebar filters ----------------
st.sidebar.header("Filters")
jobs = sorted(df["job"].unique())
sel_jobs = st.sidebar.multiselect("Job", jobs, default=jobs)
channels = sorted(df["contact"].unique())
sel_channels = st.sidebar.multiselect("Contact channel", channels, default=channels)
sel_months = st.sidebar.multiselect("Campaign month", MONTHS, default=MONTHS)
age_min, age_max = int(df["age"].min()), int(df["age"].max())
age_range = st.sidebar.slider("Age range", age_min, age_max, (age_min, age_max))

st.title("🏦 Bank Marketing Campaign Dashboard")
st.caption("Direct phone campaigns of a Portuguese bank, 2008 - 2010. Source: UCI Bank Marketing dataset, Moro et al., 2011 (CC BY 4.0).")

d = df[
    df["job"].isin(sel_jobs)
    & df["contact"].isin(sel_channels)
    & df["month"].isin(sel_months)
    & df["age"].between(*age_range)
]

if d.empty:
    st.warning("No records match the current filters. Widen the filters to see data.")
    st.stop()

# ---------------- KPIs ----------------
rate = d["y"].eq("yes").mean() * 100
base_rate = df["y"].eq("yes").mean() * 100
avg_bal = d["balance"].mean()
avg_dur = d["duration"].mean()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Contacts", f"{len(d):,}", pct_delta(len(d), len(df)))
k2.metric("Subscription rate", f"{rate:.1f}%", pct_delta(rate, base_rate))
k3.metric("Avg balance (EUR)", f"€{avg_bal:,.0f}", pct_delta(avg_bal, df["balance"].mean()))
k4.metric("Avg call duration (s)", f"{avg_dur:,.0f}", pct_delta(avg_dur, df["duration"].mean()))

# ---------------- Automated insight ----------------
seg = d.groupby("job")["y"].agg(rate=lambda s: s.eq("yes").mean(), n="size")
seg = seg[seg["n"] >= 300]
best_job = seg["rate"].idxmax() if not seg.empty else "n/a"
best_job_rate = seg["rate"].max() * 100 if not seg.empty else 0.0

mseg = d.groupby("month", observed=False)["y"].agg(rate=lambda s: s.eq("yes").mean(), n="size")
mseg = mseg[mseg["n"] >= 200]
best_month = mseg["rate"].idxmax() if not mseg.empty else "n/a"
best_month_rate = mseg["rate"].max() * 100 if not mseg.empty else 0.0

dur_yes = d.loc[d["y"] == "yes", "duration"].median()
dur_no = d.loc[d["y"] == "no", "duration"].median()

st.info(
    f"**Automated insight:** in the current selection, **{best_job}** clients convert best "
    f"({best_job_rate:.1f}% subscription rate) and **{best_month}** is the strongest month "
    f"({best_month_rate:.1f}%). Successful calls last a median of {dur_yes:.0f}s vs {dur_no:.0f}s "
    f"for unsuccessful ones, so keeping the client on the line is the strongest conversion signal."
)

# ---------------- Charts ----------------
c1, c2 = st.columns(2)

with c1:
    job_stats = (
        d.groupby("job")["y"]
        .agg(rate=lambda s: s.eq("yes").mean() * 100, n="size")
        .reset_index()
        .sort_values("rate")
    )
    fig = px.bar(
        job_stats, x="rate", y="job", orientation="h",
        labels={"rate": "Subscription rate (%)", "job": "Job"},
        title="Subscription rate by job", color="rate", color_continuous_scale="Blues",
    )
    fig.update_layout(coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

with c2:
    mstats = (
        d.groupby("month", observed=False)["y"]
        .agg(contacts="size", rate=lambda s: s.eq("yes").mean() * 100)
        .reindex(MONTHS)
        .reset_index()
    )
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_bar(x=mstats["month"], y=mstats["contacts"], name="Contacts",
                marker_color="#1F6FEB", opacity=0.35)
    fig.add_trace(
        go.Scatter(x=mstats["month"], y=mstats["rate"], name="Rate (%)",
                   mode="lines+markers", line=dict(color="#0F172A")),
        secondary_y=True,
    )
    fig.update_yaxes(title_text="Contacts", secondary_y=False)
    fig.update_yaxes(title_text="Subscription rate (%)", secondary_y=True)
    fig.update_layout(title="Contacts and subscription rate by month",
                      legend=dict(orientation="h"))
    st.plotly_chart(fig, use_container_width=True)

c3, c4 = st.columns(2)

with c3:
    fig = px.histogram(
        d, x="age", color="Subscribed", nbins=40, barmode="overlay", opacity=0.7,
        title="Age distribution by outcome", labels={"age": "Age"},
    )
    st.plotly_chart(fig, use_container_width=True)

with c4:
    piv = (
        d.groupby(["education", "job"])["y"]
        .agg(lambda s: s.eq("yes").mean() * 100)
        .unstack()
        .round(1)
    )
    fig = px.imshow(
        piv, text_auto=True, color_continuous_scale="Blues",
        title="Subscription rate (%) by education and job", aspect="auto",
    )
    st.plotly_chart(fig, use_container_width=True)

sample = d.sample(min(len(d), 5000), random_state=42)
fig = px.scatter(
    sample, x="duration", y="balance", color="Subscribed", opacity=0.5,
    title="Call duration vs balance (sample of 5,000 calls)",
    labels={"duration": "Call duration (s)", "balance": "Balance (EUR)"},
)
st.plotly_chart(fig, use_container_width=True)

# ---------------- Download ----------------
st.download_button(
    "⬇️ Download filtered data (CSV)",
    d.to_csv(index=False).encode("utf-8"),
    file_name="bank_marketing_filtered.csv",
    mime="text/csv",
)
