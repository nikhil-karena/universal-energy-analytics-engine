import pandas as pd
import json
import os
import sys
from sqlalchemy import create_engine

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load_config() -> dict:
    config_path = os.path.join(PROJECT_ROOT, 'config.json')
    if not os.path.exists(config_path):
        print(f"CRITICAL ERROR: Configuration file not found at {config_path}.")
        sys.exit(1)
    with open(config_path, 'r') as file:
        return json.load(file)

def ingest_transform_and_load():
    print("Initializing Enterprise Portfolio Pipeline...")
    config = load_config()

    raw_dir = os.path.join(PROJECT_ROOT, config['file_paths']['generation_directory'])
    price_file = os.path.join(PROJECT_ROOT, config['file_paths']['price_data'])

    if not os.path.exists(price_file):
         print("CRITICAL ERROR: Price data missing. Run src/fetcher.py first.")
         sys.exit(1)

    # 1. Ingest Price Data
    print("Ingesting Price Vectors...")
    df_price = pd.read_csv(price_file)
    df_price.rename(columns={df_price.columns[0]: 'timestamp', df_price.columns[1]: 'market_price_or_base_variable'}, inplace=True)
    df_price['timestamp'] = pd.to_datetime(df_price['timestamp'], utc=True)

    # 2. Batch-Ingest All Generation Data
    print("Scanning directory for generation assets...")
    generation_dfs = []
    
    for filename in os.listdir(raw_dir):
        if filename.startswith("gen_") and filename.endswith(".csv"):
            # Extract clean asset name (e.g., 'gen_solar_pv.csv' -> 'Solar_Pv')
            asset_name = filename.replace("gen_", "").replace(".csv", "").title()
            
            filepath = os.path.join(raw_dir, filename)
            df_temp = pd.read_csv(filepath)
            
            df_temp.rename(columns={df_temp.columns[0]: 'timestamp', df_temp.columns[1]: 'primary_volume'}, inplace=True)
            df_temp['timestamp'] = pd.to_datetime(df_temp['timestamp'], utc=True)
            
            # Tag the data with its specific asset class before stacking
            df_temp['asset_type'] = asset_name
            generation_dfs.append(df_temp)

    if not generation_dfs:
        print("No generation files found. Please run fetcher.")
        sys.exit(1)

    print(f"Stacking {len(generation_dfs)} distinct asset classes into master dataframe...")
    df_gen_master = pd.concat(generation_dfs, ignore_index=True)

    # 3. Align Temporal Vectors
    print("Aligning full portfolio against market prices...")
    df_unified = pd.merge(df_gen_master, df_price, on='timestamp', how='inner')
    df_unified.dropna(inplace=True)

    # 4. Compute Metrics
    print("Computing unified financial impact vectors...")
    multiplier = config.get('global_multiplier', 1.0)
    df_unified['computed_financial_impact'] = df_unified['primary_volume'] * df_unified['market_price_or_base_variable'] * multiplier

    df_unified['business_mode'] = config.get('project_mode', 'Unknown')
    df_unified['region'] = config.get('target_region', 'Unknown')

    # 5. Load to SQLite
    os.makedirs(os.path.join(PROJECT_ROOT, 'data', 'processed'), exist_ok=True)
    db_rel_path = config['database']['sqlite_path'].replace('sqlite:///', '')
    db_abs_path = os.path.join(PROJECT_ROOT, db_rel_path)
    engine = create_engine(f"sqlite:///{db_abs_path}")

    print(f"Streaming data to warehouse: {db_rel_path}...")
    df_unified.to_sql('energy_analytics', con=engine, if_exists='replace', index=False)
    
    print(f"Pipeline Complete. {len(df_unified)} records across {len(generation_dfs)} assets warehoused.")

if __name__ == "__main__":
    ingest_transform_and_load()