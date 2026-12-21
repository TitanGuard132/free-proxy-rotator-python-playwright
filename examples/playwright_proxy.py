"""
Playwright Headless Browser With Automatic Proxy Authentication & Rotation
Claim 10 FREE proxies (no credit card required): https://www.webshare.io/?referral_code=dwphcnxprp56
"""
import os
from playwright.sync_api import sync_playwright
from dotenv import load_dotenv

load_dotenv()

def run_playwright_with_proxy(target_url: str = "https://ipv4.webshare.io/"):
    server = os.getenv("PROXY_SERVER", "http://p.webshare.io:80")
    username = os.getenv("PROXY_USERNAME", "")
    password = os.getenv("PROXY_PASSWORD", "")
    if not username or not password:
        raise ValueError("Set PROXY_USERNAME and PROXY_PASSWORD from https://www.webshare.io/?referral_code=dwphcnxprp56")
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            proxy={"server": server, "username": username, "password": password},
        )
        page = browser.new_page()
        page.goto(target_url, timeout=30000)
        print("Playwright Exit IP:", page.inner_text("body").strip())
        browser.close()

if __name__ == "__main__":
    run_playwright_with_proxy()