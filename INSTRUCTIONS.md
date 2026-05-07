# Transaction Search Instructions

Save this file as `INSTRUCTIONS.md` in the repo root. Use the sections below to locate transactions across the consolidated data (`all_transactions.csv`) or to add a reproducible search script.

1) Quick PowerShell searches (Windows)

- By TransactionID (exact match):

```powershell
Import-Csv all_transactions.csv |
  Where-Object { $_.TransactionID -eq '2964421428' } |
  Select-Object SourceFile,TransactionID,Amount,CounterpartyName | Format-Table -AutoSize
```

- By Amount (numeric exact):

```powershell
Import-Csv all_transactions.csv |
  Where-Object { [double]($_.Amount) -eq 121100.0 } |
  Select-Object SourceFile,TransactionID,Amount,DocumentDate | Format-Table
```

- By text (partial or regex, case-insensitive):

```powershell
Import-Csv all_transactions.csv |
  Where-Object { $_.CounterpartyName -match 'GDA STORES' } |
  Select-Object SourceFile,CounterpartyName,Amount | Format-Table
```

2) Quick grep (WSL, Git Bash, Linux/macOS)

- Exact text (fast):

```bash
grep -nF "2964421428" all_transactions.csv
```

- Case-insensitive / regex:

```bash
grep -iE "gda stores|trade king" all_transactions.csv
```

3) Reproducible Python script (recommended)

Save the script below as `scripts/find_transactions.py` and run it with Python. It supports searching a specific column or searching all columns; it can use regex when requested.

```python
#!/usr/bin/env python3
import sys, argparse, pandas as pd

p = argparse.ArgumentParser()
p.add_argument('term', help='Search term (string or regex)')
p.add_argument('--col', default=None, help='Column to search (optional)')
p.add_argument('--regex', action='store_true', help='Treat term as regex')
args = p.parse_args()

df = pd.read_csv('all_transactions.csv', dtype=str)
term = args.term
if args.col:
    mask = df[args.col].str.contains(term, case=False, na=False, regex=args.regex)
else:
    mask = df.apply(lambda row: row.astype(str).str.contains(term, case=False, na=False, regex=args.regex).any(), axis=1)
res = df[mask]
print(f'Found {len(res)} rows in {res["SourceFile"].nunique()} files:')
print(res[['SourceFile','TransactionID','Amount','CounterpartyName']].head(200).to_string(index=False))
print('\nFiles:')
print('\n'.join(sorted(res['SourceFile'].unique())))
```

Examples:

```bash
# Search TransactionID exactly
python scripts/find_transactions.py 2964421428 --col TransactionID

# Search counterparty substring
python scripts/find_transactions.py "GDA STORES"

# Regex search for names starting with "ООО"
python scripts/find_transactions.py "^ООО" --regex
```

Notes & tips
- Use the Python script if you need repeatable, shareable searches or if you want to extend to output CSV of matches.
- PowerShell is best for quick ad-hoc checks on Windows without Python.
- If you search by numeric columns in PowerShell, ensure values parse correctly (e.g., amounts formatted as decimal with dot `.`).
- If you want, I can add `scripts/find_transactions.py` to the repo (save and run it for you). Currently the repo contains `scripts/collect_transactions.py` and `scripts/sample_check.py`.

If you want me to run a search now, tell me the search term and column (optional) and I'll run it and return the results.
