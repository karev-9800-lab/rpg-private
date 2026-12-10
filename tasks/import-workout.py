#!/usr/bin/env python3
import os
import glob
import psycopg2
import xml.etree.ElementTree as ET
from datetime import datetime
from math import radians, sin, cos, sqrt, atan2
from dotenv import load_dotenv

load_dotenv()

NEXTCLOUD_WORKOUT_DIR = next((p for p in [os.getenv("FITOTRACK_DIR", ""), "/nc_data/prrt/files/Fitotrack/", "/home/karev/docker/nc/data/prrt/files/Fitotrack/"] if p and os.path.isdir(p)), "/home/karev/docker/nc/data/prrt/files/Fitotrack/")
PROCESSED_DIR = os.path.join(NEXTCLOUD_WORKOUT_DIR, "processed") + "/"

DB_HOST = os.getenv('DB_PG', 'localhost')
DB_NAME = os.getenv('DB_NAME', 'rpg_stats')
DB_USER = os.getenv('DB_USER', 'rpg_user')
DB_PASS = os.getenv('DB_PASS')
DB_PORT = os.getenv('DB_PORT', '5432')


def haversine(lat1, lon1, lat2, lon2):
    R = 6371000
    lat1_r = radians(lat1)
    lat2_r = radians(lat2)
    delta_lat = radians(lat2 - lat1)
    delta_lon = radians(lon2 - lon1)
    a = sin(delta_lat / 2) ** 2 + cos(lat1_r) * cos(lat2_r) * sin(delta_lon / 2) ** 2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))
    return R * c


def parse_gpx(file_path):
    tree = ET.parse(file_path)
    root = tree.getroot()
    ns = {'gp': 'http://www.topografix.com/GPX/1/1'}
    
    points = []
    start_time = None
    end_time = None
    
    for trkpt in root.findall('.//gp:trkpt', ns):
        lat = float(trkpt.get('lat'))
        lon = float(trkpt.get('lon'))
        time_elem = trkpt.find('gp:time', ns)
        if time_elem is not None and time_elem.text:
            point_time = datetime.fromisoformat(time_elem.text.replace('Z', '+00:00'))
            if start_time is None:
                start_time = point_time
            end_time = point_time
        points.append({'lat': lat, 'lon': lon})
    
    if len(points) < 2:
        return None
    
    total_distance = 0
    for i in range(1, len(points)):
        dist = haversine(points[i-1]['lat'], points[i-1]['lon'], points[i]['lat'], points[i]['lon'])
        total_distance += dist
    
    duration = int((end_time - start_time).total_seconds()) if start_time and end_time else 0
    
    return {
        'start_time': start_time,
        'distance': int(total_distance),
        'duration': duration
    }


def main():
    print("=" * 60)
    print("🏃 ИМПОРТ ТРЕНИРОВОК (с дистанцией и длительностью)")
    print("=" * 60)
    
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    
    gpx_files = glob.glob(os.path.join(NEXTCLOUD_WORKOUT_DIR, "*.gpx"))
    print(f"\n📁 Найдено GPX файлов: {len(gpx_files)}")
    
    if len(gpx_files) == 0:
        print("   Нет файлов для обработки")
        return
    
    conn = psycopg2.connect(
        host=DB_HOST, database=DB_NAME,
        user=DB_USER, password=DB_PASS, port=DB_PORT
    )
    cur = conn.cursor()
    
    # Убедимся, что колонка duration_seconds существует
    cur.execute("ALTER TABLE workouts ADD COLUMN IF NOT EXISTS duration_seconds INT")
    conn.commit()
    
    imported = 0
    errors = 0
    
    for file_path in gpx_files:
        file_name = os.path.basename(file_path)
        print(f"\n📄 {file_name}")
        
        try:
            data = parse_gpx(file_path)
            if data:
                print(f"    📍 Время: {data['start_time']}")
                print(f"    📏 Дистанция: {data['distance']} м")
                print(f"    ⏱️ Длительность: {data['duration']} сек ({data['duration']//60} мин)")
                
                cur.execute("""
                    INSERT INTO workouts (start_time, distance_meters, duration_seconds, gpx_file_name)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (gpx_file_name) DO UPDATE SET
                        start_time = EXCLUDED.start_time,
                        distance_meters = EXCLUDED.distance_meters,
                        duration_seconds = EXCLUDED.duration_seconds
                """, (data['start_time'], data['distance'], data['duration'], file_name))
                conn.commit()
                
                new_path = os.path.join(PROCESSED_DIR, file_name)
                os.rename(file_path, new_path)
                print(f"    ✅ Импортировано")
                imported += 1
            else:
                errors += 1
        except Exception as e:
            print(f"    ❌ Ошибка: {e}")
            errors += 1
    
    cur.close()
    conn.close()
    
    print(f"\n📊 ИТОГ:")
    print(f"   ✅ Импортировано: {imported}")
    print(f"   ❌ Ошибок: {errors}")


if __name__ == "__main__":
    main()

