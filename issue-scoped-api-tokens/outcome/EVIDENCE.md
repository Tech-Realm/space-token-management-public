# Evidence: issue-scoped-api-tokens

Recorded by `lp pack check` in the TechRealm sandbox (lp 1.0.7). Re-run it yourself: `logicpacks pack check issue-scoped-api-tokens`.

## Checks

```yaml
# Run with the pack folder as the working directory (lp pack check does this).
checks:
  - name: lifecycle-selftest
    run: "mkdir -p outcome/out && python3 code/tokens.py --db outcome/out/selftest.db selftest"
    expect_regex: "RESULT OK"
  - name: cli-issue-list-export
    run: "rm -f outcome/out/cli.db && mkdir -p outcome/out && export TOKENS_ADMIN_SECRET=check-only && python3 code/tokens.py --db outcome/out/cli.db issue alice --team growth --scopes read,llm >/dev/null && python3 code/tokens.py --db outcome/out/cli.db list | grep -c alice"
    expect_stdout: "1"
  - name: issue-refused-without-admin-secret
    run: "env -u TOKENS_ADMIN_SECRET python3 code/tokens.py --db outcome/out/cli.db issue mallory"
    expect_exit: 1
```

## Version 1.0.0: 7 of 7 recorded runs passed

| when | route | inputs | env | result | secs |
|---|---|---|---|---|---|
| 2026-12-04T00:26:48 | stdlib-sqlite | default | darwin-a8f040c2 | PASS | 0.68 |
| 2026-12-04T18:02:12 | stdlib-sqlite | default | darwin-a8f040c2 | PASS | 0.72 |
| 2026-12-04T18:02:13 | stdlib-sqlite | default | darwin-a8f040c2 | PASS | 0.59 |
| 2026-12-04T18:02:13 | stdlib-sqlite | default | darwin-a8f040c2 | PASS | 0.55 |
| 2026-12-04T18:19:08 | stdlib-sqlite | default | darwin-a8f040c2 | PASS | 0.28 |
| 2026-12-04T18:19:09 | stdlib-sqlite | default | darwin-a8f040c2 | PASS | 0.27 |
| 2026-12-04T18:19:09 | stdlib-sqlite | default | darwin-a8f040c2 | PASS | 0.28 |

