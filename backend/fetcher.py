# backend/fetcher.py
import os
import sqlite3
import json
from datetime import datetime
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("API_KEY")
RESOURCE_ID = os.getenv("RESOURCE_ID", "05e1c8b0-dbb8-4b2e-8a91-f9a8e58c63f6")
DATA_GOV_URL = f"https://api.data.gov.in/resource/{RESOURCE_ID}"
DB_PATH = "data_cache.db"
FETCH_LIMIT = 1000

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS mgnrega_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            state TEXT,
            district TEXT,
            fin_year TEXT,
            households_worked INTEGER,
            persondays_generated INTEGER,
            total_expenditure REAL,
            record_json TEXT,
            fetched_at TIMESTAMP
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS fetch_meta (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    """)
    conn.commit()
    conn.close()

def save_records(records):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    for rec in records:
        state = rec.get("state_name", "")
        district = rec.get("district_name", "")
        fin_year = rec.get("fin_year", "")
        raw = json.dumps(rec, ensure_ascii=False)
        c.execute("""
            INSERT INTO mgnrega_records (state, district, fin_year, record_json, fetched_at)
            VALUES (?, ?, ?, ?, ?)
        """, (state, district, fin_year, raw, datetime.utcnow().isoformat()))
    c.execute("REPLACE INTO fetch_meta (key, value) VALUES (?, ?)", ("last_fetch", datetime.utcnow().isoformat()))
    conn.commit()
    conn.close()

def fetch_from_api(limit=FETCH_LIMIT, state_name=None):
    params = {
        "api-key": API_KEY,
        "format": "json",
        "limit": limit
    }
    if state_name:
        params["filters[state_name]"] = state_name

    try:
        r = requests.get(DATA_GOV_URL, params=params, timeout=30)
        print("Fetching URL:", r.url)
        r.raise_for_status()
        return r.json().get("records", [])
    except Exception as e:
        print("Fetch failed:", e)
        return []

if __name__ == "__main__":
    print("Starting MGNREGA fetcher...")
    if not API_KEY:
        print("ERROR: API_KEY not found in .env file")
        raise SystemExit(1)

    init_db()
    records = fetch_from_api(limit=FETCH_LIMIT, state_name="MAHARASHTRA")
    print("Fetched records:", len(records))
    if records:
        save_records(records)
        print("Saved records to", DB_PATH)
    else:
        print("No records fetched.")
