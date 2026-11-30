#!/usr/bin/env python3
"""检查 ACL Anthology 上是否有主页尚未收录的论文。

用法：
    python3 scripts/check_acl_updates.py

输出：ACL Anthology 里存在、但 _data/publications.yml 中找不到的论文，
      并给出可直接粘贴的 YAML 片段（补全作者顺序后即可使用）。
"""
import re
import sys
import json
import html
import unicodedata
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "_data" / "publications.yml"
ANTHOLOGY = "https://aclanthology.org/people/zhenghao-liu/"


def norm(title: str) -> str:
    """标题归一化，避免大小写/标点差异造成误判。"""
    t = unicodedata.normalize("NFKC", html.unescape(title)).lower()
    return re.sub(r"[^0-9a-z\u4e00-\u9fff]+", "", t)


def local_titles():
    text = DATA.read_text(encoding="utf-8")
    return {norm(m.group(1)) for m in re.finditer(r'^\s*title:\s*"(.*)"\s*$', text, re.M)}


def fetch_papers():
    req = urllib.request.Request(ANTHOLOGY, headers={"User-Agent": "Mozilla/5.0"})
    page = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    body = page[page.find("<h4>"):]
    parts = re.split(r"<h4>(\d{4})</h4>", body)
    papers = []
    pat = (
        r"href=https://aclanthology\.org/(?P<id>\d{4}\.[a-z0-9\-\.]+?)\.pdf"
        r".*?<strong><a class=align-middle href=/(?P=id)/>\s*(?P<title>.*?)</a></strong><br>"
        r"(?P<authors>.*?)<br><a href=/volumes/(?P<vol>[^/]+)/ class=text-muted>(?P<venue>.*?)</a>"
    )
    for i in range(1, len(parts), 2):
        year, seg = parts[i], parts[i + 1]
        for m in re.finditer(pat, seg, re.S):
            authors = [
                html.unescape(re.sub("<[^>]+>", "", a)).strip()
                for a in re.split(r"\s*\|\s*", m.group("authors"))
                if a.strip()
            ]
            papers.append(
                dict(
                    year=int(year),
                    id=m.group("id"),
                    title=html.unescape(re.sub("<[^>]+>", "", m.group("title"))).strip(),
                    venue=html.unescape(re.sub("<[^>]+>", "", m.group("venue"))).strip(),
                    authors=authors,
                )
            )
    return papers


def main():
    have = local_titles()
    papers = fetch_papers()
    missing = [p for p in papers if norm(p["title"]) not in have]
    print(f"ACL Anthology: {len(papers)} 篇；主页已收录 {len(papers) - len(missing)} 篇。")
    if not missing:
        print("没有遗漏。")
        return 0

    print(f"\n未收录 {len(missing)} 篇：\n")
    for p in sorted(missing, key=lambda x: -x["year"]):
        authors = ", ".join(
            "<b>Zhenghao Liu</b>" if a == "Zhenghao Liu" else a for a in p["authors"]
        )
        print(f"- [{p['year']}] {p['title']}")
        print(f"  {p['venue']} | https://aclanthology.org/{p['id']}/")
        print("  YAML:")
        print(f"    - year: {p['year']}")
        print(f'      title: "{p["title"]}"')
        print(f'      authors: "{authors}"')
        print(f'      venue: "{p["venue"]}"')
        print("      links:")
        print('        - name: "pdf"')
        print(f'          url: "https://aclanthology.org/{p["id"]}/"')
        print()
    return 1


if __name__ == "__main__":
    sys.exit(main())
