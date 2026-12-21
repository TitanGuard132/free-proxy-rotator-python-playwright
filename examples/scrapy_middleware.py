"""
Drop-In Scrapy Rotating Proxy Middleware (Works With Webshare Free 10-Proxy Tier & Rotating Residential)
Get 10 FREE proxies (no credit card): https://www.webshare.io/?referral_code=dwphcnxprp56
"""
import base64
import random

class WebshareRotatingProxyMiddleware:
    def __init__(self, proxy_list):
        self.proxy_list = proxy_list

    @classmethod
    def from_crawler(cls, crawler):
        return cls(crawler.settings.getlist("WEBSHARE_PROXIES", []))

    def process_request(self, request, spider):
        if not self.proxy_list:
            return
        host, port, user, pwd = random.choice(self.proxy_list).split(":")
        request.meta["proxy"] = f"http://{host}:{port}"
        token = base64.b64encode(f"{user}:{pwd}".encode()).decode()
        request.headers["Proxy-Authorization"] = f"Basic {token}"