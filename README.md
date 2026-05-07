# Transactions consolidation

Quick start:

1. Create a Python environment and install dependencies:
```bash
python -m pip install -r requirements.txt
```

2. Run the collector:
```bash
python scripts/collect_transactions.py
```

3. Verify results:
```bash
python scripts/sample_check.py
```

Outputs:
- `all_transactions.csv` — consolidated normalized transactions
- `report.xlsx` — sheets: `AllTransactions`, `MonthlyTotals`, `TopVendors`, `Exceptions`

Power Query:
- Use `PowerQuery_M.txt` and `PowerQuery_Instructions.md` to run in Excel Power Query if you prefer an interactive workflow.
