"""Creates a SYNTHETIC quick-commerce dataset. No real company data is used."""
import numpy as np
import pandas as pd
from pathlib import Path

rng = np.random.default_rng(42)
Path("data").mkdir(exist_ok=True)

stores = pd.DataFrame({
    "store_id": range(1, 21),
    "zone": np.repeat(["North", "South", "East", "West"], 5),
})

N = 20000
orders = pd.DataFrame({
    "order_id": range(1, N + 1),
    "store_id": rng.integers(1, 21, N),
    "order_date": pd.Timestamp("2026-07-01") + pd.to_timedelta(rng.integers(0, 92, N), unit="D"),
    "category": rng.choice(["Grocery", "Dairy", "Electronics", "Personal Care"], N, p=[.45, .25, .10, .20]),
    "order_value": rng.gamma(2.0, 200, N).round(2),
    "delivery_minutes": rng.normal(7, 2, N).clip(2, 20).round(1),
})

# Assumed pattern: electronics, dairy and late deliveries are returned more often
base = orders["category"].map({"Grocery": .04, "Dairy": .07, "Electronics": .12, "Personal Care": .05})
prob = base + np.where(orders["delivery_minutes"] > 9, .04, 0)
returned = orders[rng.random(N) < prob]

returns = pd.DataFrame({
    "order_id": returned["order_id"],
    "reason": rng.choice(["Damaged", "Wrong item", "Late delivery", "Quality issue"], len(returned), p=[.3, .2, .2, .3]),
    "putaway_hours": rng.exponential(10, len(returned)).round(1),
})
returns.loc[returns["reason"] == "Late delivery", "reason"] = np.where(
    returned.loc[returns["reason"] == "Late delivery", "delivery_minutes"] > 7, "Late delivery", "Quality issue")

stores.to_csv("data/stores.csv", index=False)
orders.to_csv("data/orders.csv", index=False, date_format="%Y-%m-%d")
returns.to_csv("data/returns.csv", index=False)
print(f"{len(orders)} orders, {len(returns)} returns created")
