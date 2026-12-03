#!/usr/bin/env python3
"""Fetch Google Scholar metrics for the homepage.

Writes three files under google_scholar_crawler/results/:
  gs_data.json            compact metrics plus identity (what the homepage reads)
  gs_data_shieldsio.json  shields.io endpoint format (kept for the legacy badge)
  gs_stats.json           same payload, explicit name for new consumers

Set WRITE_SITE_DATA=1 to also refresh _data/scholar.yml and append today's point
to assets/data/scholar_history.json (the sparkline on the homepage).

If SERPAPI_KEY is set the metrics come from SerpAPI's google_scholar_author
engine; otherwise the script scrapes the profile page directly. SerpAPI is the
reliable path, because Google blocks both datacenter and mainland networks.

When Scholar cannot be read the script prints a ::warning:: and still exits 0, so
the scheduled job keeps yesterday's numbers instead of turning red every day.
"""

import json
import os
import random
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

SCHOLAR_ID = os.environ.get("GOOGLE_SCHOLAR_ID", "4vrZRk0AAAAJ")
SERPAPI_KEY = os.environ.get("SERPAPI_KEY", "").strip()
SERPAPI_URL = "https://serpapi.com/search.json"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}

# 路径全部锚定到仓库根目录，无论是从仓库根还是从 google_scholar_crawler/ 里调用都能跑。
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RESULTS = os.path.join(HERE, "results")
SITE_DATA = os.path.join(ROOT, "_data", "scholar.yml")
HISTORY = os.path.join(ROOT, "assets", "data", "scholar_history.json")


def update_history(citations, day):
    """把当天引用数写进历史序列，供首页 sparkline 使用。"""
    try:
        with open(HISTORY, encoding="utf-8") as handle:
            points = json.load(handle)
        if not isinstance(points, list):
            points = []
    except (OSError, ValueError):
        points = []

    points = [
        {"date": str(point.get("date", ""))[:10], "citations": int(point.get("citations", 0))}
        for point in points
        if isinstance(point, dict) and point.get("date")
    ]
    points = [point for point in points if point["date"] != day]
    points.append({"date": day, "citations": citations})
    points.sort(key=lambda point: point["date"])
    # 只保留最近两年，文件不会无限增长。
    points = points[-730:]

    os.makedirs(os.path.dirname(HISTORY), exist_ok=True)
    with open(HISTORY, "w", encoding="utf-8") as handle:
        json.dump(points, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def fetch(url, attempts=3):
    last_error = None
    for attempt in range(attempts):
        try:
            request = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(request, timeout=30) as response:
                return response.read().decode("utf-8", "ignore")
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError) as error:
            last_error = error
            time.sleep(2 + attempt * 3 + random.random() * 2)
    raise RuntimeError(f"cannot reach Scholar: {last_error}")


def parse_metrics(html):
    """The summary table lists all-time and recent values for cited-by, h-index and i10."""
    patterns = [
        r'class="gsc_rsb_std"[^>]*>\s*([\d,]+)',
        r'gsc_rsb_std">\s*([\d,]+)',
    ]
    numbers = []
    for pattern in patterns:
        found = [int(value.replace(",", "")) for value in re.findall(pattern, html)]
        if len(found) >= 5:
            numbers = found
            break
    if len(numbers) < 5:
        raise RuntimeError("unexpected Scholar page structure, no metrics table found")
    name = re.search(r'id="gsc_prf_in"[^>]*>(.*?)<', html)
    affiliation = re.search(r'class="gsc_prf_il"[^>]*>(.*?)<', html)
    return {
        "name": name.group(1).strip() if name else "Zhenghao Liu",
        "affiliation": affiliation.group(1).strip() if affiliation else "Northeastern University",
        "citedby": numbers[0],
        "hindex": numbers[2],
        "i10index": numbers[4],
    }


def parse_serpapi(payload):
    """SerpAPI google_scholar_author: cited_by.table 依次是 citations / h_index / i10_index。"""
    table = (payload.get("cited_by") or {}).get("table") or []
    if len(table) < 3:
        raise RuntimeError(f"unexpected SerpAPI payload: {str(payload)[:200]}")

    def all_time(entry, key):
        value = (entry.get(key) or {}).get("all")
        if value is None:
            raise RuntimeError(f"missing {key}.all in SerpAPI payload")
        return int(str(value).replace(",", ""))

    author = payload.get("author") or {}
    return {
        "name": author.get("name") or "Zhenghao Liu",
        "affiliation": author.get("affiliations") or "Northeastern University",
        "citedby": all_time(table[0], "citations"),
        "hindex": all_time(table[1], "h_index"),
        "i10index": all_time(table[2], "i10_index"),
    }


def fetch_via_serpapi():
    query = urllib.parse.urlencode(
        {
            "engine": "google_scholar_author",
            "author_id": SCHOLAR_ID,
            "hl": "en",
            "api_key": SERPAPI_KEY,
        }
    )
    body = fetch(f"{SERPAPI_URL}?{query}")
    payload = json.loads(body)
    if payload.get("error"):
        raise RuntimeError(f"SerpAPI: {payload['error']}")
    return parse_serpapi(payload)


def main():
    if SERPAPI_KEY:
        metrics = fetch_via_serpapi()
        source = "SerpAPI"
    else:
        html = fetch(f"https://scholar.google.com/citations?user={SCHOLAR_ID}&hl=en&cstart=0&pagesize=100")
        metrics = parse_metrics(html)
        source = "scholar.google.com"
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat()

    payload = {
        "name": metrics["name"],
        "affiliation": metrics["affiliation"],
        "citedby": metrics["citedby"],
        "hindex": metrics["hindex"],
        "i10index": metrics["i10index"],
        "updated": now,
    }

    os.makedirs(RESULTS, exist_ok=True)
    with open(os.path.join(RESULTS, "gs_data.json"), "w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
    with open(os.path.join(RESULTS, "gs_stats.json"), "w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False)
    with open(os.path.join(RESULTS, "gs_data_shieldsio.json"), "w", encoding="utf-8") as handle:
        json.dump({"schemaVersion": 1, "label": "citations", "message": str(metrics["citedby"])}, handle)

    if os.environ.get("WRITE_SITE_DATA") == "1":
        today = now[:10]
        os.makedirs(os.path.dirname(SITE_DATA), exist_ok=True)
        with open(SITE_DATA, "w", encoding="utf-8") as handle:
            handle.write(
                "# 首页顶部的学术指标。google_scholar_crawler 每天自动改写这个文件；\n"
                "# 页面若拿不到线上 JSON，就用这里的数字兜底。\n"
                f"citations: {metrics['citedby']}\n"
                f"hindex: {metrics['hindex']}\n"
                f"i10index: {metrics['i10index']}\n"
                f'updated: "{today}"\n'
            )
        update_history(metrics["citedby"], today)

    print(
        f"{metrics['name']}: {metrics['citedby']} citations, "
        f"h-index {metrics['hindex']}, i10 {metrics['i10index']} ({now}, via {source})"
    )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:
        # 抓不到时保留上一次的数字，只用注解提示，避免定时任务天天报红。
        print(f"::warning::Google Scholar metrics not refreshed: {error}")
        sys.exit(0)
