import requests
import json

CATALOG_URL = (
    "https://tcp-us-prod-rnd.shl.com/voiceRater/"
    "shl-ai-hiring/shl_product_catalog.json"
)

def load_catalog():
    try:
        response = requests.get(CATALOG_URL, timeout=30)

        text_data = response.text

        data = json.loads(text_data, strict=False)

        catalog = []

        for item in data:
            catalog.append({
                "name": item.get("name", ""),
                "url": item.get("url", ""),
                "description": item.get("description", ""),
                "test_type": item.get("test_type", "Unknown")
            })

        return catalog

    except Exception as e:
        print("Catalog load failed:", e)
        return []