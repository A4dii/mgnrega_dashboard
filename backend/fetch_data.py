import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("API_KEY")

def fetch_from_api(district_id):
    try:
        resource_id = "9ef84268-d588-465a-a308-a864a43d0070"  # example dataset
        url = f"https://api.data.gov.in/resource/{resource_id}"

        params = {
            "api-key": API_KEY,   # ✅ correct field name
            "format": "json",
            "limit": 10
        }

        response = requests.get(url, params=params)
        print("Fetching data from:", response.url)

        if response.status_code == 200:
            return response.json()
        else:
            print("API error:", response.text)
            return None
    except Exception as e:
        print("Error fetching data:", e)
        return None
