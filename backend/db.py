import sqlite3
import json

def init_db():
    conn = sqlite3.connect("data_cache.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS district_cache (
            district_id TEXT PRIMARY KEY,
            data TEXT
        )
    """)
    conn.commit()
    conn.close()

def save_district_data(district_id, data):
    conn = sqlite3.connect("data_cache.db")
    c = conn.cursor()
    c.execute("REPLACE INTO district_cache (district_id, data) VALUES (?, ?)",
              (district_id, json.dumps(data)))
    conn.commit()
    conn.close()

def get_district_data(district_id):
    conn = sqlite3.connect("data_cache.db")
    c = conn.cursor()
    c.execute("SELECT data FROM district_cache WHERE district_id = ?", (district_id,))
    row = c.fetchone()
    conn.close()
    return json.loads(row[0]) if row else None
