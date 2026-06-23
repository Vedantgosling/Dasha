import os
import requests
from dotenv import load_dotenv

# Load the environment variables from the .env file
load_dotenv()
API_KEY = os.getenv("PAGESPEED_API_KEY")


def fetch_live_pagespeed(target_url):
    """Hits the official Google PageSpeed API to get real mobile performance scores."""

    if not API_KEY:
        return {
            "status": "ERROR",
            "error": "PAGESPEED_API_KEY is not set. Add it to your .env file."
        }

    endpoint = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"
    params = {
        "url": target_url,
        "key": API_KEY,
        "category": "performance",
        "strategy": "mobile"  # Mobile performance is what Google uses for SEO ranking
    }

    try:
        response = requests.get(endpoint, params=params, timeout=30)
        if response.status_code != 200:
            return {
                "status": "ERROR",
                "error": f"Google API returned status code {response.status_code}: {response.text[:200]}"
            }

        res_data = response.json()

        # Digging into Google's deep JSON response to extract exactly what we need
        lighthouse = res_data.get("lighthouseResult", {})
        audits = lighthouse.get("audits", {})

        return {
            "status": "LIVE_DATA",
            "score": int(lighthouse.get("categories", {}).get("performance", {}).get("score", 0) * 100),
            "fcp": audits.get("first-contentful-paint", {}).get("displayValue", "N/A"),
            "lcp": audits.get("largest-contentful-paint", {}).get("displayValue", "N/A"),
            "cls": audits.get("cumulative-layout-shift", {}).get("displayValue", "N/A"),
        }
    except requests.exceptions.Timeout:
        return {"status": "ERROR", "error": "PageSpeed API request timed out after 30 seconds."}
    except Exception as e:
        return {"status": "ERROR", "error": f"Failed to connect to PageSpeed API: {str(e)}"}