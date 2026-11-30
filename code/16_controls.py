"""16_controls.py: pick comparison (never-MCO) clubs for each treated club.
For each treated club with entry season E: take its league table in season E-1 (Transfermarkt tabelle page), drop every club that is
in the MCO list, and keep the K clubs whose table rank was closest to the treated club's. Writes data/tm/control_map.csv and
data/tm/ids_controls.csv (IDs to collect with 13_collect.py). Polite, cached, stops on 403/429.
"""
import gzip, os, sys, time, urllib.request, urllib.error
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tmparse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
K = 6; DELAY = 2.5
UA = {"User-Agent": "Mozilla/5.0 (research script; academic replication study)", "Accept-Encoding": "gzip"}
sp = pd.read_csv(os.path.join(ROOT, "data", "tm", "mco_clubs_final.csv")); sp = sp[(sp.include == 1) & sp.tm_id.notna()]
mco_ids = set(sp.tm_id.astype(int))
pl = pd.read_csv(os.path.join(ROOT, "data", "tm", "tm_placings.csv"))
entry = sp.groupby("tm_id").acquired.min().astype(int)
def table(code, yr):
    path = os.path.join(ROOT, "data", "raw_html", "league", f"{code}_{yr}.html")
    if not os.path.exists(path):
        url = f"https://www.transfermarkt.com/x/tabelle/wettbewerb/{code}/saison_id/{yr}"
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                html = r.read()
                if r.headers.get("Content-Encoding") == "gzip": html = gzip.decompress(html)
        except urllib.error.HTTPError as e:
            if e.code in (403, 429): sys.exit(f"STOP: HTTP {e.code} at {url}")
            html = b""
        open(path, "wb").write(html); time.sleep(DELAY)
    return tmparse.parse_league_table(open(path, errors="ignore").read())
rows = []
for cid, E in entry.items():
    p = pl[(pl.club_id == cid) & (pl.start == E - 1)]
    if p.empty: p = pl[(pl.club_id == cid) & (pl.start == E - 2)]; yr = E - 2
    else: yr = E - 1
    if p.empty or pd.isna(p.league_code.iloc[0]): continue
    code, rk = p.league_code.iloc[0], p["rank"].iloc[0]
    tb = [r for r in table(code, yr) if r["club_id"] not in mco_ids and r["club_id"] != cid]
    for r in sorted(tb, key=lambda r: abs(r["rank"] - rk))[:K]:
        rows.append({"treated_id": cid, "entry": E, "ref_season": yr, "league_code": code, "treated_rank": rk, "control_id": r["club_id"], "control": r["club"], "control_rank": r["rank"]})
cm = pd.DataFrame(rows); cm.to_csv(os.path.join(ROOT, "data", "tm", "control_map.csv"), index=False)
pd.DataFrame({"tm_id": sorted(cm.control_id.unique())}).to_csv(os.path.join(ROOT, "data", "tm", "ids_controls.csv"), index=False)
print("treated with controls:", cm.treated_id.nunique(), " distinct controls:", cm.control_id.nunique())
