from flask import Flask, render_template
import pandas as pd

app = Flask(__name__)

@app.route('/')
def home():
    # 1. Data Tren Penjualan Bulanan
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct']
    sales_current_year = [850, 720, 940, 810, 960, 1120, 1250, 1180, 1340, 1420]
    sales_last_year = [780, 690, 850, 760, 890, 1050, 1100, 1080, 1200, 1300]
    profit_current = [val * 0.25 for val in sales_current_year]
    cost_current = [val - (val * 0.25) for val in sales_current_year]

    # 2. Data Inventaris Stok (Target vs Aktual)
    inventory_data = {
        'Item': ['Beras Ramos 5kg', 'Bimoli 2L', 'Indomie Goreng', 'Gulaku 1kg', 'Telur Ayam 1kg', 'Susu UHT 1L', 'Daging Sapi 1kg'],
        'Target_Stok': [1000, 1500, 2000, 800, 1200, 900, 300],
        'Aktual_Stok': [1050, 1300, 500, 0, 1250, 850, 0],
        'Supplier': ['PT Food Station', 'PT Salim Ivomas', 'PT Indofood CBP', 'PT Sugar Group', 'Peternak Lokal', 'PT Ultrajaya', 'RPH Surabaya']
    }
    df_inv = pd.DataFrame(inventory_data)

    # Logika Pengondisian Status Stok menggunakan Pandas
    def cek_status(row):
        if row['Aktual_Stok'] == 0:
            return 'Kosong (Out of Stock)'
        elif row['Aktual_Stok'] >= row['Target_Stok']:
            return 'Terpenuhi'
        else:
            return 'Belum Terpenuhi (Low Stock)'

    df_inv['Status'] = df_inv.apply(cek_status, axis=1)
    status_counts = df_inv['Status'].value_counts().to_dict()
    
    stock_status_labels = ['Terpenuhi', 'Belum Terpenuhi (Low Stock)', 'Kosong (Out of Stock)']
    stock_status_data = [
        status_counts.get('Terpenuhi', 0),
        status_counts.get('Belum Terpenuhi (Low Stock)', 0),
        status_counts.get('Kosong (Out of Stock)', 0)
    ]

    # Filter Pandas untuk mengambil data BARANG KRITIS SAJA (Stok < Target)
    df_kritis = df_inv[df_inv['Status'].isin(['Belum Terpenuhi (Low Stock)', 'Kosong (Out of Stock)'])]
    critical_items_list = df_kritis.to_dict('records')

    # 3. Data Baru: Tren Jam Sibuk Pengunjung (08.00 - 22.00)
    hours_labels = ['08:00', '10:00', '12:00', '14:00', '16:00', '18:00', '20:00', '22:00']
    hourly_transactions = [45, 120, 290, 180, 210, 420, 310, 65] # Jumlah struk belanja

    # 4. Kalkulasi KPI Utama
    total_sales = sum(sales_current_year)
    total_profit = sum(profit_current)
    total_cost = sum(cost_current)
    total_receipts = 213450
    total_qty = 1369800
    avg_sales = (total_sales * 1000000) / total_receipts

    context = {
        'kpi_receipt': f"{total_receipts:,}",
        'kpi_sales': f"Rp {total_sales:,.0f} Jt",
        'kpi_qty': f"{total_qty:,}",
        'kpi_cost': f"Rp {total_cost:,.0f} Jt",
        'kpi_profit': f"Rp {total_profit:,.0f} Jt",
        'kpi_avg_sales': f"Rp {avg_sales:,.0f}",
        'months': months,
        'sales_current': sales_current_year,
        'sales_last': sales_last_year,
        'profit_current': profit_current,
        
        # Data Stok
        'inv_items': df_inv['Item'].tolist(),
        'inv_target': df_inv['Target_Stok'].tolist(),
        'inv_aktual': df_inv['Aktual_Stok'].tolist(),
        'stock_status_labels': stock_status_labels,
        'stock_status_data': stock_status_data,
        
        # Data Stok Kritis & Jam Sibuk
        'critical_items': critical_items_list,
        'hours_labels': hours_labels,
        'hourly_transactions': hourly_transactions
    }
    
    return render_template('index.html', **context)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
