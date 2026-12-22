"""
1-Command Proxy Latency & Exit-IP Rotation Benchmarker (v1.2.0)
Verifies rotated IPs, HTTP 200 rate, and response time on Webshare's 10 FREE proxies.
Claim 10 FREE proxies (1 GB/mo, zero credit card):
https://www.webshare.io/?referral_code=dwphcnxprp56
"""
import os
import time
import requests
from dotenv import load_dotenv

load_dotenv()


def benchmark_rotation(runs: int = 5) -> None:
    user = os.getenv("WEBSHARE_PROXY_USER", "")
    pwd = os.getenv("WEBSHARE_PROXY_PASS", "")
    if not user or not pwd:
        raise RuntimeError(
            "Set WEBSHARE_PROXY_USER and WEBSHARE_PROXY_PASS in .env. "
            "Claim 10 FREE proxies (no card): https://www.webshare.io/?referral_code=dwphcnxprp56"
        )

    proxy = f"http://{user}:{pwd}@p.webshare.io:80"
    proxies = {"http": proxy, "https": proxy}
    seen_ips = set()
    latencies = []

    print(f"Benchmarking {runs} sequential requests through p.webshare.io:80 ...")
    for idx in range(1, runs + 1):
        t0 = time.perf_counter()
        resp = requests.get("https://ipv4.webshare.io/", proxies=proxies, timeout=15)
        ms = round((time.perf_counter() - t0) * 1000, 1)
        ip = resp.text.strip()
        seen_ips.add(ip)
        latencies.append(ms)
        print(f"  Run #{idx}: HTTP {resp.status_code} | Exit IP={ip} | {ms} ms")

    avg_ms = round(sum(latencies) / len(latencies), 1)
    print(f"\nSummary: {len(seen_ips)}/{runs} unique IPs rotated | Avg latency: {avg_ms} ms")


if __name__ == "__main__":
    benchmark_rotation(5)
