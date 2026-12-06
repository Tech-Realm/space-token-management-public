#!/usr/bin/env python3
"""Static usage dashboard from tokens.py usage CSV: totals per user/team/day and top keys, one self-contained HTML file.
usage: usage_dash.py usage.csv out.html"""
import csv, html, sys
from collections import defaultdict


def build(rows):
    by = {k: defaultdict(float) for k in ("user", "team", "day", "token_id")}
    for r in rows:
        for k in by:
            by[k][r[k]] += float(r["usd"])
    sect = ""
    for k, d in by.items():
        trs = "".join("<tr><td>%s</td><td>%.6f</td></tr>" % (html.escape(n), v) for n, v in sorted(d.items(), key=lambda x: -x[1]))
        sect += "<h2>By %s</h2><table><tr><th>%s</th><th>USD</th></tr>%s</table>" % (k, k, trs)
    tot = sum(float(r["usd"]) for r in rows)
    return ("<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>API usage</title>"
            "<style>body{font:15px system-ui;margin:24px;max-width:760px}table{border-collapse:collapse;width:100%%}td,th{padding:6px;border-bottom:1px solid #eee;text-align:left}</style>"
            "<h1>API usage</h1><p>Total <b>USD %.6f</b> across %d rows</p>%s" % (tot, len(rows), sect))


if __name__ == "__main__":
    rows = list(csv.DictReader(open(sys.argv[1])))
    open(sys.argv[2], "w").write(build(rows))
    print("rows=%d wrote %s" % (len(rows), sys.argv[2]))
