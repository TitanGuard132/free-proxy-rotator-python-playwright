"""
LangChain WebBaseLoader + Webshare Free Rotating Proxy Example (v1.2.0)
Claim 10 FREE permanent proxies (1 GB/mo, zero credit card required):
https://www.webshare.io/?referral_code=dwphcnxprp56
"""
import os
from dotenv import load_dotenv
from langchain_community.document_loaders import WebBaseLoader

load_dotenv()


def load_docs_via_webshare(urls: list[str]):
    user = os.getenv("WEBSHARE_PROXY_USER", "")
    pwd = os.getenv("WEBSHARE_PROXY_PASS", "")
    if not user or not pwd:
        raise RuntimeError(
            "Set WEBSHARE_PROXY_USER and WEBSHARE_PROXY_PASS in .env. "
            "Claim 10 FREE proxies (no card): https://www.webshare.io/?referral_code=dwphcnxprp56"
        )

    proxy_url = f"http://{user}:{pwd}@p.webshare.io:80"
    loader = WebBaseLoader(
        web_paths=urls,
        proxies={"http": proxy_url, "https": proxy_url},
        requests_kwargs={"timeout": 20},
    )
    docs = loader.load()
    for doc in docs:
        src = doc.metadata.get("source", "unknown")
        print(f"[LANGCHAIN OK] {src} -> {len(doc.page_content)} chars extracted")
    return docs


if __name__ == "__main__":
    load_docs_via_webshare(["https://httpbin.org/ip", "https://example.com"])
