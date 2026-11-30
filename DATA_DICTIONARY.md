# Data dictionary

## data/raw/MCO_Transfers_All.xlsx  (sheet "Transfers", 12,182 rows)
One row per transfer per tracked club (club-side). Source: Transfermarkt club transfer pages, compiled by hand; player and club IDs are Transfermarkt IDs taken from page links.

| Column | Meaning |
|---|---|
| MCO | Owner group: City Football Group, Red Bull GmbH, BlueCo |
| Club, Club Nation, Club TM ID | Tracked club whose sheet the row comes from |
| Season, Season Start Year | Season label (e.g. 24/25) and its start year |
| MCO Period | Pre-MCO / MCO / Post-MCO relative to the group's ownership of Club |
| Direction | Arrival or Departure from the Club's side |
| Player, Player TM ID | Player |
| Transfer Type | Transfermarkt category (Permanent, Loan, End of loan, Free transfer, Youth promotion, ...) |
| Fee (€), Fee (as listed) | Parsed fee in euros (blank if undisclosed) and the raw text |
| Other Club, Other Club TM ID | Counterparty |
| Other Club Level | First team / Youth / Reserve / College / No club |
| Youth Transfer | Counterparty is a youth side |
| Other Club MCO Parent | Group of the counterparty, if tracked |
| Other Club in Same MCO (at time) | Yes / No / Own youth/reserve team / N/A |
| Intra-MCO Transfer | Source flag: counterparty in same group at the time |
| Mirrored in Other Club's Sheet | Same move appears in the counterparty's tracked sheet |

## data/clean/moves_rows.csv  (12,175 rows)
Raw columns renamed (mco, club, club_id, season, start, period, dir, player, pid, type, fee, fee_raw, other, other_id, other_level, youth, other_parent, same_mco, intra, mirrored) plus:
- `kind`: Loan, Loan return, Permanent, Permanent (undisclosed), Free, Youth promotion, Other
- `internal`: strict sister-club move (see code/01_clean.py docstring)
- `internal_flag_raw`: the source Intra-MCO flag
- `farm_or_academy`: flagged by the source but excluded (academy/reserve counterparty or farm-club link)
- `fee_m`, `fee_known`: fee in EUR millions; blank = undisclosed/not listed
- `is_mirror_dup`: mirrored arrival copy dropped from moves_unique.csv

## data/clean/moves_unique.csv  (11,802 rows): rows minus mirrored arrival copies.
## data/clean/spells.csv: one row per acquisition matched to the next ownership-ending exit (see 03a_spells.py).
## data/clean/loans.csv: one row per completed loan with loan_type (sister/outside/farm) and outcome (see 04_loans.py).
