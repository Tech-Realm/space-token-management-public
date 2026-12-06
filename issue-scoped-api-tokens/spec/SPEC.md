# issue-scoped-api-tokens

Issue, scope, verify, rotate and revoke per-user/team API tokens (hashed at rest, shown once, admin-gated)

## Goal
A user or team gets an API token with only the scopes it needs; the token can be verified, rotated and revoked, and the raw value is never stored.

## Steps
1. Set TOKENS_ADMIN_SECRET (vault) on the server; only the admin path can issue/rotate/revoke.
2. Issue: `tokens.py --db tokens.db issue <user> --team <team> --scopes read,llm [--ttl-min 120] [--cap-usd 5] [--rpm 60]`; hand the raw token over once.
3. Verify on every request: `verify(raw, scope)` -> ok / unknown / revoked / expired / scope / quota / rate.
4. Rotate: `rotate <id>` issues a replacement with the same scopes and revokes the old one; Revoke: `revoke <id>` (idempotent).
5. Export: `list` (no raw values) and `usage-csv` for dashboards.

## Edge cases
- Short-lived tokens: cap the TTL (24 h in our DSM pattern).
- Clock skew on expiry: compare server time only.
- A leaked token: revoke + rotate; the hash table makes lookups O(1) without storing secrets.

## Don'ts
- Don't store or log raw tokens; don't accept a minted token on the admin path.
- Don't put tokens in URLs in production (headers only).
