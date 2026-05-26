import json
import subprocess
import pandas as pd
import sys
import os

# Define the three distinct business logics
MODES = {
    "Portfolio_Trading": {
        "multiplier": 1.0, 
        "anomaly": "market_price_or_base_variable < 0"
    },
    "Digital_Operations": {
        "multiplier": 1.0, 
        "anomaly": "primary_volume = 0 AND market_price_or_base_variable > 100"
    },
    "Asset_Valuation": {
        "multiplier": 0.94, 
        "anomaly": "computed_financial_impact > 1000000"
    }
}

# The stable foundation of our config
base_config = {
    "target_region": "DE",
    "file_paths": {
        "generation_directory": "data/raw/",
        "price_data": "data/raw/raw_prices.csv"
    },
    "database": {
        "sqlite_path": "sqlite:///data/processed/universal_energy.db"
    }
}

def run_enterprise_batch():
    all_mode_data = []
    
    for mode, params in MODES.items():
        print(f"\n🚀 [ORCHESTRATOR] Initializing Engine for: {mode}...")
        
        # 1. Dynamically rewrite the config.json
        current_config = base_config.copy()
        current_config["project_mode"] = mode
        current_config["global_multiplier"] = params["multiplier"]
        current_config["anomaly_definition"] = params["anomaly"]
        
        with open("config.json", "w") as f:
            json.dump(current_config, f, indent=4)
            
        # 2. Trigger the pipeline and export scripts
        print(f"   -> Running ETL Pipeline...")
        subprocess.run([sys.executable, "src/pipeline.py"], check=True)
        
        print(f"   -> Running BI Export...")
        subprocess.run([sys.executable, "src/export.py"], check=True)
        
        # 3. Read the generated CSV and store it in memory
        df = pd.read_csv("data/outputs/tableau_export.csv")
        all_mode_data.append(df)
        print(f"✅ {mode} processed successfully.")

    # 4. Stack all three outputs into one Master Data file
    print("\n📦 [ORCHESTRATOR] Compiling Master BI Snapshot...")
    master_df = pd.concat(all_mode_data, ignore_index=True)
    master_path = "data/outputs/master_dashboard_data.csv"
    master_df.to_csv(master_path, index=False)
    
    print(f"🎯 SUCCESS: Master file generated at {master_path} with {len(master_df)} rows.")

if __name__ == "__main__":
    run_enterprise_batch()