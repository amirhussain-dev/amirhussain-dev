import io
from pathlib import Path
import zipfile
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Metric Garden", layout="wide")
root = Path(__file__).parent
st.title("Metric Garden")
st.caption("Explore totals, compare groups and track changes over time.")
side = st.sidebar
side.header("Data source")
upload = side.file_uploader("UTF-8 CSV", type="csv")
if upload is None:
    st.info("Showing fictional retail sales in BDT. Upload a CSV to explore your own data.")
try:
    raw = pd.read_csv(upload or root/"sample.csv", dtype=str, keep_default_na=False,
                      sep=None, engine="python", encoding="utf-8-sig")
except Exception as exc:
    st.error(f"Could not read CSV. {exc}")
    st.stop()
df = raw.apply(lambda col: col.str.strip()).replace("", pd.NA).dropna(how="all")
if side.checkbox("Remove identical rows", value=False):
    df = df.drop_duplicates()

def numeric(col):
    clean = col.str.replace(r"^[৳$€£]\s*", "", regex=True)
    grouped = clean.str.fullmatch(r"[+-]?\d{1,3}(,\d{3})+(\.\d+)?", na=False)
    clean = clean.where(~grouped, clean.str.replace(",", "", regex=False))
    return pd.to_numeric(clean, errors="coerce").replace([float("inf"), -float("inf")], float("nan"))

numbers = {key: numeric(df[key]) for key in df}
options = [key for key in df if numbers[key].notna().any()]
if not options:
    st.warning("Include at least one numeric value in your CSV.")
    st.stop()
metric = side.selectbox("Sum of", options, index=options.index("Sales") if "Sales" in options else 0)
cols = [key for key in df if key != metric]
dates = [key for key in cols if "date" in key.lower()]
date = side.selectbox("Date column", [None]+cols, index=cols.index(dates[0])+1 if dates else 0)
groups = [key for key in cols if key != date]
group = side.selectbox("Group by", [None]+groups, index=int(bool(groups)))
df[metric] = numbers[metric]
invalid = df[metric].isna().sum()
st.caption(f"{len(raw):,} source rows · {len(raw)-len(df):,} blank or duplicate rows removed · {invalid:,} missing or invalid amounts excluded")
df = df.dropna(subset=[metric])
if group:
    df[group] = df[group].fillna("(Missing)")
    selected = side.multiselect("Include groups · empty selects all", sorted(df[group].unique()))
    if selected:
        df = df[df[group].isin(selected)]
if date:
    parsed = pd.to_datetime(df[date], errors="coerce", format="mixed", utc=True)
    if parsed.isna().any():
        st.warning(f"{parsed.isna().sum()} rows excluded for invalid dates. Choose None to include them.")
    df = df.assign(**{date: parsed.dt.tz_localize(None)}).dropna(subset=[date])
    if len(df):
        bounds = side.date_input("Period", (df[date].min().date(), df[date].max().date()))
        if len(bounds)==2:
            df = df[df[date].dt.date.between(*bounds)]
if df.empty:
    st.warning("No matching rows. Adjust filters or column choices.")
    st.stop()
for slot, label, value in zip(st.columns(3), ["Total "+metric, "Average per row", "Rows"],
                              [f"{df[metric].sum():,.2f}", f"{df[metric].mean():,.2f}", f"{len(df):,}"]):
    slot.metric(label, value, border=True)
left, right = st.columns([3,2])
with left:
    if date:
        freq = st.radio("Trend", ["Daily","Weekly","Monthly"], horizontal=True)
        series = df.resample({"Daily":"D","Weekly":"W-MON","Monthly":"MS"}[freq], on=date)[metric].sum(min_count=1)
        fig = px.line(x=series.index, y=series.values, markers=True, labels={"x":date,"y":metric})
        st.caption(f"Highest period · {series.idxmax():%d %b %Y} · {series.max():,.2f}")
    else:
        fig = px.histogram(df, x=metric)
    st.plotly_chart(fig.update_traces(marker_color="#078572").update_layout(colorway=["#078572"]))
with right:
    if group:
        sums = df.groupby(group)[metric].sum().nlargest(10)
        st.subheader("Top groups")
        st.caption(f"{sums.index[0]} leads with {sums.iloc[0]:,.2f} in {metric}.")
        fig = px.bar(x=sums.values[::-1], y=sums.index[::-1], orientation="h", labels={"x":metric,"y":group})
        st.plotly_chart(fig.update_traces(marker_color="#5462bc").update_yaxes(type="category"))
    else:
        st.dataframe(df[metric].describe())
st.subheader("Filtered records")
st.dataframe(df, hide_index=True)
st.download_button("Download filtered CSV", df.to_csv(index=False).encode("utf-8-sig"), "filtered.csv")
buf = io.BytesIO()
with zipfile.ZipFile(buf,"w",zipfile.ZIP_DEFLATED) as archive:
    for name in ["app.py","sample.csv","requirements.txt","README.md","test_app.py"]:
        archive.write(root/name,name)
side.download_button("Download project source", buf.getvalue(), "metric-garden.zip")
