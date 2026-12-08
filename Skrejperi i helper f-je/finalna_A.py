"""Konacan skup: grupa A posle rucne provere. Nista se ne brise iz creatine_abstracts_svi.csv (705)."""
import pandas as pd
I = lambda s: s.split()
ZIVOTINJE = I("275 376 434 507 528 535 616")
PREGLED = I("415 453 678 468 111 136 671 79 84")
NIJE_MEREN = I("9 13 39 43 57 77 99 112 135 143 185 240 258 375 390 413 429 670")
DODATO = I("26 27 58 184 242 395 414 423 448")
s = pd.read_csv("../Helper data/creatine_abstracts_svi.csv", dtype=str).fillna("")
g = pd.read_csv("../Helper data/grupe_radova.csv", dtype=str).set_index("Study_ID").grupa
G = s.Study_ID.map(g)
out = set(ZIVOTINJE + PREGLED + NIJE_MEREN)
A = ((G == "A") & ~s.Study_ID.isin(out)) | s.Study_ID.isin(DODATO)
# iz B: telesni sastav se pominje u metodu/rezultatima (zadnjih 70% teksta)
kraj = s.Abstract.map(lambda t: t[int(len(t) * .3):])
IZ_B = I("30 72 73 87 90 91 105 117 162 182 211 231 250 259 267 269 283 291 316 344 345 367 380 396 430")
B = (G == "B") & s.Study_ID.isin(IZ_B) & ~A & kraj.str.contains(r"body composition|percent body fat|body fat|fat mass|anthropometr", case=False)
f = s[A | B]
f.to_csv("Helper data/creatine_abstracts.csv", index=False, encoding="utf-8")
pd.DataFrame({"Study_ID": f.Study_ID, "Title": f.Title, "poreklo": ["iz B: telesni sastav" if b else "dodato rucno" if i in DODATO else "A" for b, i in zip(B[f.index], f.Study_ID)]}).to_csv(
    "../Helper data/grupe_radova_final.csv", index=False, encoding="utf-8")
print(len(f), "A", A.sum(), "iz B", B.sum())
print(f.Source.value_counts().to_dict())
l = f.Abstract.str.len()
print(list(f.columns), l.min(), round(l.mean()), l.max(), (l == 0).sum(), f.Abstract.duplicated().sum(), f.DOI[f.DOI!=""].str.lower().duplicated().sum(), f.Title.str.lower().duplicated().sum(), f.Abstract.str.contains(r"</?[a-zA-Z][^>]*>|&amp;").sum())
print(f[f.Title.str.contains("review|meta-anal", case=False)][["Study_ID","Title"]].to_string())
for _, r in s[B].iterrows(): print("B", r.Study_ID, r.Title[:95])
