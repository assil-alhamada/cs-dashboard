import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="CS Dashboard", layout="wide")


@st.cache_data
def load_data():
    df = pd.read_csv("tickets.csv", parse_dates=["Date"])
    df["Satisfied"] = df["CSAT"] >= 4
    return df


df = load_data()

st.title("Customer Service Dashboard")
st.caption("Sample data, randomly generated")

st.sidebar.header("Filters")
channels = sorted(df["Channel"].unique())
picked = st.sidebar.multiselect("Channel", channels, default=channels)

first, last = df["Date"].min().date(), df["Date"].max().date()
dates = st.sidebar.slider("Dates", first, last, (first, last))

data = df[
    df["Channel"].isin(picked)
    & (df["Date"].dt.date >= dates[0])
    & (df["Date"].dt.date <= dates[1])
]

if data.empty:
    st.warning("No tickets match these filters.")
    st.stop()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Tickets", f"{len(data):,}")
c2.metric("CSAT", f"{data['Satisfied'].mean():.0%}")
c3.metric("Avg handle time", f"{data['Handle_min'].mean():.1f} min")
c4.metric("Within SLA", f"{data['Within_SLA'].mean():.0%}")

st.subheader("Tickets per day")
daily = data.groupby("Date").size().reset_index(name="Tickets")
st.altair_chart(alt.Chart(daily).mark_line().encode(x="Date:T", y="Tickets:Q"))

by_channel = data.groupby("Channel", as_index=False).agg(
    CSAT=("Satisfied", "mean"),
    Reply=("Reply_min", "mean"),
)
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
    SLA=("Within_SLA", "mean"),
)
st.dataframe(table.style.format({"CSAT": "{:.0%}", "Handle": "{:.1f} min", "SLA": "{:.0%}"}))
