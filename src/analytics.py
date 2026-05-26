import sqlite3
import pandas as pd
import os
import json

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def run_analytics():
    with open(os.path.join(PROJECT_ROOT, 'config.json'), 'r') as f:
        config = json.load(f)
        
    db_path = os.path.join(PROJECT_ROOT, config['database']['sqlite_path'].replace('sqlite:///', ''))
    
    if not os.path.exists(db_path):
        print("Database not found. Please run src/pipeline.py first.")
        return

    conn = sqlite3.connect(db_path)
    
    print("\n" + "="*40)
    print(" 📊 PORTFOLIO METRICS & KPI ENGINE")
    print("="*40)
    
    query_kpi = """
    SELECT 
        business_mode,
        asset_type,
        SUM(primary_volume) as total_volume_mwh,
        SUM(computed_financial_impact) as total_financial_impact,
        SUM(computed_financial_impact) / NULLIF(SUM(primary_volume), 0) as weighted_unit_value
    FROM energy_analytics
    GROUP BY business_mode, asset_type;
    """
    kpi_df = pd.read_sql(query_kpi, conn)
    print(kpi_df.to_string(index=False))

    anomaly_def = config.get('anomaly_definition', 'market_price_or_base_variable < 0')
    print("\n" + "="*40)
    print(f" ⚠️ LIVE RISK & ANOMALY DETECTION")
    print(f"    Rule: {anomaly_def}")
    print("="*40)
    
    query_anomaly = f"""
    SELECT timestamp, primary_volume, market_price_or_base_variable as active_price
    FROM energy_analytics
    WHERE {anomaly_def}
    ORDER BY timestamp DESC
    LIMIT 10;
    """
    try:
        anomaly_df = pd.read_sql(query_anomaly, conn)
        if anomaly_df.empty:
            print("Status: GREEN. No anomalies detected in current portfolio.")
        else:
            print(anomaly_df.to_string(index=False))
            print(f"\nTotal Anomalies Flagged: {len(anomaly_df)} (Showing top 10 recent)")
    except Exception as e:
        print(f"Error executing anomaly query: {e}")

    conn.close()

if __name__ == "__main__":
    run_analytics()