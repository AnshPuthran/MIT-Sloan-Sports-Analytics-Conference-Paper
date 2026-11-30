"""12_club_ids.py: resolve Transfermarkt club IDs for the clubs in 'Multi Club Ownership.xlsx'.
Source: Wikidata property P7223 (Transfermarkt team ID), via the public Wikidata API.
Output: data/tm/mco_clubs.csv (one row per owner-club spell) and data/tm/id_candidates.csv (for manual review).
"""
import json, os, time, urllib.parse, urllib.request
import openpyxl, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(os.path.dirname(ROOT), "Multi Club Ownership.xlsx")
UA = {"User-Agent": "mco-research-script/1.0 (academic replication; contact via repository)"}
def get(url):
    for k in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(10 * (k + 1))
        except (TimeoutError, urllib.error.URLError):
            time.sleep(5 * (k + 1))
    raise RuntimeError("rate limited")
rows, owner = [], None
for r in openpyxl.load_workbook(SRC, read_only=True)["MCOs"].iter_rows(min_row=2, values_only=True):
    if r[0]: owner = r[0]
    rows.append({"owner": owner, "club": r[1], "nation": r[2], "acquired": r[3], "status": r[4]})
df = pd.DataFrame(rows)
cache_p = os.path.join(ROOT, "data", "tm", "wikidata_cache.json")
cache = json.load(open(cache_p)) if os.path.exists(cache_p) else {}
def candidates(name):
    if name in cache: return cache[name]
    q = urllib.parse.urlencode({"action": "wbsearchentities", "search": name, "language": "en", "limit": 8, "format": "json"})
    ids = [x["id"] for x in get("https://www.wikidata.org/w/api.php?" + q).get("search", [])]
    out = []
    if ids:
        q = urllib.parse.urlencode({"action": "wbgetentities", "ids": "|".join(ids), "props": "claims|labels|descriptions", "languages": "en", "format": "json"})
        ents = get("https://www.wikidata.org/w/api.php?" + q)["entities"]
        for i in ids:
            e = ents[i]; cl = e.get("claims", {})
            tm = [c["mainsnak"]["datavalue"]["value"] for c in cl.get("P7223", []) if "datavalue" in c["mainsnak"]]
            out.append({"qid": i, "label": e["labels"].get("en", {}).get("value"), "desc": e["descriptions"].get("en", {}).get("value"), "tm_id": tm[0] if tm else None})
    cache[name] = out; json.dump(cache, open(cache_p, "w")); time.sleep(2.0)
    return out
cands = []
for club in df.club.unique():
    for c in candidates(club):
        if c["tm_id"]: cands.append({"club": club, **c})
pd.DataFrame(cands).to_csv(os.path.join(ROOT, "data", "tm", "id_candidates.csv"), index=False)
df.to_csv(os.path.join(ROOT, "data", "tm", "mco_list.csv"), index=False)
print(len(df), "spells;", df.club.nunique(), "distinct names;", len(cands), "candidates with TM id")
