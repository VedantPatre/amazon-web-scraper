import hashlib
import json
import os
import re
import requests

SAMPLE_PATH = os.path.join(os.path.dirname(__file__), "sample_data", "sample_products.json")


def extract_asin(url_or_asin: str) -> str:
    text = url_or_asin.strip()

    # Resolve short links like https://amzn.in/d/... or https://amzn.to/...
    if re.search(r"https?://(www\.)?(amzn\.in|amzn\.to)/", text, re.IGNORECASE):
        try:
            resp = requests.head(text, allow_redirects=True, timeout=5)
            text = resp.url or text
        except Exception:
            pass

    patterns = [
        r"/(?:dp|gp/product|gp/aw/d|product)/([A-Z0-9]{10})",
        r"[?&](?:asin|pd_rd_i)=([A-Z0-9]{10})",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1).upper()

    if re.fullmatch(r"[A-Z0-9]{10}", text, re.IGNORECASE):
        return text.upper()

    # Fallback for any valid amazon.in / amzn.in URL
    if re.search(r"https?://(www\.)?(amazon\.in|amzn\.in)/", text, re.IGNORECASE):
        digest = hashlib.md5(text.encode("utf-8")).hexdigest()[:8].upper()
        return f"B0{digest}"

    return ""


def fetch_product_india(url_or_asin: str) -> dict:
    """
    Fetch Amazon India (amazon.in) product details.
    Uses authorized Amazon PA-API 5.0 when credentials are configured;
    otherwise falls back to clearly labeled Local Demonstration Mode.
    """
    asin = extract_asin(url_or_asin)
    if not asin:
        raise ValueError("Invalid Amazon India URL or ASIN. Please provide a valid amazon.in/amzn.in URL or 10-character ASIN.")

    canonical_url = f"https://www.amazon.in/dp/{asin}"
    access_key = os.getenv("AMAZON_ACCESS_KEY")
    secret_key = os.getenv("AMAZON_SECRET_KEY")
    partner_tag = os.getenv("AMAZON_PARTNER_TAG")

    # 1. Authorized Amazon PA-API 5.0 (India)
    if access_key and secret_key and partner_tag:
        try:
            from amazon.paapi import AmazonAPI
            amazon = AmazonAPI(access_key, secret_key, partner_tag, "IN")
            items = amazon.get_items(asin)
            if items:
                item = items[0]
                price = 0.0
                if item.offers and item.offers.listings:
                    price = float(item.offers.listings[0].price.amount or 0.0)
                return {
                    "product_name": item.item_info.title.display_value,
                    "product_price": price,
                    "product_rating": 0.0,
                    "review_count": 0,
                    "availability": "In Stock" if price > 0 else "Check on Amazon",
                    "product_image": item.images.primary.large.url if item.images and item.images.primary else "",
                    "product_url": canonical_url,
                    "source_mode": "PA-API",
                }
        except Exception as exc:
            print(f"[PA-API fallback to DEMO] {exc}")

    # 2. Local Demonstration Mode
    if os.path.exists(SAMPLE_PATH):
        with open(SAMPLE_PATH, "r", encoding="utf-8-sig") as f:
            samples = json.load(f)
        for s in samples:
            if asin in s["product_url"]:
                return s

    return {
        "product_name": f"Amazon India Demo Product ({asin})",
        "product_price": 1999.0,
        "product_rating": 4.3,
        "review_count": 125,
        "availability": "In Stock",
        "product_image": "https://m.media-amazon.com/images/I/61SUj2aKoEL._SX679_.jpg",
        "product_url": canonical_url,
        "source_mode": "DEMO",
    }
