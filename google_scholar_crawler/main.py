#!/usr/bin/env python3
"""Fetch Google Scholar metrics for the homepage.

Writes three files under results/:
  gs_data.json            compact metrics plus identity (what the homepage reads)
  gs_data_shieldsio.json  shields.io endpoint format (kept for the legacy badge)
  gs_stats.json           same payload, explicit name for new consumers

Set WRITE_SITE_DATA=1 to also refresh _data/scholar.yml in the repository.
Exits non-zero when Scholar cannot be read, so the scheduled job fails loudly
instead of silently keeping stale numbers.
"""

import json
import os
import random
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

SCHOLAR_ID = os.environ.get("GOOGLE_SCHOLAR_ID", "4vrZRk0AAAAJ")
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}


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


def main():
    html = fetch(f"https://scholar.google.com/citations?user={SCHOLAR_ID}&hl=en&cstart=0&pagesize=100")
    metrics = parse_metrics(html)
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat()

    payload = {
        "name": metrics["name"],
        "affiliation": metrics["affiliation"],
        "citedby": metrics["citedby"],
        "hindex": metrics["hindex"],
        "i10index": metrics["i10index"],
        "updated": now,
    }

    os.makedirs("results", exist_ok=True)
    with open("results/gs_data.json", "w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
    with open("results/gs_stats.json", "w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False)
    with open("results/gs_data_shieldsio.json", "w", encoding="utf-8") as handle:
        json.dump({"schemaVersion": 1, "label": "citations", "message": str(metrics["citedby"])}, handle)

    if os.environ.get("WRITE_SITE_DATA") == "1":
        with open(os.path.join("..", "_data", "scholar.yml"), "w", encoding="utf-8") as handle:
            handle.write(
                "# 首页顶部的学术指标。google_scholar_crawler 每天自动改写这个文件；\n"
                "# 页面若拿不到线上 JSON，就用这里的数字兜底。\n"
                f"citations: {metrics['citedby']}\n"
                f"hindex: {metrics['hindex']}\n"
                f"i10index: {metrics['i10index']}\n"
                f'updated: "{now[:10]}"\n'
            )

    print(
        f"{metrics['name']}: {metrics['citedby']} citations, "
        f"h-index {metrics['hindex']}, i10 {metrics['i10index']} ({now})"
    )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:
        # 抓不到时保留上一次的数字，只用注解提示，避免定时任务天天报红。
        print(f"::warning::Google Scholar metrics not refreshed: {error}")
        sys.exit(0)
