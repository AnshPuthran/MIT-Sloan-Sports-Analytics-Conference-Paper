"""12b_pick_ids.py: choose one Transfermarkt club ID per club in the MCO list and write data/tm/mco_clubs_final.csv.
Candidates come from Wikidata (cache + SPARQL). Rules: drop second teams, youth, reserve and women's teams; prefer label match.
IDs already known from the hand-collected workbooks override. Women's clubs are excluded (include = 0).
The IDs are verified later against the <title> of the downloaded Transfermarkt pages (code/13b_verify_ids.py).
"""
import json, os, re, unicodedata
import pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
lst = pd.read_csv(os.path.join(ROOT, "data", "tm", "mco_list.csv")) if os.path.exists(os.path.join(ROOT, "data", "tm", "mco_list.csv")) else None
if lst is None:
    import openpyxl
    rows, owner = [], None
    for r in openpyxl.load_workbook(os.path.join(os.path.dirname(ROOT), "Multi Club Ownership.xlsx"), read_only=True)["MCOs"].iter_rows(min_row=2, values_only=True):
        if r[0]: owner = r[0]
        rows.append({"owner": owner, "club": r[1], "nation": r[2], "acquired": r[3], "status": r[4]})
    lst = pd.DataFrame(rows); lst.to_csv(os.path.join(ROOT, "data", "tm", "mco_list.csv"), index=False)
cache = json.load(open(os.path.join(ROOT, "data", "tm", "wikidata_cache.json")))
sparql = pd.read_csv(os.path.join(ROOT, "data", "tm", "sparql_ids.csv"))
known = pd.read_csv(os.path.join(ROOT, "data", "clean", "moves_rows.csv")).groupby("club").club_id.first()
OVERRIDE = {"Manchester City": 281, "New York City FC": 40058, "Melbourne City": 25580, "Yokohama F. Marinos": 3828, "Girona": 12321,
            "Montevideo City Torque": 37535, "Mumbai City FC": 45274, "Shenzhen Peng City": 51120, "Troyes": 1095, "Lommel": 5026, "Palermo": 458,
            "Bahia": 10010, "Red Bull Salzburg": 409, "New York Red Bulls": 623, "Red Bull Bragantino II": 22713, "Red Bull Ghana": 28962, "RB Leipzig": 23826,
            "FC Liefering": 37024, "Red Bull Bragantino": 8793, "RB Omiya Ardija": 7452, "Leeds United": 399, "Paris FC": 10004, "Chelsea": 631, "Strasbourg": 667}

OVERRIDE.update({"Arsenal": 11, "Den Bosch": 404, "Lorient": 1158, "Espanyol": 714, "Lens": 826, "Viktoria Pilsen": 941, "Clermont Foot": 3524,
                 "Chicago Fire": 432, "Lugano": 2790, "TSG Hoffenheim": 533, "Académico de Viseu": 7788, "Boavista": 2503, "Bordeaux": 40, "Everton": 29,
                 "Toulouse": 415, "Liverpool": 31, "León": 4941, "Udinese": 410, "Watford": 1010, "Newcastle United": 762, "Al-Hilal": 1114,
                 "Leicester City": 1003, "OH Leuven": 2727, "Sheffield United": 350, "Beerschot": 41274})
WOMEN = {"Washington Spirit", "OL Lyonnes", "London City Lionesses", "OL Reign"}
BAD = re.compile(r"second team|youth|reserve|women|academy|under-|\bB team\b|female|U\d\d", re.I)
def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9 ]", "", s)
out = []
for _, r in lst.iterrows():
    n = r.club; tm, label, note, inc = None, None, "", 1
    if n in WOMEN: inc, note = 0, "women's club (not covered)"
    elif n in OVERRIDE: tm, label, note = OVERRIDE[n], n, "ID override (hand-collected workbook or known counterparty ID); verified against page title"
    else:
        cands = [(x["label"], x["desc"] or "", str(x["tm_id"])) for x in cache.get(n, []) if x["tm_id"]]
        cands += [(s.club, s.country or "", str(s.tm_id)) for s in sparql[sparql.club == n].itertuples()]
        good = [c for c in cands if not BAD.search(c[1] or "") and not re.search(r"\b(II|B|U\d\d)\b\s*$", c[0] or "")]
        def sc(c):
            a, b = norm(c[0] or ""), norm(n)
            return (a == b) * 3 + (b in a or a in b) * 2 + ("football" in (c[1] or "").lower() or "soccer" in (c[1] or "").lower())
        if good:
            best = sorted(good, key=sc, reverse=True)[0]; tm, label, note = best[2], best[0], "Wikidata P7223"
        else: inc, note = 0, "no Transfermarkt ID resolved yet"
    out.append({**r.to_dict(), "tm_id": tm, "tm_label": label, "include": inc, "note": note})
df = pd.DataFrame(out); df.to_csv(os.path.join(ROOT, "data", "tm", "mco_clubs_final.csv"), index=False)
print(df.include.value_counts().to_dict(), "unresolved:", df[(df.include == 1) & df.tm_id.isna()].club.tolist())
