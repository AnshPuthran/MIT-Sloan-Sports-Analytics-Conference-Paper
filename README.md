# MCO clubs: what happens when a club joins a multi-club ownership group (replication repo)

Data: Transfermarkt league placings and all-transfers pages for 116 clubs under about 30 owner groups and 313 never-MCO comparison clubs, plus the original hand-compiled export for 24 clubs (City Football Group, Red Bull, BlueCo).
Source: Transfermarkt (transfermarkt.com). Raw HTML pages are not included; derived tables are in `data/tm/` and `data/ext/`.
Derived tables only; the raw pages are not redistributed. Transfermarkt remains the source of all underlying data.

## Reproduce
```
pip install -r requirements.txt
python3 code/99_run_all.py              # analysis from cached data; writes output/, output_ext/
python3 code/99_run_all.py --collect    # also re-collects Transfermarkt pages (slow; 2.5 s between requests; stops on any block)
sh paper/build.sh                       # builds paper_v3.pdf and paper_v3.docx (needs pandoc and xelatex)
```

| Script | Purpose |
|---|---|
| `12_club_ids.py`, `12b_pick_ids.py` | Resolve club names on the holdings list to Transfermarkt IDs |
| `13_collect.py`, `13b_verify_ids.py` | Polite page collector (cached, stops on 403/429/captcha); check every ID against the club page title |
| `tmparse.py`, `14_build_tm.py` | Parse pages into transfers, spending and league placings |
| `15_phases.py` | Before, during and after phase tables |
| `16_controls.py` | Pick six matched never-MCO clubs per treated club (same league, nearest table position) |
| `17_did.py` | Stacked difference-in-differences, event-study profile, placebo, heterogeneity |
| `20_exit.py` | Clubs that left a group |
| `18_build_ext.py`, `19_run_extended.py` | Network data for all groups; reruns scripts 03a to 10 with `MCO_DATA=ext` into `output_ext/` |
| `01`-`05`, `07`-`10` | Network analyses (prevalence, pricing, loans, flows, pair-level model, event study, loan prediction); default run is the 24-club robustness sample |
| `21_v3_figures.py` | Figures 1 to 7 |

Ownership dates come from the holdings list `data/tm/mco_list.csv` and were not audited externally.
See `DATA_DICTIONARY.md` for the original export.
