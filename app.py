from flask import Flask, jsonify, request, send_from_directory, Response
from flask_cors import CORS
import pandas as pd
import os
import io

app = Flask(__name__, static_folder='frontend')
CORS(app)

CSV_PATH = 'superstore.csv'

def load_data():
    df = pd.read_csv(CSV_PATH)
    df.columns = df.columns.str.strip()
    df['_id'] = range(len(df))
    return df

def save_data(df):
    df_save = df.drop(columns=['_id'], errors='ignore')
    df_save.to_csv(CSV_PATH, index=False)

# ── SERVE FRONTEND ──────────────────────────────────────────
@app.route('/')
def index():
    return send_from_directory('frontend', 'index.html')

# ── GET ALL RECORDS (with optional filters) ─────────────────
@app.route('/api/records', methods=['GET'])
def get_records():
    df = load_data()

    year     = request.args.get('year')
    region   = request.args.get('region')
    category = request.args.get('category')
    segment  = request.args.get('segment')
    search   = request.args.get('search', '').lower()

    if year and year != 'all':
        df['Order Date'] = pd.to_datetime(df['Order Date'], format='%m/%d/%Y', errors='coerce')
        df = df[df['Order Date'].dt.year == int(year)]

    if region and region != 'all':
        df = df[df['Region'] == region]

    if category and category != 'all':
        df = df[df['Category'] == category]

    if segment and segment != 'all':
        df = df[df['Segment'] == segment]

    if search:
        mask = (
            df['Product Name'].str.lower().str.contains(search, na=False) |
            df['Region'].str.lower().str.contains(search, na=False) |
            df['Category'].str.lower().str.contains(search, na=False) |
            df['Sub-Category'].str.lower().str.contains(search, na=False) |
            df['State'].str.lower().str.contains(search, na=False) |
            df['Segment'].str.lower().str.contains(search, na=False)
        )
        df = df[mask]

    records = df.fillna('').to_dict(orient='records')
    return jsonify({'records': records, 'total': len(records)})

# ── GET SUMMARY KPIs ────────────────────────────────────────
@app.route('/api/summary', methods=['GET'])
def get_summary():
    df = load_data()

    year     = request.args.get('year')
    region   = request.args.get('region')
    category = request.args.get('category')
    segment  = request.args.get('segment')

    if year and year != 'all':
        df['Order Date'] = pd.to_datetime(df['Order Date'], format='%m/%d/%Y', errors='coerce')
        df = df[df['Order Date'].dt.year == int(year)]
    if region and region != 'all':
        df = df[df['Region'] == region]
    if category and category != 'all':
        df = df[df['Category'] == category]
    if segment and segment != 'all':
        df = df[df['Segment'] == segment]

    total_sales  = float(df['Sales'].sum())
    total_profit = float(df['Profit'].sum())
    total_orders = int(df['Order ID'].nunique())
    avg_order    = total_sales / total_orders if total_orders else 0
    margin       = (total_profit / total_sales * 100) if total_sales else 0

    # monthly trend
    df['Order Date'] = pd.to_datetime(df['Order Date'], format='%m/%d/%Y', errors='coerce')
    monthly = df.groupby(df['Order Date'].dt.month).agg(
        sales=('Sales','sum'), profit=('Profit','sum')
    ).reindex(range(1,13), fill_value=0)

    # by category
    by_cat = df.groupby('Category').agg(
        sales=('Sales','sum'), profit=('Profit','sum')
    ).to_dict(orient='index')

    # by region
    by_region = df.groupby('Region').agg(
        sales=('Sales','sum'), profit=('Profit','sum')
    ).to_dict(orient='index')

    # by segment
    by_seg = df.groupby('Segment').agg(
        sales=('Sales','sum')
    ).to_dict(orient='index')

    # by sub-category top 8
    by_sub = df.groupby('Sub-Category')['Sales'].sum().nlargest(8).to_dict()

    # top states
    by_state = df.groupby('State')['Sales'].sum().nlargest(8).to_dict()

    # years available
    years = sorted(df['Order Date'].dt.year.dropna().unique().astype(int).tolist())

    return jsonify({
        'total_sales': round(total_sales, 2),
        'total_profit': round(total_profit, 2),
        'total_orders': total_orders,
        'avg_order': round(avg_order, 2),
        'profit_margin': round(margin, 2),
        'total_records': len(df),
        'monthly_sales': [round(float(v),2) for v in monthly['sales'].values],
        'monthly_profit': [round(float(v),2) for v in monthly['profit'].values],
        'by_category': {k: {'sales': round(float(v['sales']),2), 'profit': round(float(v['profit']),2)} for k,v in by_cat.items()},
        'by_region': {k: {'sales': round(float(v['sales']),2), 'profit': round(float(v['profit']),2)} for k,v in by_region.items()},
        'by_segment': {k: round(float(v['sales']),2) for k,v in by_seg.items()},
        'by_sub_category': {k: round(float(v),2) for k,v in by_sub.items()},
        'by_state': {k: round(float(v),2) for k,v in by_state.items()},
        'years': years
    })

