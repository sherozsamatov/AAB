import pandas as pd
from pathlib import Path

p = Path("2026/04.2026.xls")
print("File:", p, "exists:", p.exists())
if not p.exists():
    raise SystemExit("File not found")

# Try reading all sheets
try:
    sheets = pd.read_excel(p, sheet_name=None, engine="xlrd")
except Exception as e:
    print("Read error:", e)
    sheets = {}

for name, df in sheets.items():
    print("\n--- Sheet:", name, "---")
    # show first 15 rows raw
    print("Raw head (first 15 rows):")
    print(df.head(15).fillna("").to_string(index=False))
    # detect header row (first row with >=3 non-empty text cells)
    header_row = None
    for i in range(min(10, len(df))):
        row = df.iloc[i].astype(str).str.strip()
        non_empty = (row != "") & (row.str.lower() != "nan")
        if non_empty.sum() >= 3:
            header_row = i
            break
    print("Detected header_row (0-based):", header_row)
    if header_row is not None:
        headers = df.iloc[header_row].astype(str).tolist()
        print("Headers (exact strings):", headers)
        # show first 10 data rows after header
        data = df.iloc[header_row+1:header_row+11].copy()
        data.columns = headers
        print("First 10 data rows after header:")
        print(data.fillna("").to_string(index=False))
    else:
        print("No clear header row detected in first 10 rows.")