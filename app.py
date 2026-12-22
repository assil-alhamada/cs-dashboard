import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="CS Dashboard", layout="wide")

REQUIRED = ["Date", "Channel", "Agent", "Reason", "Reply_min", "Handle_min", "CSAT"]


def load(file):
    try:
        df = pd.read_csv(file, sep=None, engine="python", encoding="utf-8-sig")
    except Exception:
        raise ValueError("Save it as CSV UTF-8 and make sure it is not empty.")
    df.columns = df.columns.str.strip()
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError("Missing columns: " + ", ".join(missing))
    df["Date"] = pd.to_datetime(df["Date"], format="ISO8601", errors="coerce")
    for c in ["Reply_min", "Handle_min", "CSAT"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    clean = df.dropna(subset=REQUIRED)
    clean = clean[clean["CSAT"].between(1, 5)].copy()
    if clean.empty:
        raise ValueError("No valid rows found. Dates must look like 2026-12-31 and CSAT must be 1 to 5.")
    return clean, len(df) - len(clean)


st.title("Customer Service Dashboard")

st.sidebar.header("Your data")
upload = st.sidebar.file_uploader("Upload a CSV", type="csv")
st.sidebar.caption("Do not upload customer names, phone numbers or confidential company data.")
with open("tickets.csv", "rb") as f:
    st.sidebar.download_button("Download example CSV", f.read(), "example_tickets.csv", "text/csv")

try:
    df, skipped = load(upload or "tickets.csv")
except ValueError as e:
    st.error(f"This file could not be used. {e}")
    st.write("The CSV needs these columns: " + ", ".join(REQUIRED))
    st.write("Download the example CSV from the sidebar to see the format.")
    st.stop()

if upload:
    st.caption(f"Showing your file: {upload.name}")
else:
    st.caption("Sample data, randomly generated. Upload your own CSV from the sidebar.")
if skipped:
    st.warning(f"{skipped} rows were skipped because of missing or invalid values.")

st.sidebar.header("Filters")
channels = sorted(df["Channel"].astype(str).unique())
picked = st.sidebar.multiselect("Channel", channels, default=channels)
first, last = df["Date"].min().date(), df["Date"].max().date()
dates = (first, last)
if first < last:
    dates = st.sidebar.slider("Dates", first, last, (first, last))
sla = st.sidebar.number_input("SLA target (minutes)", min_value=1, value=60)

data = df[
    df["Channel"].astype(str).isin(picked)
    & (df["Date"].dt.date >= dates[0])
    & (df["Date"].dt.date <= dates[1])
].copy()
data["Satisfied"] = data["CSAT"] >= 4
data["In_SLA"] = data["Reply_min"] <= sla

if data.empty:
    st.warning("No tickets match these filters.")
    st.stop()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Tickets", f"{len(data):,}")
c2.metric("CSAT", f"{data['Satisfied'].mean():.0%}")
c3.metric("Avg handle time", f"{data['Handle_min'].mean():.1f} min")
c4.metric("Within SLA", f"{data['In_SLA'].mean():.0%}")

by_channel = data.groupby("Channel", as_index=False).agg(
    Tickets=("Channel", "size"),
    CSAT=("Satisfied", "mean"),
    Reply=("Reply_min", "mean"),
    SLA=("In_SLA", "mean"),
)
enough = by_channel[by_channel["Tickets"] >= 30]
if len(enough) > 1:
    low = enough.loc[enough["CSAT"].idxmin()]
    st.info(
        f"Lowest CSAT: {low['Channel']} at {low['CSAT']:.0%}, "
        f"with an average reply time of {low['Reply']:.0f} min "
        f"and {low['SLA']:.0%} of replies within SLA."
    )

st.subheader("Tickets per day")
daily = data.groupby(data["Date"].dt.normalize()).size().reset_index(name="Tickets")
st.altair_chart(alt.Chart(daily).mark_line(point=True).encode(x="Date:T", y="Tickets:Q"))

left, right = st.columns(2)
with left:
    st.subheader("CSAT by channel")
    st.altair_chart(alt.Chart(by_channel).mark_bar().encode(
        x="Channel:N",
        y=alt.Y("CSAT:Q", axis=alt.Axis(format="%"), scale=alt.Scale(domain=[0, 1])),
    ))
with right:
    st.subheader("Average reply time")
    st.altair_chart(alt.Chart(by_channel).mark_bar().encode(
        x="Channel:N",
        y=alt.Y("Reply:Q", title="Minutes"),
    ))

st.subheader("Contact reasons")
why = data.groupby("Reason").size().reset_index(name="Tickets")
st.altair_chart(alt.Chart(why).mark_bar().encode(
    x="Tickets:Q",
    y=alt.Y("Reason:N", sort="-x", title=None),
))

st.subheader("Agents")
table = data.groupby("Agent").agg(
    Tickets=("Agent", "size"),
    CSAT=("Satisfied", "mean"),
    Handle=("Handle_min", "mean"),
    SLA=("In_SLA", "mean"),
)
st.dataframe(table.style.format({"CSAT": "{:.0%}", "Handle": "{:.1f} min", "SLA": "{:.0%}"}))
