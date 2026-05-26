import sqlite3
import pandas as pd
import os
import json

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def export_for_bi():
    print("Initializing Automated BI Export Strategy...")
    with open(os.path.join(PROJECT_ROOT, 'config.json'), 'r') as f:
        config = json.load(f)
        
    db_path = os.path.join(PROJECT_ROOT, config['database']['sqlite_path'].replace('sqlite:///', ''))
    
    export_dir = os.path.join(PROJECT_ROOT, 'data', 'outputs')
    os.makedirs(export_dir, exist_ok=True)
    export_path = os.path.join(export_dir, 'tableau_export.csv')
    
    if not os.path.exists(db_path):
        print("Database not found. Cannot export.")
        return

    conn = sqlite3.connect(db_path)
    
    query = """
    SELECT 
        DATE(timestamp) as trade_date,
        business_mode,
        region,
        asset_type,
        SUM(primary_volume) as daily_volume_mwh,
        AVG(market_price_or_base_variable) as avg_daily_market_price,
        SUM(computed_financial_impact) as daily_financial_impact
    FROM energy_analytics
    GROUP BY trade_date, business_mode, region, asset_type
    ORDER BY trade_date;
    """
    
    print("Querying warehouse for aggregated daily reporting snapshot...")
    df_export = pd.read_sql(query, conn)
    df_export.to_csv(export_path, index=False)
    
    print(f"Export successful! Flattened BI snapshot saved to: {export_path}")
    
    conn.close()

if __name__ == "__main__":
    export_for_bi()