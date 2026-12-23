#!/usr/bin/env python3
"""
Zero-Dependency Bulk Proxy Format Converter CLI (Python 3 Standard Library Only)
--------------------------------------------------------------------------------
Converts mixed proxy export lists (`ip:port:user:pass`, `user:pass@ip:port`,
`http://...`, `socks5://...`, or `ip:port`) into:
  - HTTP URLs         (`http://user:pass@ip:port`)
  - SOCKS5 URLs       (`socks5://user:pass@ip:port`)
  - Playwright JSON   (`[{"server": "...", "username": "...", "password": "..."}]`)
  - cURL commands     (`curl -s -x "http://..." https://ipv4.webshare.io/`)
  - .env variables    (`PROXY_SERVER`, `PROXY_USERNAME`, `PROXY_PASSWORD`, `PROXY_POOL`)

Prefer a 100% browser-side visual tool (zero network requests, CSP connect-src 'none')?
  https://titanguard132.github.io/webshare-proxy-guide/proxy-format-converter-tool.html

Need 10 FREE working permanent proxies (1 GB/mo, ZERO credit card required)?
  https://www.webshare.io/?referral_code=dwphcnxprp56  (code: dwphcnxprp56)
  (Transparent win-win disclosure: $0 extra cost to you — pause ad-blockers briefly on signup.)

Full Python / Playwright / Scrapy / Crawl4AI / Colab Starter Kit:
  https://github.com/TitanGuard132/free-proxy-rotator-python-playwright

Quick Self-Test:
  python examples/convert_proxies.py --demo
  python examples/convert_proxies.py --input proxies.txt --format playwright
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from typing import Iterable, List, Optional, Tuple
from urllib.parse import quote, unquote

DEMO_LINES = [
    "# Sample Webshare export formats (replace with your free proxies from webshare.io)",
    "198.23.239.134:6540:ws_demo_user:P@ss:word#2026",
    "ws_demo_user:My!Secret@Pass@45.127.248.127:5128",
    "http://ws_demo_user:cleanpass99@104.239.105.125:6655",
    "socks5://ws_demo_user:rotator_key@p.webshare.io:80",
    "192.46.201.98:8080",
]


@dataclass(frozen=True)
class ProxyEntry:
    host: str
    port: int
    username: str = ""
    password: str = ""
    scheme: str = "http"

    @property
    def has_auth(self) -> bool:
        return bool(self.username or self.password)

    def format_url(self, protocol: str = "http", encode: bool = True) -> str:
        base = f"{self.host}:{self.port}"
        if self.has_auth:
            user = quote(self.username, safe="") if encode else self.username
            pwd = quote(self.password, safe="") if encode else self.password
            return f"{protocol}://{user}:{pwd}@{base}"
        return f"{protocol}://{base}"

    def to_playwright_dict(self) -> dict:
        obj = {"server": f"http://{self.host}:{self.port}"}
        if self.has_auth:
            obj["username"] = self.username
            obj["password"] = self.password
        return obj


def _valid_port(port_str: str) -> Optional[int]:
    if not port_str.isdigit():
        return None
    port = int(port_str)
    return port if 1 <= port <= 65535 else None


def _split_host_port(hp: str) -> Optional[Tuple[str, int]]:
    cleaned = hp.strip().split("/", 1)[0]
    if not cleaned:
        return None
    if cleaned.startswith("["):
        if "]:" not in cleaned:
            return None
        host_part, port_part = cleaned.rsplit(":", 1)
        port = _valid_port(port_part)
        if not port:
            return None
        return host_part, port
    if ":" not in cleaned:
        return None
    host_part, port_part = cleaned.rsplit(":", 1)
    host_part = host_part.strip()
    port = _valid_port(port_part.strip())
    if not host_part or any(ch.isspace() for ch in host_part) or not port:
        return None
    return host_part, port


def parse_proxy_line(raw_line: str) -> Tuple[Optional[ProxyEntry], Optional[str]]:
    """Parse a single proxy line. Returns (ProxyEntry, None) or (None, error_reason)."""
    line = raw_line.strip()
    if not line or line.startswith("#") or line.startswith("//"):
        return None, None

    work = line
    scheme = "http"
    if "://" in work:
        prefix, rest = work.split("://", 1)
        if prefix and all(c.isalnum() or c in "+.-" for c in prefix):
            scheme = prefix.lower()
            work = rest.strip()

    # Format A: user:pass@host:port (rsplit handles '@' inside password)
    if "@" in work:
        cred_part, hp_part = work.rsplit("@", 1)
        hp = _split_host_port(hp_part)
        if hp:
            if ":" in cred_part:
                raw_u, raw_p = cred_part.split(":", 1)
            else:
                raw_u, raw_p = cred_part, ""
            return ProxyEntry(hp[0], hp[1], unquote(raw_u), unquote(raw_p), scheme), None

    # Format B: host:port:user:pass (Webshare default export; preserves ':' in password)
    if not work.startswith("["):
        parts = work.split(":")
        if len(parts) >= 4:
            port = _valid_port(parts[1].strip())
            host = parts[0].strip()
            if host and not any(ch.isspace() for ch in host) and port:
                user = unquote(parts[2])
                pwd = unquote(":".join(parts[3:]))
                return ProxyEntry(host, port, user, pwd, scheme), None

    # Format C: host:port (unauthenticated / IP-authorized)
    hp_only = _split_host_port(work)
    if hp_only:
        return ProxyEntry(hp_only[0], hp_only[1], "", "", scheme), None

    return None, f"Unrecognized format: {line}"


def parse_lines(lines: Iterable[str], dedup: bool = True) -> Tuple[List[ProxyEntry], List[str], int]:
    parsed: List[ProxyEntry] = []
    errors: List[str] = []
    seen = set()
    dup_count = 0

    for idx, line in enumerate(lines, 1):
        entry, err = parse_proxy_line(line)
        if err:
            errors.append(f"Line {idx}: {err}")
            continue
        if entry is None:
            continue
        key = (entry.host, entry.port, entry.username, entry.password)
        if dedup and key in seen:
            dup_count += 1
            continue
        seen.add(key)
        parsed.append(entry)

    return parsed, errors, dup_count


def _shell_double_quote(val: str) -> str:
    escaped = val.replace("\\", "\\\\").replace('"', '\\"').replace("$", "\\$").replace("`", "\\`")
    return f'"{escaped}"'


def render_format(entries: List[ProxyEntry], fmt: str, encode: bool = True) -> str:
    if not entries:
        return ""
    if fmt == "http":
        return "\n".join(e.format_url("http", encode) for e in entries)
    if fmt == "socks5":
        return "\n".join(e.format_url("socks5", encode) for e in entries)
    if fmt == "playwright":
        return json.dumps([e.to_playwright_dict() for e in entries], indent=2)
    if fmt == "curl":
        return "\n".join(
            f"curl -s -x {_shell_double_quote(e.format_url('http', encode))} https://ipv4.webshare.io/"
            for e in entries
        )
    if fmt == "env":
        first = entries[0]
        all_urls = [e.format_url("http", encode) for e in entries]
        out = [
            f"PROXY_SERVER=http://{first.host}:{first.port}",
            f"PROXY_USERNAME={first.username}",
            f"PROXY_PASSWORD={first.password}",
            f"PROXY_URL={all_urls[0]}",
            f"PROXY_POOL={','.join(all_urls)}",
        ]
        for i, u in enumerate(all_urls, 1):
            out.append(f"PROXY_{i}_URL={u}")
        return "\n".join(out)
    raise ValueError(f"Unsupported format: {fmt}")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Zero-dependency bulk proxy format converter (HTTP, SOCKS5, Playwright JSON, cURL, .env)."
    )
    p.add_argument("-i", "--input", help="Path to input proxy list file (defaults to stdin unless --demo is set).")
    p.add_argument("-o", "--output", help="Optional output file path (defaults to stdout).")
    p.add_argument(
        "-f",
        "--format",
        choices=["http", "socks5", "playwright", "curl", "env", "all"],
        default="http",
        help="Target output format (default: http; --demo defaults to all).",
    )
    p.add_argument("--no-encode", action="store_true", help="Disable URL percent-encoding of credentials.")
    p.add_argument("--keep-duplicates", action="store_true", help="Keep duplicate proxy entries.")
    p.add_argument("--demo", action="store_true", help="Run built-in Webshare sample conversion demo across all formats.")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    encode = not args.no_encode
    dedup = not args.keep_duplicates

    if args.demo:
        lines = DEMO_LINES
        target_fmt = "all" if args.format == "http" else args.format
    elif args.input:
        with open(args.input, "r", encoding="utf-8") as fh:
            lines = fh.readlines()
        target_fmt = args.format
    else:
        if sys.stdin.isatty():
            print(
                "No input provided. Pipe proxy lines via stdin, pass --input FILE, or run --demo.",
                file=sys.stderr,
            )
            return 2
        lines = sys.stdin.readlines()
        target_fmt = args.format

    entries, errors, dup_count = parse_lines(lines, dedup=dedup)
    if errors:
        print(f"[WARN] Skipped {len(errors)} invalid line(s): " + " | ".join(errors[:3]), file=sys.stderr)

    if target_fmt == "all":
        sections = []
        for fmt in ("http", "socks5", "playwright", "curl", "env"):
            sections.append(f"=== {fmt.upper()} ===\n{render_format(entries, fmt, encode)}")
        result = "\n\n".join(sections)
    else:
        result = render_format(entries, target_fmt, encode)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as out_fh:
            out_fh.write(result + ("\n" if result else ""))
        print(f"Wrote {len(entries)} converted proxies ({dup_count} duplicates removed) -> {args.output}", file=sys.stderr)
    else:
        print(result)

    if args.demo:
        print(
            f"\n[DEMO OK] Parsed {len(entries)} proxies ({dup_count} duplicates removed, {len(errors)} invalid).",
            file=sys.stderr,
        )
        print(
            "Browser tool: https://titanguard132.github.io/webshare-proxy-guide/proxy-format-converter-tool.html",
            file=sys.stderr,
        )
        print(
            "10 FREE Webshare proxies (no card): https://www.webshare.io/?referral_code=dwphcnxprp56",
            file=sys.stderr,
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
