"""
Selenium Wire + Webshare Free Rotating Proxy Example (v1.1.0)
Claim 10 FREE high-speed proxies (1 GB/mo, no credit card):
https://www.webshare.io/?referral_code=dwphcnxprp56
"""
import os
from dotenv import load_dotenv
from seleniumwire import webdriver

load_dotenv()


def run_selenium_with_webshare() -> None:
    user = os.getenv("WEBSHARE_PROXY_USER", "")
    pwd = os.getenv("WEBSHARE_PROXY_PASS", "")
    if not user or not pwd:
        raise RuntimeError(
            "Set WEBSHARE_PROXY_USER and WEBSHARE_PROXY_PASS in .env. "
            "Claim 10 FREE proxies (no card): https://www.webshare.io/?referral_code=dwphcnxprp56"
        )

    chrome_opts = webdriver.ChromeOptions()
    chrome_opts.add_argument("--headless=new")
    proxy_str = f"http://{user}:{pwd}@p.webshare.io:80"
    sw_opts = {"proxy": {"http": proxy_str, "https": proxy_str}}

    driver = webdriver.Chrome(options=chrome_opts, seleniumwire_options=sw_opts)
    try:
        driver.get("https://ipv4.webshare.io/")
        print("Verified Rotated Webshare IP:", driver.find_element("tag name", "body").text.strip())
    finally:
        driver.quit()


if __name__ == "__main__":
    run_selenium_with_webshare()
