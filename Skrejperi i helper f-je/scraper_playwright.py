"""
Trazi DODATNE radove o kreatinu i misicnoj masi kojih nema u kreatin_kandidati_svi.csv.

Playwright (Chromium) otvara zvanicni Europe PMC REST API. Sajtovi PubMed i
Europe PMC blokiraju automatske pregledace (403), pa se njihove stranice ne koriste.

Pokretanje:  pip install playwright pandas && python -m playwright install chromium
             python scraper_playwright.py
Izlaz:       Helper data/playwright_novi.csv
"""
import html
import json
import re
import time
from urllib.parse import urlencode

import pandas as pd
from playwright.sync_api import sync_playwright

API = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
MUSCLE = ["muscle mass", "lean mass", "lean body mass", "lean tissue mass", "fat-free mass",
          "fat free mass", "muscle thickness", "muscle hypertrophy", "muscle growth",
          "muscle size", "cross-sectional area"]
QUERY = ('(TITLE:creatine OR ABSTRACT:"creatine supplementation" OR ABSTRACT:"creatine monohydrate")'
         ' AND (' + " OR ".join(f'TITLE:"{m}" OR ABSTRACT:"{m}"' for m in MUSCLE) + ')')
TAG = re.compile(r"</?(?:h\d|p|b|i|u|em|strong|sup|sub|br|span|div|sec|title|italic|bold|jats:[\w-]+)(?:\s[^<>]*)?/?>", re.I)
# kreatin kao suplement/jedinjenje, ne enzim (creatine kinase) koji je marker ostecenja misica
CREATINE = re.compile(r"\bcreatine\b(?!\s*[- ]?(?:phospho)?kinase)", re.I)
MUSCLE_RE = re.compile("|".join(re.escape(m).replace(r"\-", "[- ]").replace(r"\ ", r"[\s-]+") for m in MUSCLE), re.I)


def clean(t):
    t = TAG.sub(" ", html.unescape(html.unescape(t or "")))
    return re.sub(r"\s+", " ", t).strip()


def norm(t):
    return re.sub(r"\W+", "", clean(t).lower())


def main():
    old = pd.read_csv("kreatin_kandidati_svi.csv", dtype=str).fillna("")
    seen = set()
    for _, r in old.iterrows():
        seen |= {("p", r.pmid), ("d", r.doi.lower()), ("t", norm(r.title))}
    seen -= {("p", ""), ("d", ""), ("t", "")}
    stats = dict(pregledano=0, bez_sazetka=0, ne_pominje_oba=0, duplikat=0)
    new = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        cursor = "*"
        while True:
            url = API + "?" + urlencode(dict(query=QUERY, resultType="core", format="json",
                                             pageSize=100, cursorMark=cursor))
            for k in range(5):
                resp = page.goto(url, timeout=90000)
                if resp.ok:
                    break
                time.sleep(5 * (k + 1))
            else:
                raise SystemExit(f"API greska {resp.status}")
            data = json.loads(resp.body())
            results = data["resultList"]["result"]
            for r in results:
                stats["pregledano"] += 1
                title, abs_ = clean(r.get("title")), clean(r.get("abstractText"))
                pmid, doi = r.get("pmid", ""), (r.get("doi") or "").lower()
                if len(abs_) <= 100:
                    stats["bez_sazetka"] += 1
                    continue
                text = title + " " + abs_
                if not (CREATINE.search(text) and MUSCLE_RE.search(text)):
                    stats["ne_pominje_oba"] += 1
                    continue
                keys = {k for k in (("p", pmid), ("d", doi), ("t", norm(title)), ("a", norm(abs_))) if k[1]}
                if keys & seen:
                    stats["duplikat"] += 1
                    continue
                seen |= keys
                new.append(dict(Title=title, Abstract=abs_, Year=r.get("pubYear", ""),
                                Source="playwright_europepmc", DOI=doi, PMID=pmid,
                                Link=f"https://europepmc.org/article/{r['source']}/{r['id']}"))
            print(stats, "novi:", len(new), "/ ukupno u bazi:", data["hitCount"], flush=True)
            nxt = data.get("nextCursorMark")
            if not results or not nxt or nxt == cursor:
                break
            cursor = nxt
            time.sleep(1)
        browser.close()
    pd.DataFrame(new, columns=["Title", "Abstract", "Year", "Source", "DOI", "PMID", "Link"]).to_csv(
        "../Helper data/playwright_novi.csv", index=False, encoding="utf-8")


if __name__ == "__main__":
    main()
