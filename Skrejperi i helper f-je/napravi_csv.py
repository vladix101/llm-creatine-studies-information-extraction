"""Spaja kreatin_abstrakti.csv (scraper_abstrakti.py) i Helper data/playwright_novi.csv,
izbacuje duplikate i pravi Helper data/creatine_abstracts.csv.
Study_ID: 1-454 = redni broj iz kreatin_kandidati_svi.csv, 455+ = novi radovi."""
import re
import shutil

import pandas as pd

from scraper_playwright import clean

COLS = ["Study_ID", "Title", "Abstract", "Year", "Source", "DOI", "PMID", "Link"]
a = pd.read_csv("kreatin_abstrakti.csv", dtype=str).fillna("").rename(columns=dict(
    id="Study_ID", title="Title", abstract="Abstract", year="Year",
    abstract_source="Source", doi="DOI", pmid="PMID", link="Link"))
fix = pd.read_csv("../Helper data/popravljeni_tekstovi.csv", dtype=str).set_index("Study_ID").Abstract
a["Abstract"] = a.Study_ID.map(fix).fillna(a.Abstract)
for c in ("Title", "Abstract"):  # ostaci tagova i HTML kodova
    a[c] = a[c].map(clean)
n = pd.read_csv("../Helper data/playwright_novi.csv", dtype=str).fillna("")
first = len(pd.read_csv("kreatin_kandidati_svi.csv")) + 1
n.insert(0, "Study_ID", [str(first + i) for i in range(len(n))])
df = pd.concat([a[COLS], n[COLS]], ignore_index=True)

norm = lambda s: re.sub(r"\W+", "", s.lower())
seen, keep, drop = {}, [], []
for _, r in df.iterrows():
    keys = [k for k in (("PMID", r.PMID), ("DOI", r.DOI.lower()),
                        ("Title", norm(r.Title)), ("Abstract", norm(r.Abstract))) if k[1]]
    hit = next((k for k in keys if k in seen), None)
    if hit:
        drop.append({**r, "duplikat_od": seen[hit], "po_koloni": hit[0]})
    else:
        keep.append(r)
        seen.update({k: r.Study_ID for k in keys})
pd.DataFrame(keep)[COLS].to_csv("Helper data/creatine_abstracts.csv", index=False, encoding="utf-8")
pd.DataFrame(drop, columns=COLS + ["duplikat_od", "po_koloni"]).to_csv(
    "../Helper data/izbaceni_duplikati.csv", index=False, encoding="utf-8")
shutil.copy("kreatin_bez_abstrakta.csv", "Helper data/kreatin_bez_abstrakta.csv")
print(len(a), "+", len(n), "-", len(drop), "duplikata =", len(keep))
