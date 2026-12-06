<!-- lp:generated:start -->
# Token management (API keys, scopes, metering, quotas) (public packs): pack index

Space `token-management-public` · category enterprise · visibility public-approved · owner waleed

## enterprise

### build-a-token-usage-dashboard 1.0.0

Turn per-key usage into a usage dashboard (by user, team, day and key) as one static HTML page

Goal: Anyone can open one page and see where API spend goes per user, team, day and key.

- path: `build-a-token-usage-dashboard/`
- keys: none
- tools: python3
- tested with: claude-opus-4
- checks: L2 test-verified · 2/2 via static-html · reliability 7/8

### issue-scoped-api-tokens 1.0.0

Issue, scope, verify, rotate and revoke per-user/team API tokens (hashed at rest, shown once, admin-gated)

Goal: A user or team gets an API token with only the scopes it needs; the token can be verified, rotated and revoked, and the raw value is never stored.

- path: `issue-scoped-api-tokens/`
- keys: TOKENS_ADMIN_SECRET
- tools: python3
- tested with: claude-opus-4
- checks: L2 test-verified · 3/3 via stdlib-sqlite · reliability 7/7
<!-- lp:generated:end -->
