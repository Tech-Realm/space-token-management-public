#!/usr/bin/env python3
"""Scoped API tokens: issue, verify (scope), meter, quota, rotate, revoke, usage export. stdlib + sqlite.

Raw token is shown once; only its SHA-256 is stored (GitHub PAT pattern). Admin actions need the admin secret
from env TOKENS_ADMIN_SECRET (never a minted token), so a leaked user token can't mint or revoke others.
usage: tokens.py --db F issue USER [--team T] [--scopes a,b] [--ttl-min N] [--cap-usd X] [--rpm N]
       tokens.py --db F verify RAW SCOPE | meter RAW MODEL IN OUT | revoke ID | rotate ID | list | usage-csv | selftest
"""
import argparse, csv, hashlib, hmac, io, json, os, secrets, sqlite3, sys, time

RATES = {"glm-5": (0.60, 2.20), "small": (0.05, 0.20)}  # USD per 1M tokens (in, out); example rate table, edit per gateway
PREFIX = "lpt_"


def db(path):
    c = sqlite3.connect(path)
    c.executescript("""
    create table if not exists tokens(id text primary key, hash text unique, user text, team text, scopes text,
      created real, expires real, revoked real, cap_usd real, rpm int, replaced_by text);
    create table if not exists usage(ts real, token_id text, model text, tin int, tout int, usd real);""")
    return c


def h(raw):
    return hashlib.sha256(raw.encode()).hexdigest()


def issue(c, user, team="", scopes=("read",), ttl_min=0, cap_usd=0.0, rpm=0):
    raw = PREFIX + secrets.token_urlsafe(32)
    tid = "tk_" + secrets.token_hex(6)
    now = time.time()
    c.execute("insert into tokens values(?,?,?,?,?,?,?,?,?,?,?)", (tid, h(raw), user, team, ",".join(scopes), now,
              now + ttl_min * 60 if ttl_min else 0, 0, cap_usd, rpm, None))
    c.commit()
    return tid, raw


def lookup(c, raw):
    r = c.execute("select id,scopes,expires,revoked,cap_usd,rpm from tokens where hash=?", (h(raw),)).fetchone()
    return r


def verify(c, raw, scope, now=None):
    now = now or time.time()
    r = lookup(c, raw)
    if not r:
        return False, "unknown"
    tid, scopes, exp, rev, cap, rpm = r
    if rev:
        return False, "revoked"
    if exp and now > exp:
        return False, "expired"
    if scope not in scopes.split(",") and "*" not in scopes.split(","):
        return False, "scope"
    if cap and spent(c, tid) >= cap:
        return False, "quota"
    if rpm and c.execute("select count(*) from usage where token_id=? and ts>?", (tid, now - 60)).fetchone()[0] >= rpm:
        return False, "rate"
    return True, tid


def spent(c, tid):
    return c.execute("select coalesce(sum(usd),0) from usage where token_id=?", (tid,)).fetchone()[0]


def meter(c, raw, model, tin, tout):
    ok, tid = verify(c, raw, "llm")
    if not ok:
        return False, tid
    if model not in RATES:
        return False, "unpriced-model"  # report honestly, never bill 0
    ri, ro = RATES[model]
    usd = round(tin / 1e6 * ri + tout / 1e6 * ro, 6)
    c.execute("insert into usage values(?,?,?,?,?,?)", (time.time(), tid, model, tin, tout, usd))
    c.commit()
    return True, usd


def revoke(c, tid):
    c.execute("update tokens set revoked=? where id=? and revoked=0", (time.time(), tid))
    c.commit()


def rotate(c, tid):
    r = c.execute("select user,team,scopes,cap_usd,rpm from tokens where id=?", (tid,)).fetchone()
    nid, raw = issue(c, r[0], r[1], r[2].split(","), 0, r[3], r[4])
    c.execute("update tokens set replaced_by=? where id=?", (nid, tid))
    revoke(c, tid)
    return nid, raw


