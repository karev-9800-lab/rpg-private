#!/usr/bin/env python3
"""
Fitotrack Workout Importer (Grafana CSV Edition)
Writes directly to the Grafana-mounted CSV folder.
"""
import os
import sys
import json
import glob
import zipfile
import tempfile
import shutil
from datetime import datetime

# --- Configuration ---
FTB_FILE = "/home/karev/docker/nc/data/prrt/files/Fitotrack/fitotrack-backup.ftb"
# Write directly to the Grafana-visible CSV folder!
CSV_FILE = "/home/karev/docker/tasks/grafana_data/csv/fitotrack.csv"

def parse_workout_json(filepath):
    """Extract metadata from a single workout JSON file."""
    with open(filepath, 'r') as f:
        data = json.load(f)
    
    timestamps = []
    duration = 0
    
    def extract_data(obj):
        nonlocal duration
        if isinstance(obj, dict):
            if 'duration' in obj and isinstance(obj['duration'], (int, float)):
                duration = obj['duration']
            for k, v in obj.items():
                if 'time' in k.lower() and isinstance(v, (int, float)) and v > 1000000000000:
                    timestamps.append(v)
                else:
                    extract_data(v)
        elif isinstance(obj, list):
            for item in obj:
                extract_data(item)

    extract_data(data)
    
    if not timestamps:
        return None
        
    start_time = min(timestamps)
    end_time = max(timestamps)
    
    return {
        'start_time': start_time,
        'end_time': end_time,
        'duration_ms': duration,
        'date_str': datetime.fromtimestamp(start_time / 1000).strftime('%Y-%m-%d %H:%M:%S')
    }

def main():
    if not os.path.exists(FTB_FILE):
        print(f"❌ Error: Backup file not found at {FTB_FILE}")
        sys.exit(1)

    print(f"📦 Processing backup: {FTB_FILE}")
    
    temp_dir = tempfile.mkdtemp()
    try:
        with zipfile.ZipFile(FTB_FILE, 'r') as zip_ref:
            zip_ref.extractall(temp_dir)
        
        json_files = sorted(glob.glob(os.path.join(temp_dir, 'workout_*.json')))
        print(f"🔍 Found {len(json_files)} workout files.")
        
        workouts = []
        for json_file in json_files:
            data = parse_workout_json(json_file)
            if data:
                workouts.append(data)
        
        # Sort by date (newest first)
        workouts.sort(key=lambda x: x['start_time'], reverse=True)
        
        # Write CSV
        with open(CSV_FILE, 'w') as f:
            f.write("date_str,start_time,end_time,duration_ms\n")
            for w in workouts:
                f.write(f"{w['date_str']},{w['start_time']},{w['end_time']},{w['duration_ms']}\n")
        
        print(f"✅ Updated {CSV_FILE} with {len(workouts)} workouts.")
        print(f"\n🏃‍♂️ Last 5 workouts:")
        for w in workouts[:5]:
            print(f"   - {w['date_str']} (Duration: {w['duration_ms']/1000:.1f}s)")

    finally:
        shutil.rmtree(temp_dir)

if __name__ == "__main__":
    main()
