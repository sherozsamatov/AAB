#!/usr/bin/env python3
import pandas as pd
from pathlib import Path
import re
from fuzzywuzzy import fuzz

BASE = Path('.')
COMPANY_ACCOUNT = "20208000105280634001"
YEARS = ["2024","2025","2026"]
OUT_CSV = Path("all_transactions.csv")
OUT_XLSX = Path("report.xlsx")

# header mapping observed
MAPPING = {
  "ID":"TransactionID",
  "Номер документа":"DocumentNumber",
  "Дата документа":"DocumentDate",
  "Банк плательщика":"PayerBank",
  "Счет плательщика":"PayerAccount",
  "Счет плательщика.1":"PayerAccountAlt",
  "Наименование клиента":"ClientName",
  "Банк получателя":"PayeeBank",
  "Счет получателя":"PayeeAccount",
  "Счет получателя.1":"PayeeAccountAlt",
  "Наименование корреспондента":"CounterpartyName",
  "Сумма платежа":"Amount",
  "Состояние":"Status",
  "ИНН получателя":"RecipientINN",
  "Тип документа":"DocumentType",
  "Назначение платежа":"PaymentPurpose",
  "Дата проведения документа":"PostedDateTime"
}

def clean_amount(x):
    if pd.isna(x): return None
    s = str(x).replace("\xa0","").replace(" ","")
    s = s.replace(",",".")
    m = re.search(r"-?\d+(\.\d+)?", s)
    return float(m.group(0)) if m else None

