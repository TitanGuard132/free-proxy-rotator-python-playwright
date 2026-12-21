"""
Zero-Ban Rotating Proxy Client for Python (HTTP & SOCKS5)
Step 1: Get 10 FREE high-speed proxies (1 GB/mo, NO credit card needed):
        https://www.webshare.io/?referral_code=dwphcnxprp56
Step 2: Export WEBSHARE_API_KEY in .env (or paste your free proxy list)
Step 3: Run `python proxy_rotator.py`
"""
import os
import random
import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("WEBSHARE_API_KEY", "")
WEBSHARE_LIST_ENDPOINT = "https://proxy.webshare.io/api/v2/proxy/list/?mode=direct&page=1&page_size=100"

def fetch_proxies(api_key: str):
    if not api_key:
        raise ValueError(
            "Missing WEBSHARE_API_KEY. Claim 10 FREE proxies (no credit card) at "
            "https://www.webshare.io/?referral_code=dwphcnxprp56 and copy your API key."
        )
    resp = requests.get(WEBSHARE_LIST_ENDPOINT, headers={"Authorization": f"Token {api_key}"}, timeout=15)
    resp.raise_for_status()
    proxies = []
    for item in resp.json().get("results", []):
        if item.get("valid"):
            auth = f"{item['username']}:{item['password']}@{item['proxy_address']}:{item['port']}"
            proxies.append(f"http://{auth}")
    return proxies

def get_with_rotation(url: str, proxies: list, retries: int = 3):
    for attempt in range(1, retries + 1):
        proxy = random.choice(proxies)
        try:
            r = requests.get(url, proxies={"http": proxy, "https": proxy}, timeout=15)
            if r.status_code == 200:
                return r
        except requests.RequestException as exc:
            print(f"[Attempt {attempt}] Switching proxy after error: {exc}")
    raise RuntimeError("All retry attempts failed.")

if __name__ == "__main__":
    pool = fetch_proxies(API_KEY)
    print(f"Loaded {len(pool)} live Webshare proxies.")
    res = get_with_rotation("https://ipv4.webshare.io/", pool)
    print("Verified Rotating Exit IP:", res.text.strip())