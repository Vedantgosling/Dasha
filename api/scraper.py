import requests
from bs4 import BeautifulSoup
import os

def run_seo_scrape(target_url):
    """Uses Nimbleway (or standard requests) to extract On-Page SEO data."""

    # If you have a Nimbleway API key, set it up here as a proxy
    #a7fdc4865c9545ebb5f4483e896b9de1c48a8836f63e4f5c8d02b5a90fffd368
    # NIMBLE_USER = os.getenv("NIMBLE_USER")
    # NIMBLE_PASS = os.getenv("NIMBLE_PASS")
    # proxies = { "http": f"http://{NIMBLE_USER}:{NIMBLE_PASS}@proxy.nimbleway.com:7000", "https": f"http://{NIMBLE_USER}:{NIMBLE_PASS}@proxy.nimbleway.com:7000" }

    try:
        # Pass `proxies=proxies` to requests.get if using Nimbleway
        response = requests.get(target_url, timeout=15)
        soup = BeautifulSoup(response.text, 'html.parser')

        # Extract SEO elements
        title = soup.title.string if soup.title else "Missing Title"
        h1 = soup.find('h1').text.strip() if soup.find('h1') else "No H1 Found"

        meta_desc_tag = soup.find('meta', attrs={'name': 'description'})
        meta_desc = meta_desc_tag['content'] if meta_desc_tag else "Missing Description"

        return {
            "status": "SUCCESS",
            "title_length": len(title),
            "title_text": title,
            "h1_found": "Yes" if h1 != "No H1 Found" else "No",
            "meta_desc_length": len(meta_desc) if meta_desc != "Missing Description" else 0
        }

    except Exception as e:
        return {"status": "ERROR", "message": str(e)}