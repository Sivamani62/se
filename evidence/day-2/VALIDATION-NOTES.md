# Day 2 — Sealed Lab Infrastructure: Validation Notes

**Engagement:** Meridian Outfitters (fabricated target) — authorized, offline lab
**Date:** 2026-12-03 (Week 1, Day 2)
**Scope:** loopback only (`127.0.0.1`) — no real person, mailbox, domain or service is involved

---

## Result

All five Day 2 phases completed and verified. Acceptance check: **13 passed, 0 failed** (`evidence/validate_day2.sh`).

| Phase | What was done | Result |
|---|---|---|
| 2.1 Start Meridian target | `meridian-target` container started on `127.0.0.1:8081` | Up, `HTTP/1.1 200 OK` |
| 2.2 Author compose file | `infra/docker-compose.yml` — MailHog + GoPhish, every published port bound to `127.0.0.1` | No `0.0.0.0` bindings |
| 2.3 Bring up the stack | `docker compose -f infra/docker-compose.yml up -d` | `se-mailhog` and `se-gophish` both Up |
| 2.4 Rotate GoPhish admin password | Forced reset form used; new password stored privately | Re-login with new password succeeds |
| 2.5 Prove mail sink | `evidence/sink_test.py` sent one fabricated message to `127.0.0.1:1025` | MailHog total `0 → 1`, nothing left the machine |

## Running services (loopback only)

```
meridian-target   127.0.0.1:8081->80/tcp
se-mailhog        127.0.0.1:1025->1025/tcp (SMTP), 127.0.0.1:8025->8025/tcp (UI/API)
se-gophish        127.0.0.1:3333->3333/tcp (admin, HTTPS), 127.0.0.1:8080->80/tcp (landing)
```

## Evidence captured (`evidence/day-2/`)

| File | What it shows |
|---|---|
| `day2-01-compose-file.png` | `infra/docker-compose.yml` with every published port explicitly on `127.0.0.1`; grep proof that no `0.0.0.0` binding exists |
| `day2-02-compose-ps.png` | `docker compose ps` + `docker ps` showing `se-mailhog`, `se-gophish` and `meridian-target` Up with 127.0.0.1 ports; wildcard count = 0 |
| `day2-03-gophish-dashboard.png` | GoPhish admin dashboard reached at `https://127.0.0.1:3333` after logging in with the **rotated** password |
| `day2-04-mailhog-sink.png` | MailHog inbox at `http://127.0.0.1:8025` with the captured `[LAB SIMULATION]` sink-test message opened |
| `day2-04-mailhog-sink-terminal.png` | Terminal proof of the sink test (`before=0 → after=1`) and the loopback-only check |
| `day2-05-credentials-rotated.png` | Password-rotation proof: credentials file exists, is mode `600`, re-login with new password succeeds (password redacted in the image) |

Supporting logs and tooling are in `evidence/terminal-logs/`; the acceptance script is `evidence/validate_day2.sh`.

## Private credential handling

- Password rotated from the one-time first-boot default printed by the container.
- Stored in `~/se-engagement/infra/credentials.local.md` on the Linux filesystem with mode **600** (`-rw-------`).
- A copy for the Windows project tree lives at `infra/credentials.local.md`; the WSL `/mnt/c` drvfs mount cannot enforce Unix modes, so the `0600` file in the Linux filesystem is the authoritative private copy.
- `infra/.gitignore` contains `*` / `!.gitignore`, so credentials are never committed.

## How to operate / cease-fire

```bash
# from the repo root
docker compose -f infra/docker-compose.yml up -d      # start MailHog + GoPhish
docker compose -f infra/docker-compose.yml ps         # check state + bindings
docker compose -f infra/docker-compose.yml down -v    # RoE clause 6 cease-fire
```

## Note on this Day's scope

This day is sealed-infrastructure only. No email was sent to any real address; `target.se-lab.test`
is fabricated and does not resolve. Every service is reachable only from `127.0.0.1`.
