"""
Crawl4AI + Webshare Free Rotating Proxy Example (v1.1.0)
Claim 10 FREE high-speed proxies (1 GB/mo, no credit card):
https://www.webshare.io/?referral_code=dwphcnxprp56
"""
import asyncio
import os
from dotenv import load_dotenv
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig

load_dotenv()


async def crawl_with_rotation(urls: list[str], max_retries: int = 3) -> None:
    user = os.getenv("WEBSHARE_PROXY_USER", "")
    pwd = os.getenv("WEBSHARE_PROXY_PASS", "")
    if not user or not pwd:
        raise RuntimeError(
            "Set WEBSHARE_PROXY_USER and WEBSHARE_PROXY_PASS in .env. "
            "Get 10 FREE proxies (no card): https://www.webshare.io/?referral_code=dwphcnxprp56"
        )

    proxy_url = f"http://{user}:{pwd}@p.webshare.io:80"
    browser_cfg = BrowserConfig(headless=True, proxy=proxy_url)
    run_cfg = CrawlerRunConfig(word_count_threshold=15, bypass_cache=True)

    async with AsyncWebCrawler(config=browser_cfg) as crawler:
        for url in urls:
            for attempt in range(1, max_retries + 1):
                result = await crawler.arun(url=url, config=run_cfg)
                if result.success and result.status_code == 200:
                    print(f"[OK attempt={attempt}] {url} -> {len(result.markdown)} markdown chars")
                    break
                print(f"[RETRY attempt={attempt}] {url} status={result.status_code}")


if __name__ == "__main__":
    asyncio.run(crawl_with_rotation(["https://httpbin.org/ip", "https://example.com"]))
