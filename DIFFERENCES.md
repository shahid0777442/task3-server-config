# Differences found (snapshots of 9 December 2026)

## Found by the script

| Server | Difference | Allowed? | Reason |
| --- | --- | --- | --- |
| api-01 | `MaxAuthTries` is 6, should be 3 | No, repair | Baseline section 1. No ops note approves it. |
| api-01 | `X11Forwarding` is yes, should be no | No, repair | Baseline section 1. No ops note approves it. |
| api-01 | Account `sanjib` (sudo) still exists | No, repair | Ops note 2026-10-31: his last working day. He was removed from other servers, not this one. |
| api-02 | Account `sanjib` (sudo) still exists | No, repair | Same as api-01. |
| web-01 | `net.ipv4.tcp_syncookies` is 0, should be 1 | No, repair | Baseline section 1. No ops note approves it. The 2026-11-12 approval covers TLS settings only. |

None of these five is an allowed difference.

## Also noticed by hand (outside the ten checks)

| Server | Difference | Allowed? | Reason |
| --- | --- | --- | --- |
| api-02 | Runs the two feed-sync cron jobs | No, repair | API servers must have no crontab entries. feed-01 already runs the same jobs, so episodes may be imported twice. |
| api-02 | `UPSTREAM_TIMEOUT_S=30` and nginx `proxy_read_timeout 30s` | No, repair | Ops note 2026-10-20: a temporary test, to revert after the sale. The sale ended on 2026-11-03. |
| api-01 | Extra setting `SEARCH_CACHE_TTL_S=120` | Ask the platform lead | Not in the baseline or the ops notes. Removing it blindly could break search. |

`DB_POOL_SIZE=8` and `WEB_CONCURRENCY=9` are correct for 4 vCPUs (baseline sizing formulas).

`sanjib` also appears on bastion-01, which is outside this task but should be fixed urgently.
