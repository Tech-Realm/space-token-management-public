# Evidence: build-a-token-usage-dashboard

Recorded by `lp pack check` in the TechRealm sandbox (lp 1.0.7). Re-run it yourself: `logicpacks pack check build-a-token-usage-dashboard`.

## Checks

```yaml
# Run with the pack folder as the working directory (lp pack check does this).
checks:
  - name: dashboard-renders
    run: "mkdir -p outcome/out && python3 code/usage_dash.py outcome/fixtures/usage.csv outcome/out/usage.html && grep -o '<h2>By' outcome/out/usage.html | wc -l | tr -d ' '"
    expect_stdout: "4"
  - name: totals-correct
    run: "grep -o 'USD 0.246800' outcome/out/usage.html"
    expect_stdout: "USD 0.246800"
```

## Version 1.0.0: 7 of 8 recorded runs passed

| when | route | inputs | env | result | secs |
|---|---|---|---|---|---|
| 2026-12-04T00:26:47 | static-html | default | darwin-a8f040c2 | FAIL | 0.17 |
| 2026-12-04T00:27:24 | static-html | default | darwin-a8f040c2 | PASS | 0.23 |
| 2026-12-04T18:02:10 | static-html | default | darwin-a8f040c2 | PASS | 0.24 |
| 2026-12-04T18:02:11 | static-html | default | darwin-a8f040c2 | PASS | 0.23 |
| 2026-12-04T18:02:11 | static-html | default | darwin-a8f040c2 | PASS | 0.18 |
| 2026-12-04T18:19:08 | static-html | default | darwin-a8f040c2 | PASS | 0.05 |
| 2026-12-04T18:19:08 | static-html | default | darwin-a8f040c2 | PASS | 0.05 |
| 2026-12-04T18:19:08 | static-html | default | darwin-a8f040c2 | PASS | 0.05 |

## Inputs (fixtures)

- `outcome/fixtures/usage.csv`

