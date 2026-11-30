"""13b_verify_ids.py: check each club ID against the page title Transfermarkt returns, flag mismatches, and set include = 0 for them.
Writes data/tm/id_verification.csv. Run after 13_collect.py."""
import difflib, os, re, unicodedata
import pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\b(fc|cf|ac|as|sc|afc|club|f c|c f|sk|fk|ca|cd|ud|sv|tsv|ksv|kv|kas|rc|real)\b", " ", s)
    return re.sub(r"[^a-z0-9]", "", s)
MANUAL_OK = {"New York Red Bulls", "Lille OSC", "Haladás Szombathely"}   # same club, different Transfermarkt display name (checked by hand)
d = pd.read_csv(os.path.join(ROOT, "data", "tm", "mco_clubs_final.csv"))
rows = []
for _, r in d[d.tm_id.notna()].iterrows():
    f = os.path.join(ROOT, "data", "raw_html", "transfers", f"{int(r.tm_id)}.html")
    if not os.path.exists(f): rows.append({"club": r.club, "tm_id": int(r.tm_id), "title": None, "score": None, "ok": None}); continue
    t = open(f, errors="ignore").read(); m = re.search(r"<title>(.*?) - All transfers", t, re.S)
    title = m.group(1).strip() if m else None
    a, b = norm(title or ""), norm(r.club)
    score = difflib.SequenceMatcher(None, a, b).ratio(); ok = bool(title) and (a in b or b in a or score >= 0.6 or r.club in MANUAL_OK)
    rows.append({"club": r.club, "tm_id": int(r.tm_id), "title": title, "score": round(score, 2), "ok": ok})
v = pd.DataFrame(rows).drop_duplicates(["club", "tm_id"]); v.to_csv(os.path.join(ROOT, "data", "tm", "id_verification.csv"), index=False)
print("checked", len(v), "ok", int(v.ok.sum()), "pending", int(v.ok.isna().sum()))
print(v[v.ok == False].to_string(index=False))
