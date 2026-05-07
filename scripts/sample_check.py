#!/usr/bin/env python3
import pandas as pd
from pathlib import Path
all_csv = Path("all_transactions.csv")
if not all_csv.exists():
    print("Run collect_transactions.py first")
    raise SystemExit(1)
df = pd.read_csv(all_csv)
# ensure DocumentDate is parsed as datetime
if "DocumentDate" in df.columns:
    df["DocumentDate"] = pd.to_datetime(df["DocumentDate"], dayfirst=True, errors='coerce')
print("Total rows:", len(df))
by_source = df.groupby("SourceFile").size().reset_index(name="rows")
print(by_source.to_string(index=False))
monthly = df.assign(Year=lambda d: d["DocumentDate"].dt.year, Month=lambda d: d["DocumentDate"].dt.month).groupby(["Year","Month"])["Amount"].sum().reset_index()
print("Monthly totals sample:")
print(monthly.head(20).to_string(index=False))
