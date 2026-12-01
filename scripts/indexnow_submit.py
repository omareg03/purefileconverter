"""Tell Bing, Yahoo, DuckDuckGo, Yandex, Seznam and Naver about new or changed pages through IndexNow.

Usage:
    python scripts/indexnow_submit.py            # pages whose sitemap <lastmod> is in the last 3 days
    python scripts/indexnow_submit.py --days 30  # a wider window
    python scripts/indexnow_submit.py --all      # every URL in the sitemap (first run, or after a big change)

Reads the live sitemap, so it always matches what is deployed. Standard library only. The key must match
INDEXNOW_KEY in server.py, and https://<site>/<key>.txt must be live before the engines accept the list.
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date, timedelta
from urllib.parse import urlparse

SITE_URL = os.environ.get("SITE_URL", "https://purefileconverter.com").rstrip("/")
KEY = os.environ.get("INDEXNOW_KEY", "4d2d5f1bd4dc4754c0a916e6cf7cadb0")
ENDPOINT = "https://api.indexnow.org/indexnow"  # shared endpoint: one submission reaches every IndexNow engine
NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
HEADERS = {"User-Agent": "PureFileConverter-IndexNow/1.0"}


def fetch(url: str) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=60) as r:
        return r.read()


def sitemap_urls(days: int | None) -> list:
    root = ET.fromstring(fetch(f"{SITE_URL}/sitemap.xml"))
    cutoff = None if days is None else (date.today() - timedelta(days=days)).isoformat()
    urls = []
    for node in root.findall("sm:url", NS):
        loc = node.findtext("sm:loc", namespaces=NS)
        lastmod = node.findtext("sm:lastmod", default="", namespaces=NS)
        if loc and (cutoff is None or lastmod >= cutoff):
            urls.append(loc)
    return urls


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--days", type=int, default=3)
    args = ap.parse_args()

    if fetch(f"{SITE_URL}/{KEY}.txt").decode().strip() != KEY:
        print("Key file is not live yet; deploy first.", file=sys.stderr)
        return 1
    urls = sitemap_urls(None if args.all else args.days)
    if not urls:
        print("No changed pages to submit.")
        return 0
    payload = {"host": urlparse(SITE_URL).netloc, "key": KEY,
               "keyLocation": f"{SITE_URL}/{KEY}.txt", "urlList": urls[:10000]}
    req = urllib.request.Request(ENDPOINT, data=json.dumps(payload).encode(), method="POST",
                                 headers={**HEADERS, "Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            print(f"IndexNow accepted {len(urls)} URLs (HTTP {r.status}).")
    except urllib.error.HTTPError as e:  # 200/202 = ok; 403 = key not found; 422 = URL not on this host
        print(f"IndexNow refused: HTTP {e.code} {e.read()[:300]!r}", file=sys.stderr)
        return 1
    for u in urls:
        print("  " + u)
    return 0


if __name__ == "__main__":
    sys.exit(main())
