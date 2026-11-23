import sqlite3
from pathlib import Path
import numpy as np
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns

from src.config import DB_PATH
from main import run_pipeline

st.set_page_config(page_title="Currency Exchange Analytics", page_icon="💱", layout="wide")
st.title("💱 Major Currency Exchange Rate Analysis")
st.caption("Two-year historical EUR reference rates | Frankfurter API · ECB provider")

@st.cache_data(ttl=300)
def read_data(db_path):
    if not Path(db_path).exists():
        return pd.DataFrame()
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(
            "SELECT date, base, quote, rate FROM rates ORDER BY date",
            conn, parse_dates=["date"]
        )

df = read_data(DB_PATH)
if df.empty:
    st.warning("No database found yet. Run the ETL pipeline to download and load the historical data.")
    if st.button("Run ETL pipeline now", type="primary"):
        with st.spinner("Downloading, validating and loading ECB reference rates..."):
            try:
                run_pipeline()
                st.cache_data.clear()
                st.rerun()
            except Exception as exc:
                st.error(f"Pipeline failed: {exc}")
    st.stop()

df["date"] = pd.to_datetime(df["date"])
quotes = sorted(df["quote"].unique())
min_date, max_date = df["date"].min().date(), df["date"].max().date()

with st.sidebar:
    st.header("Filters")
    selected = st.multiselect("Currencies", quotes, default=quotes)
    date_range = st.date_input("Date range", value=(min_date, max_date),
                               min_value=min_date, max_value=max_date)
    st.caption("Rates show units of the selected currency per 1 EUR.")

if len(date_range) == 2:
    start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
    view = df[(df.date >= start) & (df.date <= end) & df.quote.isin(selected)].copy()
else:
    view = df[df.quote.isin(selected)].copy()

if view.empty:
    st.info("No observations match the selected filters.")
    st.stop()

wide = view.pivot_table(index="date", columns="quote", values="rate").sort_index()
returns = wide.pct_change(fill_method=None) * 100

k1, k2, k3, k4 = st.columns(4)
k1.metric("Observations", f"{len(view):,}")
k2.metric("Currencies", f"{view.quote.nunique()}")
k3.metric("First observation", str(view.date.min().date()))
k4.metric("Last observation", str(view.date.max().date()))

st.subheader("Currency performance comparison (indexed to 100)")
st.caption(
    "Each currency starts at 100 on its first available date. "
    "This removes the scale difference between JPY and the other currencies "
    "so their percentage movements can be compared."
)
indexed = wide.apply(lambda column: (column / column.dropna().iloc[0]) * 100)
fig, ax = plt.subplots(figsize=(12, 5))
for col in indexed.columns:
    ax.plot(indexed.index, indexed[col], label=col, linewidth=1.6)
ax.axhline(100, linestyle="--", linewidth=1, alpha=.6)
ax.set_ylabel("Index (100 = starting value)")
ax.set_xlabel("Date")
ax.grid(alpha=.25)
ax.legend(ncol=6)
fig.tight_layout()
st.pyplot(fig)
plt.close(fig)

with st.expander("View actual exchange-rate levels"):
    st.caption("Actual units of each selected currency per 1 EUR. Different currencies have different scales.")
    fig, ax = plt.subplots(figsize=(12, 4))
    for col in wide.columns:
        ax.plot(wide.index, wide[col], label=col, linewidth=1.3)
    ax.set_ylabel("Units per EUR")
    ax.set_xlabel("Date")
    ax.grid(alpha=.25)
    ax.legend(ncol=6)
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

left, right = st.columns(2)
with left:
    st.subheader("Volatility comparison")
    volatility = returns.std().dropna().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(8, 4))
    volatility.plot(kind="bar", ax=ax)
    ax.set_ylabel("Daily return standard deviation (%)")
    ax.set_xlabel("Currency")
    ax.grid(axis="y", alpha=.25)
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
with right:
    st.subheader("Exchange-rate distributions")
    fig, ax = plt.subplots(figsize=(8, 4))
    sns.boxplot(data=view, x="quote", y="rate", ax=ax)
    ax.set_xlabel("Currency")
    ax.set_ylabel("Rate per EUR")
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

st.subheader("Correlation of daily percentage changes")
corr = returns.corr()
if not corr.empty:
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.heatmap(corr, annot=True, cmap="coolwarm", center=0, vmin=-1, vmax=1,
                fmt=".2f", ax=ax)
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
else:
    st.info("Not enough overlapping observations for correlation.")

st.subheader("Monthly and quarterly analysis")
st.caption(
    "To compare currencies fairly despite different numerical scales, "
    "each currency is indexed to 100 at its first available month or quarter. "
    "The tables below retain the actual average exchange rates."
)
view["month"] = view.date.dt.to_period("M").astype(str)
view["quarter"] = view.date.dt.to_period("Q").astype(str)
monthly = view.groupby(["month", "quote"], as_index=False)["rate"].mean()
quarterly = view.groupby(["quarter", "quote"], as_index=False)["rate"].mean()

monthly_wide = monthly.pivot(index="month", columns="quote", values="rate").sort_index()
quarterly_wide = quarterly.pivot(index="quarter", columns="quote", values="rate").sort_index()
monthly_indexed = monthly_wide.divide(monthly_wide.ffill().bfill().iloc[0]).multiply(100)
quarterly_indexed = quarterly_wide.divide(quarterly_wide.ffill().bfill().iloc[0]).multiply(100)

tab1, tab2 = st.tabs(["Monthly movement (index = 100)", "Quarterly movement (index = 100)"])
with tab1:
    st.line_chart(monthly_indexed, y_label="Index (first available month = 100)")
    with st.expander("View actual monthly average rates"):
        st.dataframe(monthly_wide, use_container_width=True)
with tab2:
    st.line_chart(quarterly_indexed, y_label="Index (first available quarter = 100)")
    with st.expander("View actual quarterly average rates"):
        st.dataframe(quarterly_wide, use_container_width=True)

st.subheader("Highest and lowest observed rates")
extremes = view.loc[view.groupby("quote")["rate"].agg(["idxmin", "idxmax"]).stack().unique()]
extremes = extremes.sort_values(["quote", "date"])
st.dataframe(extremes[["date", "quote", "rate"]], use_container_width=True, hide_index=True)

st.subheader("Outlier screening")
st.caption("IQR rule applied separately to each currency's daily percentage changes.")
outlier_rows = []
for currency in returns.columns:
    series = returns[currency].dropna()
    if series.empty:
        continue
    q1, q3 = series.quantile([.25, .75])
    iqr = q3 - q1
    mask = (series < q1 - 1.5 * iqr) | (series > q3 + 1.5 * iqr)
    for date, change in series[mask].items():
        outlier_rows.append({"date": date.date(), "currency": currency,
                             "daily_change_pct": round(float(change), 4)})
outliers = pd.DataFrame(outlier_rows)
if outliers.empty:
    st.success("No outliers detected by the IQR rule in the selected period.")
else:
    st.dataframe(outliers.sort_values("date", ascending=False),
                 use_container_width=True, hide_index=True)

with st.expander("View filtered source data"):
    st.dataframe(view[["date", "base", "quote", "rate"]].sort_values("date", ascending=False),
                 use_container_width=True, hide_index=True)
    st.download_button("Download filtered CSV",
                       view[["date", "base", "quote", "rate"]].to_csv(index=False),
                       file_name="currency_rates_filtered.csv", mime="text/csv")

st.caption("Source: Frankfurter API, ECB provider. Reference rates are not executable Forex bid/ask quotes.")