# ── ADD RECORD ──────────────────────────────────────────────
@app.route('/api/records', methods=['POST'])
def add_record():
    df = load_data()
    data = request.get_json()

    new_row = {
        'Order ID':     data.get('orderId', f"MANUAL-{len(df)+1}"),
        'Order Date':   data.get('date', ''),
        'Segment':      data.get('segment', ''),
        'State':        data.get('state', ''),
        'Region':       data.get('region', ''),
        'Category':     data.get('category', ''),
        'Sub-Category': data.get('subCategory', ''),
        'Product Name': data.get('product', ''),
        'Sales':        float(data.get('sales', 0)),
        'Quantity':     int(data.get('quantity', 1)),
        'Discount':     float(data.get('discount', 0)),
        'Profit':       float(data.get('profit', 0))
    }

    new_df = pd.DataFrame([new_row])
    df_save = df.drop(columns=['_id'], errors='ignore')
    df_combined = pd.concat([df_save, new_df], ignore_index=True)
    df_combined.to_csv(CSV_PATH, index=False)

    return jsonify({'message': 'Record added', 'id': len(df_combined)-1}), 201

# ── EDIT RECORD ─────────────────────────────────────────────
@app.route('/api/records/', methods=['PUT'])
def update_record(record_id):
    df = load_data()
    data = request.get_json()

    if record_id >= len(df):
        return jsonify({'error': 'Record not found'}), 404

    field_map = {
        'date': 'Order Date', 'segment': 'Segment', 'state': 'State',
        'region': 'Region', 'category': 'Category', 'subCategory': 'Sub-Category',
        'product': 'Product Name', 'sales': 'Sales', 'quantity': 'Quantity',
        'discount': 'Discount', 'profit': 'Profit'
    }
    for key, col in field_map.items():
        if key in data:
            df.at[record_id, col] = data[key]

    save_data(df)
    return jsonify({'message': 'Record updated'})

# ── DELETE RECORD ───────────────────────────────────────────
@app.route('/api/records/', methods=['DELETE'])
def delete_record(record_id):
    df = load_data()

    if record_id >= len(df):
        return jsonify({'error': 'Record not found'}), 404

    df = df.drop(index=record_id).reset_index(drop=True)
    save_data(df)
    return jsonify({'message': 'Record deleted'})

# ── EXPORT CSV ──────────────────────────────────────────────
@app.route('/api/export', methods=['GET'])
def export_csv():
    df = load_data()

    year     = request.args.get('year')
    region   = request.args.get('region')
    category = request.args.get('category')
    segment  = request.args.get('segment')

    if year and year != 'all':
        df['Order Date'] = pd.to_datetime(df['Order Date'], format='%m/%d/%Y', errors='coerce')
        df = df[df['Order Date'].dt.year == int(year)]
    if region and region != 'all':
        df = df[df['Region'] == region]
    if category and category != 'all':
        df = df[df['Category'] == category]
    if segment and segment != 'all':
        df = df[df['Segment'] == segment]

    df_out = df.drop(columns=['_id'], errors='ignore')
    output = io.StringIO()
    df_out.to_csv(output, index=False)
    output.seek(0)

    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=salespulse_export.csv'}
    )

if __name__ == '__main__':
    print("SalesPulse backend running on http://localhost:5000")
    app.run(debug=True, port=5000)