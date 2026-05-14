"""
SalesPulse — Python Analysis Script
Dataset: superstore.csv
Libraries: pandas, numpy
Run: python analysis.py
"""

import pandas as pd
import numpy as np

# ── LOAD DATA ──────────────────────────────────────────────
df = pd.read_csv('superstore.csv')
df.columns = df.columns.str.strip()
df['Order Date'] = pd.to_datetime(df['Order Date'], format='%m/%d/%Y', errors='coerce')
df['Year'] = df['Order Date'].dt.year
df['Month'] = df['Order Date'].dt.month
df['Month Name'] = df['Order Date'].dt.strftime('%b')
df['Profit Margin'] = (df['Profit'] / df['Sales'] * 100).round(2)

print("=" * 60)
print("  SALESPULSE — DATA ANALYSIS REPORT")
print("=" * 60)

# ── DATASET OVERVIEW ──────────────────────────────────────
print("\n📋 DATASET OVERVIEW")
print(f"  Total Records    : {len(df):,}")
print(f"  Date Range       : {df['Order Date'].min().date()} to {df['Order Date'].max().date()}")
print(f"  Unique Products  : {df['Product Name'].nunique():,}")
print(f"  Unique Customers : {df['Segment'].nunique()} segments")
print(f"  Missing Values   : {df.isnull().sum().sum()}")

# ── KPI SUMMARY ───────────────────────────────────────────
print("\n💰 KEY PERFORMANCE INDICATORS")
total_sales   = df['Sales'].sum()
total_profit  = df['Profit'].sum()
total_orders  = df['Order ID'].nunique()
avg_order_val = total_sales / total_orders
profit_margin = (total_profit / total_sales * 100)

print(f"  Total Revenue    : ${total_sales:,.2f}")
print(f"  Total Profit     : ${total_profit:,.2f}")
print(f"  Profit Margin    : {profit_margin:.2f}%")
print(f"  Total Orders     : {total_orders:,}")
print(f"  Avg Order Value  : ${avg_order_val:,.2f}")
print(f"  Total Units Sold : {df['Quantity'].sum():,}")

# ── CATEGORY ANALYSIS ─────────────────────────────────────
print("\n📦 SALES BY CATEGORY")
cat = df.groupby('Category').agg(
    Revenue=('Sales', 'sum'),
    Profit=('Profit', 'sum'),
    Orders=('Order ID', 'count')
).sort_values('Revenue', ascending=False)
cat['Margin %'] = (cat['Profit'] / cat['Revenue'] * 100).round(2)
cat['Share %']  = (cat['Revenue'] / cat['Revenue'].sum() * 100).round(1)
for idx, row in cat.iterrows():
    print(f"  {idx:<20} Revenue: ${row['Revenue']:>10,.2f}  Margin: {row['Margin %']:>6.2f}%  Share: {row['Share %']:>5.1f}%")

# ── REGION ANALYSIS ───────────────────────────────────────
print("\n🗺️  SALES BY REGION")
reg = df.groupby('Region').agg(
    Revenue=('Sales', 'sum'),
    Profit=('Profit', 'sum'),
    Orders=('Order ID', 'count')
).sort_values('Revenue', ascending=False)
reg['Margin %'] = (reg['Profit'] / reg['Revenue'] * 100).round(2)
for idx, row in reg.iterrows():
    print(f"  {idx:<12} Revenue: ${row['Revenue']:>10,.2f}  Profit: ${row['Profit']:>9,.2f}  Margin: {row['Margin %']:>6.2f}%")

# ── SEGMENT ANALYSIS ──────────────────────────────────────
print("\n👥 SALES BY SEGMENT")
seg = df.groupby('Segment').agg(
    Revenue=('Sales', 'sum'),
    Profit=('Profit', 'sum')
).sort_values('Revenue', ascending=False)
seg['Margin %'] = (seg['Profit'] / seg['Revenue'] * 100).round(2)
for idx, row in seg.iterrows():
    print(f"  {idx:<15} Revenue: ${row['Revenue']:>10,.2f}  Margin: {row['Margin %']:>6.2f}%")

