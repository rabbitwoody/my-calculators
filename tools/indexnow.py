# -*- coding: utf-8 -*-
"""Notify IndexNow engines (Bing, Yandex, Seznam, Naver...) about changed URLs.

Usage (after the deploy is live):
  python tools/indexnow.py                 # every URL from the live sitemap
  python tools/indexnow.py /uk/finance/deposit/ /ru/finance/deposit/
"""
import json
import re
import sys
import urllib.request

HOST = "calc-space.online"
KEY = "b8f5c865a1a56a650e926b6a4deaadc1"  # served at https://calc-space.online/<KEY>.txt
BASE = "https://" + HOST


def sitemap_urls():
    with urllib.request.urlopen(BASE + "/sitemap.xml", timeout=30) as r:
        return re.findall(r"<loc>([^<]+)</loc>", r.read().decode("utf-8"))


def main(args):
    urls = [BASE + a if a.startswith("/") else a for a in args] or sitemap_urls()
    body = json.dumps({
        "host": HOST,
        "key": KEY,
        "keyLocation": "%s/%s.txt" % (BASE, KEY),
        "urlList": urls,
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://api.indexnow.org/indexnow", data=body,
        headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print("IndexNow:", r.status, "-", len(urls), "URLs")
    except urllib.error.HTTPError as e:
        print("IndexNow error:", e.code, e.read().decode("utf-8", "replace")[:300])
        sys.exit(1)


if __name__ == "__main__":
    main(sys.argv[1:])