def load_file(path):
    try:
        dfs = pd.read_excel(path, sheet_name=None, engine="xlrd")
    except Exception:
        dfs = pd.read_excel(path, sheet_name=None, engine="openpyxl")
    sheet_name = "Sheet0" if "Sheet0" in dfs else list(dfs.keys())[0]
    df = dfs[sheet_name].copy()
    # normalize column names
    df.columns = [str(c).strip() for c in df.columns]
    # Heuristic: if current column names look numeric and the first row contains textual headers, promote first row
    def looks_like_numeric(s):
        try:
            return bool(re.fullmatch(r"[-+]?\d+(\.\d+)?", str(s)))
        except Exception:
            return False
    sample_cols = list(df.columns)[:6]
    numeric_cols = sum(1 for c in sample_cols if looks_like_numeric(c))
    if numeric_cols >= max(1, len(sample_cols)//2) and df.shape[0] > 0:
        new_headers = [str(x).strip() for x in df.iloc[0].tolist()]
        df = df.iloc[1:].reset_index(drop=True)
        df.columns = new_headers
    df = df.rename(columns=MAPPING)
    for col in df.columns:
        try:
            df[col] = df[col].astype(str).str.strip()
        except Exception:
            df[col] = df[col].apply(lambda v: str(v).strip() if not pd.isna(v) else "")
    if "DocumentDate" in df.columns:
        df["DocumentDate"] = pd.to_datetime(df["DocumentDate"], dayfirst=True, errors='coerce')
    if "PostedDateTime" in df.columns:
        df["PostedDateTime"] = pd.to_datetime(df["PostedDateTime"].str.replace("-","."), dayfirst=True, errors='coerce')
    if "Amount" in df.columns:
        df["Amount"] = df["Amount"].apply(clean_amount)
    # Ensure account columns are strings and preserve full digits (avoid scientific notation)
    for acct_col in ("PayerAccount","PayerAccountAlt","PayeeAccount","PayeeAccountAlt"):
        if acct_col in df.columns:
            df[acct_col] = df[acct_col].apply(lambda v: re.sub(r"\.0$", "", str(v)).strip() if not pd.isna(v) else "")
    df["SourceFile"] = str(path)
    df["Direction"] = df.apply(lambda r: "Inbound" if str(r.get("PayeeAccount","")).strip()==COMPANY_ACCOUNT else ("Outbound" if str(r.get("PayerAccount","")).strip()==COMPANY_ACCOUNT else "Unknown"), axis=1)
    df["IsException"] = df.apply(lambda r: (r.get("Status")!="Проведен") or (r.get("Direction")=="Unknown"), axis=1)
    return df

def main():
    all_rows = []
    for y in YEARS:
        folder = BASE / y
        if not folder.exists(): continue
        for f in folder.glob("*.xls"):
            print("Loading", f)
            try:
                df = load_file(f)
                all_rows.append(df)
            except Exception as e:
                print("Failed to load", f, e)
    if not all_rows:
        print("No files found")
        return
    all_df = pd.concat(all_rows, ignore_index=True, sort=False)
    # try to apply vendor mapping if available
    vm_path = Path("VendorMapping.csv")
    if vm_path.exists():
        try:
            vm = pd.read_csv(vm_path)
            # ensure columns
            vm_columns = [c for c in ["Pattern","Vendor","Category","MatchType","FuzzyThreshold"] if c in vm.columns]
            vm = vm[vm_columns]
        except Exception as e:
            print("Failed to read VendorMapping.csv:", e)
            vm = None
    else:
        vm = None

    def apply_vendor_mapping(df, vm):
        if vm is None or df.empty:
            df['Vendor'] = ""
            df['Category'] = ""
            return df
        patterns = vm.to_dict(orient='records')

        def match_name(name, text):
            if pd.isna(text):
                return None
            s = str(text).upper()
            for p in patterns:
                patt = str(p.get('Pattern','')).upper()
                mtype = str(p.get('MatchType','contains')).lower()
                thresh = int(p.get('FuzzyThreshold',80)) if not pd.isna(p.get('FuzzyThreshold',80)) else 80
                if mtype == 'exact' and s == patt:
                    return (p.get('Vendor',''), p.get('Category',''))
                if mtype == 'contains' and patt in s:
                    return (p.get('Vendor',''), p.get('Category',''))
                if mtype == 'regex':
                    try:
                        if re.search(p.get('Pattern',''), s, flags=re.IGNORECASE):
                            return (p.get('Vendor',''), p.get('Category',''))
                    except Exception:
                        pass
                if mtype == 'fuzzy':
                    score = fuzz.token_set_ratio(s, patt)
                    if score >= thresh:
                        return (p.get('Vendor',''), p.get('Category',''))
            return None

        vendors = []
        categories = []
        for _, row in df.iterrows():
            name = row.get('CounterpartyName','')
            purpose = row.get('PaymentPurpose','')
            found = match_name('counterparty', name)
            if not found:
                found = match_name('purpose', purpose)
            if found:
                vendors.append(found[0])
                categories.append(found[1])
            else:
                vendors.append('')
                categories.append('')
        df['Vendor'] = vendors
        df['Category'] = categories
        return df

    all_df = apply_vendor_mapping(all_df, vm)
    # write CSV with BOM so Excel detects UTF-8 correctly
    all_df.to_csv(OUT_CSV, index=False, encoding='utf-8-sig')
    with pd.ExcelWriter(OUT_XLSX) as w:
        all_df.to_excel(w, sheet_name="AllTransactions", index=False)
        if "DocumentDate" in all_df.columns:
            summary_month = all_df.assign(Year=lambda d: d["DocumentDate"].dt.year, Month=lambda d: d["DocumentDate"].dt.month).groupby(["Year","Month"])['Amount'].sum().reset_index()
        else:
            summary_month = pd.DataFrame()
        summary_month.to_excel(w, sheet_name="MonthlyTotals", index=False)
        top_vendors = all_df.groupby("CounterpartyName")["Amount"].sum().reset_index().sort_values("Amount", ascending=False).head(50)
        top_vendors.to_excel(w, sheet_name="TopVendors", index=False)
        exceptions = all_df[all_df["IsException"]==True]
        exceptions.to_excel(w, sheet_name="Exceptions", index=False)
        # Vendor and Category summaries
        if 'Vendor' in all_df.columns:
            vendor_totals = all_df.groupby('Vendor')['Amount'].sum().reset_index().sort_values('Amount', ascending=False)
            vendor_totals.to_excel(w, sheet_name='VendorTotals', index=False)
            if 'DocumentDate' in all_df.columns:
                vendor_month = all_df.assign(Year=lambda d: d['DocumentDate'].dt.year, Month=lambda d: d['DocumentDate'].dt.month).groupby(['Vendor','Year','Month'])['Amount'].sum().reset_index()
                vendor_month.to_excel(w, sheet_name='VendorMonthly', index=False)
        if 'Category' in all_df.columns:
            category_totals = all_df.groupby('Category')['Amount'].sum().reset_index().sort_values('Amount', ascending=False)
            category_totals.to_excel(w, sheet_name='CategoryTotals', index=False)
        # Direction summary
        dir_summary = all_df.groupby('Direction')['Amount'].sum().reset_index()
        dir_summary.to_excel(w, sheet_name='DirectionSummary', index=False)
    print("Wrote", OUT_CSV, "and", OUT_XLSX)

if __name__=="__main__":
    main()
