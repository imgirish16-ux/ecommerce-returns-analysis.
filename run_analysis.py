"""Loads the CSV files into SQLite, runs queries.sql and saves the results."""
import re
import sqlite3
from pathlib import Path
import pandas as pd

Path("outputs").mkdir(exist_ok=True)
con = sqlite3.connect(":memory:")
for table in ["stores", "orders", "returns"]:
    pd.read_csv(f"data/{table}.csv").to_sql(table, con, index=False)

sql = Path("queries.sql").read_text()
for name, query in re.findall(r"-- name: (\w+)[^\n]*\n(.*?);", sql, re.S):
    result = pd.read_sql(query, con)
    result.to_csv(f"outputs/{name}.csv", index=False)
    print(f"\n== {name} ==\n{result.to_string(index=False)}")
