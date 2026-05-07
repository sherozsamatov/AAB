#!/usr/bin/env python3
import argparse
import pandas as pd

def main():
    p = argparse.ArgumentParser(description='Find transactions in all_transactions.csv')
    p.add_argument('term', help='Search term (string or regex)')
    p.add_argument('--col', default=None, help='Column to search (optional)')
    p.add_argument('--regex', action='store_true', help='Treat term as regex')
    args = p.parse_args()

    df = pd.read_csv('all_transactions.csv', dtype=str)
    term = args.term
    if args.col:
        if args.col not in df.columns:
            print(f"Column '{args.col}' not found. Available columns:\n{', '.join(df.columns)}")
            return
        mask = df[args.col].str.contains(term, case=False, na=False, regex=args.regex)
    else:
        mask = df.apply(lambda row: row.astype(str).str.contains(term, case=False, na=False, regex=args.regex).any(), axis=1)
    res = df[mask]
    print(f'Found {len(res)} rows in {res["SourceFile"].nunique()} files:')
    if not res.empty:
        cols = [c for c in ['SourceFile','TransactionID','Amount','CounterpartyName'] if c in res.columns]
        print(res[cols].head(200).to_string(index=False))
        print('\nFiles:')
        print('\n'.join(sorted(res['SourceFile'].unique())))
    else:
        print('No matches found')

if __name__ == '__main__':
    main()
