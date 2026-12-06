# build-a-token-usage-dashboard

Turn per-key usage into a usage dashboard (by user, team, day and key) as one static HTML page

## Goal
Anyone can open one page and see where API spend goes per user, team, day and key.

## Steps
1. Export usage: `tokens.py --db tokens.db usage-csv > usage.csv` (or LiteLLM /spend/logs).
2. `python3 code/usage_dash.py usage.csv usage.html`.
3. Open locally (`agopen usage.html`) or serve via the tunnel; never publish to a third-party host.

## Edge cases
- Empty CSV -> page says 0 rows.
- Many keys: the page is sorted by spend; add pagination past ~500 rows.

## Don'ts
- Don't include raw tokens or prompt text in the export.
