from flask import Flask, jsonify, request
from flask_cors import CORS
import db
import fetch_data
import sqlite3
import os 
from datetime import datetime
import json 
import traceback

app = Flask(__name__)
CORS(app)
DB_PATH = os.path.join(os.path.dirname(__file__), "data_cache.db")


@app.route("/api/states")
def get_states():
    """Return unique states from DB."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT DISTINCT state FROM mgnrega_records ORDER BY state")
        rows = cur.fetchall()
        conn.close()

        states = [{"id": f"{i+1:02d}", "name": r[0]} for i, r in enumerate(rows) if r[0]]
        return jsonify(states)
    except Exception as e:
        print("❌ Error in /api/states:", e)
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route("/api/districts/<state_id>")
def get_districts(state_id):
    """Return districts for a given state id."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()

        # get state name by index
        cur.execute("SELECT DISTINCT state FROM mgnrega_records ORDER BY state")
        all_states = [r[0] for r in cur.fetchall()]
        conn.close()

        if not all_states:
            return jsonify([])

        state_idx = int(state_id) - 1
        if state_idx < 0 or state_idx >= len(all_states):
            return jsonify({"error": "Invalid state id"}), 400

        state_name = all_states[state_idx]

        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute(
            "SELECT DISTINCT district FROM mgnrega_records WHERE state = ? ORDER BY district",
            (state_name,),
        )
        districts = [r[0] for r in cur.fetchall()]
        conn.close()

        return jsonify(districts)
    except Exception as e:
        print("❌ Error in /api/districts:", e)
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route("/api/local/district/<district>")
def get_local_district_data(district):
    """Return cached MGNREGA data for a given district."""
    try:
        print(f"➡️ Received request for district: {district}")
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

        cur.execute(
            """
            SELECT record_json, fetched_at
            FROM mgnrega_records
            WHERE district LIKE ?
            ORDER BY fetched_at DESC
            LIMIT 200
            """,
            (f"%{district}%",),
        )
        rows = cur.fetchall()
        conn.close()

        if not rows:
            print(f"⚠️ No cached data found for {district}")
            return jsonify({"error": "No data found"}), 404

        records = []
        for r in rows:
            try:
                parsed = json.loads(r["record_json"])
                parsed["_fetched_at"] = r["fetched_at"]
                records.append(parsed)
            except Exception as e:
                print("⚠️ Skipping invalid record:", e)

        print(f"✅ Returning {len(records)} records for {district}")
        return jsonify(
            {
                "district": district,
                "count": len(records),
                "records": records,
                "last_updated": records[0].get("_fetched_at") if records else None,
            }
        )
    except Exception as e:
        print("❌ ERROR in /api/local/district:", e)
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500
    
@app.route("/api/local/district/<district_id>/trend")
def get_trend(district_id):
    import random, datetime
    today = datetime.date.today()
    data = []
    for i in range(6):  # last 6 months
        month = (today - datetime.timedelta(days=30*i)).strftime("%b %Y")
        data.append({
            "month": month,
            "works_completed": random.randint(500, 1500),
            "avg_wage": random.randint(200, 350),
        })
    return jsonify({"trend": list(reversed(data))})



if __name__ == "__main__":
    app.run(debug=True)