def listing(c):
    return [dict(zip(("id", "user", "team", "scopes", "expires", "revoked", "cap_usd", "spent_usd"), (*r, round(spent(c, r[0]), 6))))
            for r in c.execute("select id,user,team,scopes,expires,revoked,cap_usd from tokens order by created")]


def usage_csv(c):
    b = io.StringIO()
    w = csv.writer(b)
    w.writerow(["day", "user", "team", "token_id", "model", "requests", "tokens_in", "tokens_out", "usd"])
    for r in c.execute("""select date(u.ts,'unixepoch'), t.user, t.team, u.token_id, u.model, count(*), sum(tin), sum(tout), round(sum(usd),6)
                          from usage u join tokens t on t.id=u.token_id group by 1,2,3,4,5 order by 1,2"""):
        w.writerow(r)
    return b.getvalue()


def admin_ok():
    want = os.environ.get("TOKENS_ADMIN_SECRET", "")
    got = os.environ.get("TOKENS_ADMIN_PRESENTED", want)
    return bool(want) and hmac.compare_digest(want, got)


def selftest(path):
    if os.path.exists(path):
        os.remove(path)
    c = db(path)
    tid, raw = issue(c, "alice", "growth", ["read", "llm"], cap_usd=0.01, rpm=1000)
    assert raw.startswith(PREFIX) and raw not in open(path, "rb").read().decode("latin1"), "raw token stored"
    assert verify(c, raw, "read")[0] and not verify(c, raw, "admin")[0]
    ok, usd = meter(c, raw, "glm-5", 1000, 200)
    assert ok and usd > 0
    assert meter(c, raw, "mystery", 1, 1) == (False, "unpriced-model")
    while verify(c, raw, "llm")[0]:
        meter(c, raw, "glm-5", 100000, 0)
    assert verify(c, raw, "llm")[1] == "quota"
    t2, raw2 = issue(c, "bob", "ops", ["read"], ttl_min=1)
    assert verify(c, raw2, "read", now=time.time() + 120)[1] == "expired"
    nid, raw3 = rotate(c, t2)
    assert verify(c, raw2, "read")[1] == "revoked" and verify(c, raw3, "read")[0]
    rows = listing(c)
    assert len(rows) == 3 and any(r["id"] == nid for r in rows)
    out = usage_csv(c)
    assert "alice" in out and "glm-5" in out and raw not in out
    print("issued=%d metered_usd=%.6f csv_rows=%d" % (len(rows), spent(c, tid), out.count("\n") - 1))
    print("RESULT OK")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="tokens.db")
    ap.add_argument("cmd")
    ap.add_argument("args", nargs="*")
    ap.add_argument("--team", default="")
    ap.add_argument("--scopes", default="read")
    ap.add_argument("--ttl-min", type=int, default=0)
    ap.add_argument("--cap-usd", type=float, default=0)
    ap.add_argument("--rpm", type=int, default=0)
    a = ap.parse_args()
    if a.cmd == "selftest":
        return selftest(a.db)
    c = db(a.db)
    if a.cmd in ("issue", "revoke", "rotate") and not admin_ok():
        sys.exit("admin secret required (env TOKENS_ADMIN_SECRET)")
    if a.cmd == "issue":
        tid, raw = issue(c, a.args[0], a.team, a.scopes.split(","), a.ttl_min, a.cap_usd, a.rpm)
        print(json.dumps({"id": tid, "token": raw, "note": "shown once; store it now"}))
    elif a.cmd == "verify":
        print(json.dumps(verify(c, a.args[0], a.args[1])))
    elif a.cmd == "meter":
        print(json.dumps(meter(c, a.args[0], a.args[1], int(a.args[2]), int(a.args[3]))))
    elif a.cmd == "revoke":
        revoke(c, a.args[0]); print("revoked", a.args[0])
    elif a.cmd == "rotate":
        print(json.dumps(dict(zip(("id", "token"), rotate(c, a.args[0])))))
    elif a.cmd == "list":
        print(json.dumps(listing(c), indent=1))
    elif a.cmd == "usage-csv":
        sys.stdout.write(usage_csv(c))


if __name__ == "__main__":
    main()
