import tkinter as tk
from tkinter import ttk
from datetime import datetime
import os
import threading

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(PROJECT_ROOT, 'data', 'raw')

# Comprehensive SMARD Module Dictionary for the DE Grid
MODULES = {
    'raw_prices.csv': 4169,             # Day-Ahead Prices
    'gen_solar_pv.csv': 4068,           # Solar
    'gen_wind_onshore.csv': 4067,       # Wind Onshore
    'gen_wind_offshore.csv': 4066,      # Wind Offshore
    'gen_biomass.csv': 4069,            # Biomass
    'gen_nuclear.csv': 4061,            # Nuclear (Historical)
    'gen_lignite.csv': 4062,            # Brown Coal
    'gen_hard_coal.csv': 4063,          # Hard Coal
    'gen_natural_gas.csv': 4064,        # Natural Gas
    'gen_hydro_run_of_river.csv': 4070, # Hydropower (River)
    'gen_hydro_pumped.csv': 4071,       # Hydropower (Pumped Gen)
    'gen_other_renewables.csv': 4076,   # Other Renewables
    'gen_other_conventional.csv': 4073  # Other Conventional
}

def get_smard_data(module_id: int, start_ms: int, end_ms: int):
    import requests
    import pandas as pd
    
    index_url = f"https://www.smard.de/app/chart_data/{module_id}/DE/index_hour.json"
    index_res = requests.get(index_url)
    index_res.raise_for_status()
    
    index_data = index_res.json()
    timestamps = index_data.get("timestamps", index_data) if isinstance(index_data, dict) else index_data
    
    valid_ts = []
    for i, ts in enumerate(timestamps):
        next_ts = timestamps[i+1] if i + 1 < len(timestamps) else float('inf')
        if ts <= end_ms and next_ts >= start_ms:
            valid_ts.append(ts)
            
    all_data = []
    for ts in valid_ts:
        data_url = f"https://www.smard.de/app/chart_data/{module_id}/DE/{module_id}_DE_hour_{ts}.json"
        data_res = requests.get(data_url)
        if data_res.status_code == 200:
            payload = data_res.json()
            series = payload.get("series", [])
            all_data.extend(series)
            
    df = pd.DataFrame(all_data, columns=["Time", "Value"])
    df["Time"] = pd.to_datetime(df["Time"], unit='ms', utc=True)
    
    start_dt = pd.to_datetime(start_ms, unit='ms', utc=True)
    end_dt = pd.to_datetime(end_ms, unit='ms', utc=True)
    mask = (df["Time"] >= start_dt) & (df["Time"] <= end_dt)
    
    return df.loc[mask]

class SmardGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("SMARD Enterprise Fetcher")
        self.root.geometry("400x250")
        self.root.resizable(True, True)
        
        self.root.lift()
        self.root.attributes('-topmost', True)
        self.root.after_idle(self.root.attributes, '-topmost', False)
        
        os.makedirs(RAW_DIR, exist_ok=True)

        ttk.Label(root, text="Enterprise Data Fetcher", font=("Arial", 14, "bold")).pack(pady=10)
        
        frame_start = ttk.Frame(root)
        frame_start.pack(pady=5)
        ttk.Label(frame_start, text="Start Date (YYYY-MM-DD):").pack(side=tk.LEFT, padx=5)
        self.start_entry = ttk.Entry(frame_start, width=15)
        self.start_entry.insert(0, "2025-01-01")
        self.start_entry.pack(side=tk.LEFT)
        
        frame_end = ttk.Frame(root)
        frame_end.pack(pady=5)
        ttk.Label(frame_end, text="End Date (YYYY-MM-DD):").pack(side=tk.LEFT, padx=9)
        self.end_entry = ttk.Entry(frame_end, width=15)
        self.end_entry.insert(0, "2025-01-31")
        self.end_entry.pack(side=tk.LEFT)
        
        self.btn = ttk.Button(root, text="Download Full Portfolio", command=self.start_download_thread)
        self.btn.pack(pady=20)
        
        self.status_var = tk.StringVar()
        self.status_var.set("Ready to download.")
        ttk.Label(root, textvariable=self.status_var, foreground="gray").pack()

    def start_download_thread(self):
        self.btn.config(state=tk.DISABLED)
        self.status_var.set("Connecting to SMARD API...")
        threading.Thread(target=self.execute_download).start()

    def execute_download(self):
        try:
            start_dt = datetime.strptime(self.start_entry.get(), "%Y-%m-%d")
            end_dt = datetime.strptime(self.end_entry.get(), "%Y-%m-%d").replace(hour=23, minute=59, second=59)
            
            start_ms = int(start_dt.timestamp() * 1000)
            end_ms = int(end_dt.timestamp() * 1000)
            
            total = len(MODULES)
            import requests # Ensure requests is available for the exception handling
            
            for i, (filename, module_id) in enumerate(MODULES.items(), 1):
                self.status_var.set(f"Downloading {i}/{total}: {filename}...")
                
                # Fault-Tolerant Try/Except block for individual assets
                try:
                    df = get_smard_data(module_id, start_ms, end_ms)
                    if not df.empty:
                        df.to_csv(os.path.join(RAW_DIR, filename), index=False)
                        print(f"Success: {filename}")
                except requests.exceptions.HTTPError as e:
                    if e.response.status_code == 404:
                        print(f"Skipped {filename} (404). Asset likely inactive for this date range.")
                    else:
                        print(f"API Error on {filename}: {e}")
                except Exception as e:
                    print(f"Unexpected error on {filename}: {e}")
                    
            self.status_var.set("Success! Enterprise portfolio saved.")
            from tkinter import messagebox
            messagebox.showinfo("Success", "Portfolio downloaded. Inactive assets were safely skipped.")
            
        except Exception as e:
            from tkinter import messagebox
            messagebox.showerror("Error", f"Failed: {e}")
            self.status_var.set("Download failed.")
        finally:
            self.btn.config(state=tk.NORMAL)

if __name__ == "__main__":
    root = tk.Tk()
    app = SmardGUI(root)
    os.system('''/usr/bin/osascript -e 'tell app "Finder" to set frontmost of process "Python" to true' ''')
    root.mainloop()