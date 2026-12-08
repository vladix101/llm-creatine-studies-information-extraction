"""
Skida tekst sazetaka (abstract) za sve radove iz kreatin_kandidati_svi.csv
i pravi kreatin_abstrakti.csv sa kolonom `abstract` (tekst).

Izvori (redom, dok ne nadje tekst):
  1. Europe PMC  (ako ima PMID)
  2. OpenAlex    (ako ima openalex_id)
  3. Semantic Scholar (ako ima s2_paper_id)
  4. Crossref    (ako ima DOI)

Pokretanje:
  pip install requests pandas
  python scraper_abstrakti.py                 # svi radovi
  python scraper_abstrakti.py --limit 10      # probni rad na 10 radova

Skripta pamti vec skinute sazetke u cache.json, pa ako se prekine,
samo je pokreni ponovo i nastavlja gde je stala.
"""

import argparse
import html
import json
import os
import re
import time

import pandas as pd
import requests

INPUT_CSV = "kreatin_kandidati_svi.csv"
OUTPUT_CSV = "kreatin_abstrakti.csv"
MISSING_CSV = "kreatin_bez_abstrakta.csv"
CACHE_FILE = "cache.json"

HEADERS = {"User-Agent": "NAP-student-project (mailto:your_email@example.com)"}


# ---------- pomocne funkcije ----------

def clean_text(text):
    """Skida HTML/JATS tagove, dekodira &amp; itd. i sredjuje razmake."""
    if not text:
        return ""
    text = html.unescape(text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def get_json(url, params=None, retries=4, pause=2):
    """GET sa ponavljanjem kod 429 (previse zahteva) i gresaka mreze."""
    for attempt in range(retries):
        try:
            r = requests.get(url, params=params, headers=HEADERS, timeout=30)
            if r.status_code == 200:
                return r.json()
            if r.status_code == 404:
                return None
            # 429 ili 5xx -> sacekaj pa probaj opet
            time.sleep(pause * (attempt + 1))
        except requests.RequestException:
            time.sleep(pause * (attempt + 1))
    return None


# ---------- izvori ----------

def from_europepmc(pmid):
    data = get_json(
        "https://www.ebi.ac.uk/europepmc/webservices/rest/search",
        params={"query": f"EXT_ID:{pmid} AND SRC:MED", "resultType": "core", "format": "json"},
    )
    if not data:
        return ""
    results = data.get("resultList", {}).get("result", [])
    return clean_text(results[0].get("abstractText", "")) if results else ""


def from_openalex(openalex_id):
    data = get_json(f"https://api.openalex.org/works/{openalex_id}")
    if not data:
        return ""
    inv = data.get("abstract_inverted_index") or {}
    words = {pos: word for word, positions in inv.items() for pos in positions}
    return clean_text(" ".join(words[i] for i in sorted(words)))


def from_semanticscholar(paper_id):
    data = get_json(
        f"https://api.semanticscholar.org/graph/v1/paper/{paper_id}",
        params={"fields": "abstract"},
        pause=5,
    )
    time.sleep(3)  # Semantic Scholar bez kljuca brzo vraca 429
    return clean_text(data.get("abstract", "")) if data else ""


def from_crossref(doi):
    data = get_json(f"https://api.crossref.org/works/{doi}")
    if not data:
        return ""
    return clean_text(data.get("message", {}).get("abstract", ""))


def fetch_abstract(row):
    """Probaj izvore redom; vrati (tekst, izvor)."""
    attempts = [
        ("europepmc", row["pmid"], from_europepmc),
        ("openalex", row["openalex_id"], from_openalex),
        ("semanticscholar", row["s2_paper_id"], from_semanticscholar),
        ("crossref", row["doi"], from_crossref),
    ]
    for name, key, func in attempts:
        if key:
            text = func(key)
            if len(text) > 100:  # prekratko = nije pravi sazetak
                return text, name
    return "", ""


# ---------- glavni deo ----------

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=None, help="obradi samo prvih N radova")
    args = parser.parse_args()

    df = pd.read_csv(INPUT_CSV, dtype=str).fillna("")
    if args.limit:
        df = df.head(args.limit)

    cache = json.load(open(CACHE_FILE, encoding="utf-8")) if os.path.exists(CACHE_FILE) else {}

    abstracts, sources = [], []
    for i, row in df.iterrows():
        key = row["pmid"] or row["openalex_id"] or row["s2_paper_id"] or row["doi"]
        if key in cache:
            text, src = cache[key]
        else:
            text, src = fetch_abstract(row)
            cache[key] = [text, src]
            if len(cache) % 20 == 0:  # povremeno snimi napredak
                json.dump(cache, open(CACHE_FILE, "w", encoding="utf-8"), ensure_ascii=False)
            time.sleep(0.3)
        abstracts.append(text)
        sources.append(src)
        print(f"[{len(abstracts)}/{len(df)}] {'OK ' if text else '-- '} {src:15} {row['title'][:70]}")

    json.dump(cache, open(CACHE_FILE, "w", encoding="utf-8"), ensure_ascii=False)

    df["abstract"] = abstracts
    df["abstract_source"] = sources

    out = df[["pmid", "doi", "year", "title", "abstract", "abstract_source", "link"]].copy()
    out.insert(0, "id", range(1, len(out) + 1))

    found = out[out["abstract"] != ""]
    missing = out[out["abstract"] == ""]
    found.to_csv(OUTPUT_CSV, index=False, encoding="utf-8")
    missing.to_csv(MISSING_CSV, index=False, encoding="utf-8")

    print(f"\nGotovo: {len(found)} sa tekstom -> {OUTPUT_CSV}")
    print(f"        {len(missing)} bez teksta -> {MISSING_CSV}")


if __name__ == "__main__":
    main()
