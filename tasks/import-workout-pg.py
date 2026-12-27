import os
import sys
import json
import glob
import zipfile
import tempfile
import shutil
import psycopg2
from datetime import datetime

# --- Configuration ---
FTB_FILE = "/home/karev/docker/nc/data/prrt/files/Fitotrack/fitotrack-backup.ftb"
DB_HOST = "localhost"
DB_PORT = 5432
DB_NAME = "rpg_stats"
DB_USER = "rpg_user"
DB_PASS = "rpg_password"

def init_db(conn):
    with conn.cursor() as cur:
        # Drop old table to ensure clean schema with UNIQUE constraint
        cur.execute("DROP TABLE IF EXISTS workouts;")
        cur.execute("""
            CREATE TABLE workouts (
                id SERIAL PRIMARY KEY,
                start_time TIMESTAMP UNIQUE,
                distance_meters NUMERIC,
                duration_seconds NUMERIC,
                average_heartrate NUMERIC
            );
        """)
    conn.commit()
    print("✅ Database schema initialized (dropped old table, created new with UNIQUE constraint)")

def parse_workout(filepath):
    with open(filepath, 'r') as f:
        data = json.load(f)
    
    workout = data.get('workout', {})
    samples = data.get('samples', [])
    
    distance_meters = workout.get('distance', 0)
    duration_ms = workout.get('totalDuration', 0)
    duration_seconds = duration_ms / 1000.0 if duration_ms else 0
    
    start_time = None
    if samples:
        first_ts = samples[0].get('timestamp', 0)
        if first_ts > 1000000000000:
            start_time = datetime.fromtimestamp(first_ts / 1000.0)
    
    avg_hr = None # Fitotrack JSON structure for HR varies, leaving NULL for now
    
    if not start_time:
        return None
        
    return {
        'start_time': start_time,
        'distance_meters': distance_meters,
        'duration_seconds': duration_seconds,
        'average_heartrate': avg_hr
    }

def main():
    if not os.path.exists(FTB_FILE):
        print(f"❌ Error: Backup file not found at {FTB_FILE}")
        sys.exit(1)

    print(f"📦 Processing backup: {FTB_FILE}")
    
    try:
        conn = psycopg2.connect(host=DB_HOST, port=DB_PORT, dbname=DB_NAME, user=DB_USER, password=DB_PASS)
        init_db(conn)
    except Exception as e:
        print(f"❌ DB Connection failed: {e}")
        sys.exit(1)

    temp_dir = tempfile.mkdtemp()
    try:
        with zipfile.ZipFile(FTB_FILE, 'r') as zip_ref:
            zip_ref.extractall(temp_dir)
        
        json_files = sorted(glob.glob(os.path.join(temp_dir, 'workout_*.json')))
        print(f"🔍 Found {len(json_files)} workout files.")
        
        imported = 0
        for jf in json_files:
            w = parse_workout(jf)
            if w:
                try:
                    with conn.cursor() as cur:
                        cur.execute("""
                            INSERT INTO workouts (start_time, distance_meters, duration_seconds, average_heartrate)
                            VALUES (%s, %s, %s, %s)
                            ON CONFLICT (start_time) DO NOTHING;
                        """, (w['start_time'], w['distance_meters'], w['duration_seconds'], w['average_heartrate']))
                    imported += 1
                except Exception as e:
                    print(f"⚠️ Error inserting {jf}: {e}")
                    conn.rollback() # Rollback transaction on error to continue
        
        conn.commit()
        print(f"✅ Imported {imported} workouts into PostgreSQL")
        
        # Verify latest entry
        with conn.cursor() as cur:
            cur.execute("SELECT start_time, distance_meters FROM workouts ORDER BY start_time DESC LIMIT 1")
            row = cur.fetchone()
            if row:
                print(f"🏃 Latest run: {row[0]} ({row[1]}m)")
        
    finally:
        shutil.rmtree(temp_dir)
        conn.close()

if __name__ == "__main__":
    main()
