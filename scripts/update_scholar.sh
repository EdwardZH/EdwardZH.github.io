#!/bin/bash
# 手动刷新首页的 Google Scholar 指标（写入 _data/scholar.yml）。
# 抓不到时不会改动文件，只打印提示。
set -e
cd "$(dirname "$0")/.."
cd google_scholar_crawler
GOOGLE_SCHOLAR_ID="${GOOGLE_SCHOLAR_ID:-4vrZRk0AAAAJ}" WRITE_SITE_DATA=1 python3 main.py
cd ..
git diff --stat -- _data/scholar.yml assets/data/scholar_history.json
