import random
import pandas as pd

random.seed(5)

agents = ["Ali", "Sara", "Omar", "Noor", "Lina", "Yousef"]
reasons = ["Delivery", "Return/Refund", "Wrong item", "Payment", "App issue"]
channel_share = {"Instagram": 40, "Email": 25, "X": 20, "TikTok": 15}
usual_reply = {"Instagram": 22, "Email": 38, "X": 25, "TikTok": 55}
SLA_MINUTES = 60

rows = []
for d in range(56):
    date = pd.Timestamp("2026-10-24") + pd.Timedelta(days=d)
    busy = 1.3 if date.strftime("%a") in ("Thu", "Fri") else 1.0
    for _ in range(round(random.gauss(38, 5) * busy)):
        channel = random.choices(list(channel_share), list(channel_share.values()))[0]
        reply = max(2, random.gauss(usual_reply[channel], 14))
        handle = max(2, random.gauss(8, 2.5))
        score = 4.7 - reply / 45 + random.gauss(0, 0.7)
        rows.append({
            "Date": date.date(),
            "Channel": channel,
            "Agent": random.choice(agents),
            "Reason": random.choices(reasons, [35, 20, 15, 15, 15])[0],
            "Reply_min": round(reply),
            "Handle_min": round(handle, 1),
            "CSAT": min(5, max(1, round(score))),
            "Within_SLA": reply <= SLA_MINUTES,
        })

df = pd.DataFrame(rows)
df.to_csv("tickets.csv", index=False)
print(f"Done: {len(df)} tickets saved to tickets.csv")