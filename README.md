# CS Dashboard

An interactive customer-service dashboard built with Python and Streamlit. Upload a CSV of tickets, or explore the sample data.

**Live app:** https://alhamada-cs-dashboard.streamlit.app

## What it does
- Accepts your own CSV, checks its columns, and reports how many invalid rows were skipped
- Filters by channel and date, with an adjustable SLA target
- Shows tickets, CSAT, the share of tickets rated, average handle time and the share of replies within SLA
- Points out the channel with the lowest CSAT
- Breaks results down by channel, contact reason and agent

## CSV format
| Column | Meaning |
|---|---|
| Date | Ticket date, such as 2026-12-31 |
| Channel | Instagram, Email and so on |
| Agent | Agent name or ID |
| Reason | Why the customer contacted you |
| Reply_min | Minutes until the first reply |
| Handle_min | Minutes spent handling the ticket |
| CSAT | Customer rating from 1 to 5, blank if the customer did not rate |

The app has a button to download an example file. Do not upload customer details or confidential company data.

## What the sample data reveals
Overall, 93% of replies were within the 60-minute SLA, which looks healthy. Splitting by channel shows a problem that the total hides:

| Channel | CSAT | Average reply time | Within SLA |
|---|---|---|---|
| Instagram | 84% | 23 min | 99% |
| X | 75% | 25 min | 99% |
| Email | 69% | 39 min | 93% |
| TikTok | 48% | 54 min | 72% |

In this data, channels with slower replies have lower CSAT.

## Definitions
- CSAT: share of rated tickets that scored 4 or 5 out of 5. Unrated tickets still count in every other metric
- Tickets rated: share of tickets that have a CSAT rating
- SLA: first reply within the target time, 60 minutes by default

## How to run
```
pip install -r requirements.txt
streamlit run app.py
```

`make_data.py` regenerates the sample data.

## Tech
Python, Streamlit, pandas, Altair

All sample data is randomly generated.
