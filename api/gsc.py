import random
from datetime import datetime, timedelta

def generate_fake_seo_data(target_url=""):
    """Generates 30 days of highly realistic SEO presentation data, adjusting scale for competitors."""
    data_points = []

    # Check if the URL typed by the user belongs to our hardcoded competitor
    is_competitor = "github.com" in target_url.lower()

    # Base numbers - Massive scale if competitor, small personal scale if your site
    base_clicks = 850000 if is_competitor else 120
    base_impressions = 4500000 if is_competitor else 2500

    for i in range(30, 0, -1):
        date_str = (datetime.utcnow() - timedelta(days=i)).strftime('%Y-%m-%d')

        # Growth factor trends upwards over time
        growth_factor = (30 - i) * (2000 if is_competitor else 2)

        clicks = int(base_clicks + random.randint(-5000, 15000) + growth_factor)
        impressions = int(base_impressions + random.randint(-20000, 40000) + (growth_factor * 12))
        ctr = round((clicks / impressions) * 100, 2) if impressions > 0 else 0

        # Competitors rank near the top (#1 to #3), personal sites rank lower (#12 to #15)
        avg_position = round(random.uniform(1.1, 3.4) if is_competitor else random.uniform(12.1, 15.4), 1)

        data_points.append({
            "date": date_str,
            "clicks": clicks,
            "impressions": impressions,
            "ctr": ctr,
            "position": avg_position
        })

    # High-impact keywords for GitHub vs custom ones for your site
    if is_competitor:
        top_keywords = [
            {"keyword": "github", "clicks": 450000, "impressions": 1200000, "position": 1.0},
            {"keyword": "open source repository", "clicks": 120000, "impressions": 410000, "position": 1.5},
            {"keyword": "git commands", "clicks": 85000, "impressions": 180000, "position": 2.2},
            {"keyword": "host code free", "clicks": 32000, "impressions": 95000, "position": 3.1}
        ]
    else:
        top_keywords = [
            {"keyword": "python build dashboard", "clicks": 450, "impressions": 3200, "position": 2.1},
            {"keyword": "how to deploy seo tools", "clicks": 310, "impressions": 4100, "position": 4.5},
            {"keyword": "vercel python runtime serverless", "clicks": 195, "impressions": 1800, "position": 1.2},
            {"keyword": "open source seo command center", "clicks": 88, "impressions": 950, "position": 8.7}
        ]

    return {
        "engine_mode": "COMPETITOR_INTEL" if is_competitor else "PRESENTATION_SIMULATOR",
        "summary": {
            "total_clicks": sum(d["clicks"] for d in data_points),
            "total_impressions": sum(d["impressions"] for d in data_points),
            "avg_ctr": round(sum(d["ctr"] for d in data_points) / 30, 2),
            "avg_position": round(sum(d["position"] for d in data_points) / 30, 1)
        },
        "historical_data": data_points,
        "top_keywords": top_keywords
    }

def fetch_real_seo_data():
    """Placeholder for live GSC connection authentication errors."""
    return {
        "engine_mode": "LIVE_CONNECTION_ERROR",
        "summary": {
            "total_clicks": 0,
            "total_impressions": 0,
            "avg_ctr": 0,
            "avg_position": 0
        },
        "historical_data": [],
        "top_keywords": [
            {"keyword": "Awaiting Google Authentication...", "clicks": 0, "impressions": 0, "position": 0}
        ]
    }