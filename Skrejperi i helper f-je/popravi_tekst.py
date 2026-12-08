"""Ponovo skida originalne tekstove (u paketima) i poredi ih sa kreatin_abstrakti.csv.
Skripta scraper_abstrakti.py brise i obican tekst izmedju '<' i '>' (npr. "p<0.05 ... >"),
pa se ovde isti tekst cisti tako da se brisu samo pravi HTML tagovi.
Izlaz: Helper data/popravljeni_tekstovi.csv (Study_ID, Abstract)"""
import time
import pandas as pd, requests
from scraper_abstrakti import clean_text
from scraper_playwright import clean

H = {"User-Agent": "student-project"}
def get(url, **p):
    for k in range(5):
        try:
            r = requests.get(url, params=p, headers=H, timeout=90)
            if r.ok: return r.json()
        except requests.RequestException: pass
        time.sleep(4 * (k + 1))
    print("NEUSPEH", r.status_code if 'r' in dir() else "", url[:90]); return None

a = pd.read_csv("kreatin_abstrakti.csv", dtype=str).fillna("")
o = pd.read_csv("kreatin_kandidati_svi.csv", dtype=str).fillna("")
a["oa"] = a.id.astype(int).map(lambda i: o.openalex_id.iloc[i - 1])
raw = {}
e = a[a.abstract_source == "europepmc"]
for i in range(0, len(e), 40):
    q = "(" + " OR ".join(f"EXT_ID:{p}" for p in e.pmid[i:i+40]) + ") AND SRC:MED"
    d = get("https://www.ebi.ac.uk/europepmc/webservices/rest/search", query=q, resultType="core", format="json", pageSize=100)
    for r in (d or {}).get("resultList", {}).get("result", []): raw["p" + r.get("pmid", "")] = r.get("abstractText", "")
w = a[a.abstract_source == "openalex"]
for i in range(0, len(w), 40):
    d = get("https://api.openalex.org/works", filter="openalex:" + "|".join(w.oa[i:i+40]), select="id,abstract_inverted_index", **{"per-page": 50})
    for r in (d or {}).get("results", []):
        pos = {x: t for t, l in (r["abstract_inverted_index"] or {}).items() for x in l}
        raw["w" + r["id"].split("/")[-1]] = " ".join(pos[x] for x in sorted(pos))
for _, r in a[a.abstract_source == "crossref"].iterrows():
    d = get("https://api.crossref.org/works/" + r.doi)
    if d: raw["d" + r.doi] = d["message"].get("abstract", "")
out, checked = [], 0
for _, r in a.iterrows():
    k = {"europepmc": "p" + r.pmid, "openalex": "w" + r.oa, "crossref": "d" + r.doi}.get(r.abstract_source)
    t = raw.get(k)
    if not t: continue
    checked += 1
    good = clean(t)
    if clean_text(t) == r.abstract and len(good) > len(r.abstract) + 5:
        out.append((r.id, good)); print(r.id, r.abstract_source, len(r.abstract), "->", len(good))
pd.DataFrame(out, columns=["Study_ID", "Abstract"]).to_csv("../Helper data/popravljeni_tekstovi.csv", index=False, encoding="utf-8")
print("provereno", checked, "od", len(a), "; osteceno", len(out))
