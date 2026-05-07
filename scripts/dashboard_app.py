import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="Transactions Dashboard", layout="wide")

BASE = Path('.')
CSV = BASE / 'all_transactions.csv'
XLSX = BASE / 'report.xlsx'

@st.cache_data
def load_data():
    if CSV.exists():
        df = pd.read_csv(CSV)
    elif XLSX.exists():
        df = pd.read_excel(XLSX, sheet_name='AllTransactions')
    else:
        return pd.DataFrame()
    # coerce dates
    if 'DocumentDate' in df.columns:
        df['DocumentDate'] = pd.to_datetime(df['DocumentDate'], errors='coerce', dayfirst=True)
    # ensure Amount numeric
    if 'Amount' in df.columns:
        df['Amount'] = pd.to_numeric(df['Amount'], errors='coerce')
    # fill vendor/category
    for c in ['Vendor','Category','Direction']:
        if c not in df.columns:
            df[c] = ''
    return df

df = load_data()
if df.empty:
    st.warning('No transaction data found. Run the collector first.')
    st.stop()

# Sidebar filters
st.sidebar.header('Filters')
years = sorted(df['DocumentDate'].dt.year.dropna().unique()) if 'DocumentDate' in df.columns else []
sel_year = st.sidebar.selectbox('Year', options=['All'] + [int(y) for y in years], index=0)
vendors = ['All'] + sorted(df['Vendor'].dropna().unique().tolist())
sel_vendor = st.sidebar.selectbox('Vendor', options=vendors)
categories = ['All'] + sorted(df['Category'].dropna().unique().tolist())
sel_cat = st.sidebar.selectbox('Category', options=categories)
directions = ['All'] + sorted(df['Direction'].dropna().unique().tolist())
sel_dir = st.sidebar.selectbox('Direction', options=directions)

q = df.copy()
if sel_year != 'All':
    q = q[q['DocumentDate'].dt.year == int(sel_year)]
if sel_vendor != 'All':
    q = q[q['Vendor'] == sel_vendor]
if sel_cat != 'All':
    q = q[q['Category'] == sel_cat]
if sel_dir != 'All':
    q = q[q['Direction'] == sel_dir]

st.title('Transactions Dashboard')
col1, col2, col3 = st.columns(3)
col1.metric('Transactions', f"{len(q):,}")
col2.metric('Total amount', f"{q['Amount'].sum():,.2f}")
col3.metric('Exceptions', f"{q['IsException'].sum() if 'IsException' in q.columns else 0}")

# Monthly trend
if 'DocumentDate' in q.columns:
    monthly = q.groupby(q['DocumentDate'].dt.to_period('M'))['Amount'].sum().reset_index()
    monthly['DocumentDate'] = monthly['DocumentDate'].dt.to_timestamp()
    fig = px.line(monthly, x='DocumentDate', y='Amount', title='Monthly Amount')
    st.plotly_chart(fig, use_container_width=True)

# Top vendors
top_v = q.groupby('Vendor')['Amount'].sum().reset_index().sort_values('Amount', ascending=False).head(20)
fig2 = px.bar(top_v, x='Amount', y='Vendor', orientation='h', title='Top Vendors')
st.plotly_chart(fig2, use_container_width=True)

# Category totals
if 'Category' in q.columns:
    cat = q.groupby('Category')['Amount'].sum().reset_index().sort_values('Amount', ascending=False)
    fig3 = px.pie(cat, values='Amount', names='Category', title='Category Share')
    st.plotly_chart(fig3, use_container_width=True)

st.header('Exceptions (sample)')
if 'IsException' in q.columns:
    st.dataframe(q[q['IsException'] == True].drop(columns=['PaymentPurpose']) .head(200))
else:
    st.info('No exceptions column available')

st.header('Raw transactions (sample)')
st.dataframe(q.head(200))
