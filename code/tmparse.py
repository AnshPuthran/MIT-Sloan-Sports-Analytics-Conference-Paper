"""tmparse.py: parsers for Transfermarkt pages (all-transfers, placings, league tables, league spend)."""
import re
from bs4 import BeautifulSoup

def money_m(s):
    """'€145.00M' -> 145.0 ; '€500k' -> 0.5 ; 'Loan fee:\\n€4.00m' -> 4.0 ; None if no number."""
    if s is None: return None
    m = re.search(r"[€$£]\s*([\d.,]+)\s*([mMkKbB]n?|Th\.|bn)?", s)
    if not m: return None
    v = float(m.group(1).replace(",", ""))
    u = (m.group(2) or "").lower()
    if u.startswith("m"): return v
    if u.startswith("k") or u.startswith("th"): return v / 1000
    if u.startswith("b"): return v * 1000
    return v / 1e6

def kind_of(raw):
    r = " ".join(raw.split()).lower()
    if r.startswith("loan fee"): return "Loan"
    if "end of loan" in r: return "Loan return"
    if "loan transfer" in r: return "Loan"
    if "free transfer" in r: return "Free"
    if r in ("-", "", "?"): return "Other" if r == "-" else "Permanent (undisclosed)"
    if "€" in r or "$" in r or "£" in r: return "Permanent"
    return "Other"

def parse_alltransfers(html, club_id):
    soup = BeautifulSoup(html, "lxml")
    rows, totals = [], []
    for h in soup.select("h2.content-box-headline"):
        m = re.match(r"\s*(Arrivals|Departures)\s+(\d\d)/(\d\d)", h.get_text(" ", strip=True))
        if not m: continue
        direction, yy = m.group(1), int(m.group(2))
        start = 2000 + yy if yy <= 35 else 1900 + yy
        tbl = h.find_next("table")
        if tbl is None: continue
        # make sure the table belongs to this box
        if tbl.find_previous("h2", class_="content-box-headline") is not h: continue
        tf = tbl.find("tfoot")
        totals.append({"club_id": club_id, "start": start, "dir": direction, "total_m": money_m(tf.get_text(" ", strip=True)) if tf else None})
        for tr in tbl.select("tbody tr"):
            tds = tr.find_all("td")
            if len(tds) < 4: continue
            pl = tds[0].find("a"); cl = tds[2].find("a")
            if pl is None: continue
            pid = re.search(r"/spieler/(\d+)", pl.get("href", ""))
            oid = re.search(r"/verein/(\d+)", cl.get("href", "")) if cl else None
            raw = tds[3].get_text(" ", strip=True)
            rows.append({"club_id": club_id, "start": start, "dir": direction, "player": pl.get("title") or pl.get_text(strip=True),
                         "pid": int(pid.group(1)) if pid else None, "other": (cl.get("title") if cl else None), "other_id": int(oid.group(1)) if oid else None,
                         "fee_raw": raw, "kind": kind_of(raw), "fee_m": money_m(raw)})
    return rows, totals

def parse_placings(html, club_id):
    """League placings per season: league, code, tier, W, D, L, goals for/against, points, rank (only seasons from 1990)."""
    soup = BeautifulSoup(html, "lxml")
    out, prev = [], None
    for tbl in soup.select("table.items"):
        for tr in tbl.select("tbody tr"):
            tds = [td.get_text(" ", strip=True) for td in tr.find_all("td")]
            if len(tds) < 11 or not re.match(r"\d\d/\d\d", tds[0]): continue
            yy = int(tds[0][:2]); start = 2000 + yy if yy <= 35 else 1900 + yy
            while prev is not None and start >= prev: start -= 100
            prev = start
            if start < 1990: continue
            a = tr.find("a", href=re.compile(r"/wettbewerb/"))
            code = re.search(r"/wettbewerb/([A-Za-z0-9]+)", a["href"]).group(1) if a else None
            def num(x):
                m = re.match(r"-?\d+", x or ""); return int(m.group(0)) if m else None
            gf, ga = (None, None)
            m = re.match(r"(\d+):(\d+)", tds[7])
            if m: gf, ga = int(m.group(1)), int(m.group(2))
            out.append({"club_id": club_id, "start": start, "league": tds[2], "league_code": code, "tier": tds[3],
                        "w": num(tds[4]), "d": num(tds[5]), "l": num(tds[6]), "gf": gf, "ga": ga,
                        "points": num(tds[9]), "rank": num(tds[10])})
    return out

def parse_league_table(html):
    """League table page: rows of rank, club id, club name, games, points."""
    soup = BeautifulSoup(html, "lxml")
    out = []
    t = soup.select_one("table.items")
    if t is None: return out
    for tr in t.select("tbody tr"):
        tds = [td.get_text(" ", strip=True) for td in tr.find_all("td")]
        a = tr.find("a", href=re.compile(r"/verein/\d+"))
        if len(tds) < 8 or a is None or not re.match(r"\d+$", tds[0]): continue
        cid = int(re.search(r"/verein/(\d+)", a["href"]).group(1))
        try: pts = int(re.match(r"-?\d+", tds[-1]).group(0)); g = int(tds[3])
        except Exception: pts, g = None, None
        out.append({"rank": int(tds[0]), "club_id": cid, "club": tds[2], "games": g, "points": pts})
    return out
