"""13_collect.py: polite, cached, resumable collection of Transfermarkt pages for a list of club IDs.
Usage: python3 code/13_collect.py data/tm/club_ids_final.csv   (column 'tm_id')
For each club: /alletransfers/verein/{id} and /platzierungen/verein/{id} -> data/raw_html/ (local only, not for publication).
One request every DELAY seconds; stops immediately on HTTP 403/429/captcha (no circumvention).
"""
import gzip, os, sys, time, urllib.request, urllib.error
import pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DELAY = 2.5
UA = {"User-Agent": "Mozilla/5.0 (research script; academic replication study)", "Accept-Encoding": "gzip"}
PAGES = {"transfers": "alletransfers", "placings": "platzierungen"}

def fetch(kind, cid):
    path = os.path.join(ROOT, "data", "raw_html", kind, f"{cid}.html")
    if os.path.exists(path) and os.path.getsize(path) > 5000: return path, False
    url = f"https://www.transfermarkt.com/x/{PAGES[kind]}/verein/{cid}"
    for k in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                html = r.read()
                if r.headers.get("Content-Encoding") == "gzip": html = gzip.decompress(html)
            if b"captcha" in html[:5000].lower(): sys.exit(f"STOP: captcha at {url}")
            open(path, "wb").write(html); time.sleep(DELAY); return path, True
        except urllib.error.HTTPError as e:
            if e.code in (403, 429): sys.exit(f"STOP: HTTP {e.code} at {url}; not retrying or working around.")
            if e.code == 404: open(path, "wb").write(b"404" * 2000); return path, True
            time.sleep(5)
        except (TimeoutError, urllib.error.URLError):
            time.sleep(8)
    print("failed", url); return None, True

if __name__ == "__main__":
    ids = pd.read_csv(sys.argv[1])["tm_id"].dropna().astype(int).unique().tolist()
    n = 0
    for cid in ids:
        for kind in PAGES:
            p, fresh = fetch(kind, cid); n += fresh
        print(cid, "ok", flush=True)
    print("done; new requests:", n)