# ── MONTHLY TREND ─────────────────────────────────────────
print("\n📈 MONTHLY REVENUE TREND")
monthly = df.groupby(['Year', 'Month', 'Month Name'])['Sales'].sum().reset_index()
monthly = monthly.sort_values(['Year', 'Month'])
for _, row in monthly.iterrows():
    bar_len = int(row['Sales'] / monthly['Sales'].max() * 30)
    bar = '█' * bar_len
    print(f"  {int(row['Year'])} {row['Month Name']:<4} {bar:<30} ${row['Sales']:>10,.2f}")

# ── TOP 10 PRODUCTS ───────────────────────────────────────
print("\n🏆 TOP 10 PRODUCTS BY REVENUE")
top_products = df.groupby('Product Name').agg(
    Revenue=('Sales', 'sum'),
    Profit=('Profit', 'sum'),
    Units=('Quantity', 'sum')
).sort_values('Revenue', ascending=False).head(10)
for i, (idx, row) in enumerate(top_products.iterrows(), 1):
    margin = (row['Profit'] / row['Revenue'] * 100)
    print(f"  {i:>2}. {idx[:40]:<40} ${row['Revenue']:>9,.2f}  Margin: {margin:>6.2f}%")

# ── LOSS-MAKING PRODUCTS ──────────────────────────────────
print("\n⚠️  TOP 5 LOSS-MAKING PRODUCTS")
loss = df.groupby('Product Name')['Profit'].sum().sort_values().head(5)
for prod, profit in loss.items():
    print(f"  {prod[:45]:<45} ${profit:>9,.2f}")

# ── DISCOUNT IMPACT ANALYSIS ──────────────────────────────
print("\n🎯 DISCOUNT IMPACT ON PROFIT MARGIN")
df['Discount Band'] = pd.cut(df['Discount'],
    bins=[-0.01, 0.001, 0.10, 0.20, 0.30, 1.0],
    labels=['No Discount', '1-10%', '11-20%', '21-30%', '30%+'])
disc_impact = df.groupby('Discount Band').agg(
    Avg_Margin=('Profit Margin', 'mean'),
    Orders=('Order ID', 'count'),
    Total_Profit=('Profit', 'sum')
)
for idx, row in disc_impact.iterrows():
    print(f"  {str(idx):<15} Avg Margin: {row['Avg_Margin']:>7.2f}%   Orders: {row['Orders']:>5}   Profit: ${row['Total_Profit']:>10,.2f}")

# ── STATISTICAL SUMMARY ───────────────────────────────────
print("\n📊 STATISTICAL SUMMARY")
print(f"  Sales   — Mean: ${df['Sales'].mean():,.2f}  Median: ${df['Sales'].median():,.2f}  Std: ${df['Sales'].std():,.2f}")
print(f"  Profit  — Mean: ${df['Profit'].mean():,.2f}  Median: ${df['Profit'].median():,.2f}  Std: ${df['Profit'].std():,.2f}")
print(f"  Qty     — Mean: {df['Quantity'].mean():.2f}   Median: {df['Quantity'].median():.0f}   Max: {df['Quantity'].max()}")
print(f"  Margin  — Mean: {df['Profit Margin'].mean():.2f}%  Min: {df['Profit Margin'].min():.2f}%  Max: {df['Profit Margin'].max():.2f}%")

# ── CORRELATION ───────────────────────────────────────────
print("\n🔗 CORRELATION (Discount vs Profit Margin)")
corr = df['Discount'].corr(df['Profit Margin'])
print(f"  Correlation coefficient: {corr:.4f}")
print(f"  Interpretation: {'Strong negative — higher discounts significantly hurt margins' if corr < -0.5 else 'Moderate negative — discounts reduce margins' if corr < -0.2 else 'Weak relationship'}")

print("\n" + "=" * 60)
print("  Analysis complete. Run with: python analysis.py")
print("=" * 60)
