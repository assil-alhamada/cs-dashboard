# CS Dashboard

An interactive customer-service dashboard built with Python and Streamlit. Filter by channel and date, and every number and chart updates.

## What it shows
- Tickets, CSAT, average handle time and the share of replies within SLA
- Tickets per day
- CSAT and average reply time by channel
- Contact reasons, from most to least common
- A results table per agent

## What the sample data reveals
Overall, 93% of tickets were answered within SLA, which looks healthy. Filtering by channel shows a problem that the total hides:

| Channel | CSAT | Average reply time | Within SLA |
|---|---|---|---|
| Instagram | 84% | 23 min | 99% |
| X | 75% | 25 min | 99% |
| Email | 69% | 39 min | 93% |
| TikTok | 48% | 54 min | 70% |

In this data, channels with slower replies have lower CSAT.

## Definitions
- CSAT: share of tickets rated 4 or 5 out of 5
- SLA: first reply within 60 minutes

## How to run
```
pip install -r requirements.txt
streamlit run app.py
```

`make_data.py` regenerates the sample data.

## Tech
Python, Streamlit, pandas, Altair

All data is randomly generated.
