"""Bira ~500 najjasnijih radova za IE. Ulaz: Helper data/creatine_abstracts_svi.csv
(kopija spojenog fajla). Pravila rade nad tekstom (bez LLM-a), plus rucne ispravke po naslovima."""
import os, shutil
import feat
SVI = "Helper data/creatine_abstracts_svi.csv"
if not os.path.exists(SVI): shutil.copy("../data/creatine_abstracts.csv", SVI)
shutil.copy(SVI, "../data/creatine_abstracts.csv")
d = feat.load(); COLS = list(d.columns[:8]); L = d.Abstract.str.len()
ids = lambda s: set(s.split())
NIJE = ids("5 6 23 27 71 131 163 178 197 201 202 206 207 208 220 225 237 249 256 270 278 280 281 303 304 312 314 326 335 378 399 414 450 463 479 543 563 564 596 606 614 615 639 650 657 660 661 663 673 675 684 694 701 96 195 26 239 37 252 517 524 582 334 647 444 212")
JESTE = ids("133 136 215 287 296 320 321 346 368 384 408 454 683 636 275 375 376 434 507 528 535 616 649")
p = (d.primary & ~d.Study_ID.isin(NIJE)) | d.Study_ID.isin(JESTE)
protokol = d.Abstract.str.contains(r"will be (?:randomi|assess|measur|recruit|the mean)|will (?:also )?receive|will perform|study protocol", case=False) | d.Title.str.contains("protocol:|: protocol|study protocol|clinical trial protocol|protocol for", case=False)
p &= ~protokol & (L >= 400)
poly = ["n","dur","dose","rt","num","age","method","pv","sdv","placebo","rand"]
d["polja"] = d[poly].sum(axis=1)
d["grupa"] = ""
d.loc[p & d["size"], "grupa"] = "A"
d.loc[p & ~d["size"], "grupa"] = "B"
smece = d.Title.str.contains(r"patent|erratum|composition(?:s)? for|coated|drug prep|dicreatine|near-infrared|solid-state|food supplements and methods|nutritional composition|pinitol", case=False)
c = (d.grupa == "") & d.cre & d["size"] & (d.cre_n >= 3) & (L >= 400) & ~smece & ~protokol & ~(d.animal & ~d.human)
rank = d[c].assign(s=d.cre_n + d.polja + 4*d.human + 3*d.supp - 6*d.animal).sort_values("s", ascending=False)
need = max(0, 500 - (d.grupa != "").sum())
d.loc[rank.index[:need], "grupa"] = "C"
def razlog(r):
    if not r.cre: return "kreatin se ne pominje (samo creatine kinase ili drugi suplement)"
    if len(r.Abstract) < 400: return "prekratak sazetak"
    if protokol[r.name]: return "protokol, nema rezultata"
    if smece[r.name]: return "patent / hemija, nije studija"
    if r.animal: return "zivotinje ili celije"
    if r.d3: return "kreatin sluzi za merenje misica (D3), nije suplement"
    if r.review or r.Study_ID in NIJE: return "pregledni rad ili opsti tekst, slabije jasan"
    return "nema jasnog uzimanja kreatina ili mere misica"
keep = d[d.grupa != ""]; out = d[d.grupa == ""].copy()
keep[COLS].to_csv("Helper data/creatine_abstracts.csv", index=False, encoding="utf-8")
keep[["Study_ID","Title","grupa","polja"]].to_csv("Helper data/grupe_radova.csv", index=False, encoding="utf-8")
out["razlog"] = out.apply(razlog, axis=1)
out[["Study_ID","Title","razlog","Link"]].to_csv("Helper data/izbaceni_radovi.csv", index=False, encoding="utf-8")
print(len(keep)); print(keep.grupa.value_counts()); print(out.razlog.value_counts())
print(keep[keep.grupa=="A"][poly+["load"]].mean().round(2).to_dict())
print("B-C sample"); 
for g in "ABC":
    for t in keep[keep.grupa==g].sample(6,random_state=3).Title: print(g,t[:100])
k=keep; l=k.Abstract.str.len()
print(list(k.columns[:8]),l.min(),round(l.mean()),l.max(),"prazni",(l==0).sum(),"dup",k.Abstract.duplicated().sum(),k.Title.str.lower().duplicated().sum(),"tag",k.Abstract.str.contains(r"</?[a-zA-Z][^>]*>|&amp;").sum(), "n/a <", k.Abstract.str.contains("<").sum())
print(k.Source.value_counts().to_dict(), "svi:", d.Source.value_counts().to_dict(), L.min(), round(L.mean()), L.max())
