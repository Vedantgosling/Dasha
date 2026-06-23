import requests
import json

# Put your API key here (or leave it blank to test Google's unauthenticated tier)
PAGESPEED_API_KEY = "AIzaSyCee63jYoN67ZeIAY2yR3_PjVoyGUFyF6Y"
TARGET_URL = "https://verisimilitude.uk"

print(f"📡 Sending test request to Google PageSpeed for: {TARGET_URL}...")

endpoint = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"
params = {
    "url": TARGET_URL,
    "category": "performance",
    "strategy": "mobile"
}

# Only add the key if you provided one
if PAGESPEED_API_KEY and PAGESPEED_API_KEY != "YOUR_PASTED_API_KEY_HERE":
    params["key"] = PAGESPEED_API_KEY

try:
    # We use a 45-second timeout because PageSpeed can take a long time
    response = requests.get(endpoint, params=params, timeout=45)

    print(f"\n--- GOOGLE HTTP STATUS CODE: {response.status_code} ---")

    if response.status_code == 200:
        res_data = response.json()
        lighthouse = res_data.get("lighthouseResult", {})
        score = lighthouse.get("categories", {}).get("performance", {}).get("score", 0) * 100
        print(f"✅ SUCCESS! Performance Score: {score}")
    else:
        # If it fails, print EXACTLY what Google says the error is
        print(f"❌ FAILED!")
        print(json.dumps(response.json(), indent=2))

except requests.exceptions.Timeout:
    print("❌ ERROR: The request timed out (Google took more than 45 seconds to reply).")
except Exception as e:
    print(f"❌ ERROR: A connection problem occurred: {e}")