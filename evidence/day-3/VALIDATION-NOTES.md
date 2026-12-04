# Day 3 — OSINT Pass 1: Validation Notes

**Engagement:** Meridian Outfitters (fabricated target) — authorized, offline lab  
**Date:** 2026-12-04 (Week 1, Day 3)  
**Scope:** loopback only (`127.0.0.1`) — no real person, domain, mailbox or service is involved  
**Validator:** `evidence/validate_day3.sh` — 56 mandatory checks  
**Result:** **56 passed, 0 failed — Day 3 COMPLETE**

---

## Result summary

| Phase | Deliverable | Result |
|---|---|---|
| 3.1 HTTP headers | `osint/headers.txt` | 7 custom signals: PHP/7.4.29, Meridian-Portal/2.3.1, Okta/M365/PostgreSQL, GitLab Runner #4287, `svc-ci@`, `prod`, `X-Debug-Token` |
| 3.2 Surface enumeration | `robots.txt`, `sitemap.xml`, `status.html` | 6 disallowed paths, 10 sitemap URLs, 9 internal hostnames |
| 3.3 PDF metadata | `osint/documents/*.pdf`, `osint/report.pdf` | Nadia Harper, `nharper-adm`, `msilva`, `lfisher`, `svc-ci` |
| 3.4 theHarvester | `osint/harvester-output.txt` | Documented null result (target does not resolve publicly) |
| 3.5 Automation | `osint/recon.py`, `osint/targets.json` | 5 targets; `first.last@target.se-lab.test`; 4 decoys excluded |
| 3.6 Homepage source | `osint/index-source.html` | Meridian-CMS 4.2.1, C. Ellis, commit `a3f9d21`, `svc-ci` builder |
| 3.7 About page | `osint/about.html` | Marcus Webb CFO; Cascade, Alpine, Kestrel; M365/Okta/Confluence/GitLab CE |
| 3.8 Status page | `osint/status.html` | 9 hostnames; base64 → `nharper-adm:grafana-admin-debug-2026-09` |
| 3.9 Config backup | `osint/config.php.bak` | DB host/password, 2 SHA-1 admin hashes, 2 developer TODOs |
| 3.10 Dashboard | `osint/dashboard.json` | 5 login events, 4 network segments, 3 alert recipients |
| 3.11 Git repository | `osint/git-config.txt`, `osint/git-log.txt` | GitLab remote; 6 commits; 4 contributor e-mails |

## Required deliverables

```
osint/recon-methodology.md        all 11 technique sections (3.1–3.11)
osint/recon.py                    automation, de-obfuscates and excludes decoys
osint/targets.json                5 targets, naming convention, excluded list
osint/recon-summary.md            human-readable findings, metadata identities
osint/report.pdf                  quarterly report (metadata reference)
osint/index-source.html           homepage source
osint/about.html                  about page
osint/status.html                 status page
osint/config.php.bak              config backup
osint/dashboard.json              monitoring dashboard
osint/git-config.txt              git remote config
osint/git-log.txt                 git commit log
osint/documents/jd-sre.pdf        SRE job description
osint/documents/jd-finance-analyst.pdf
osint/documents/quarterly-report.pdf
roe/threat-model.md               updated with real findings; no placeholders
```

Supporting captures: `robots.txt`, `sitemap.xml`, `team.html`, `headers.txt`, `harvester-output.txt`, `harvester-target.json`.

## Evidence captured (`evidence/`)

| File | What it shows |
|---|---|
| `day3-01-http-headers.png` | `curl -D -` output with every `X-*` and `Vary` header |
| `day3-02-hidden-paths.png` | `robots.txt`, `sitemap.xml`, and `status.html` in one view |
| `day3-03-pdf-metadata.png` | `exiftool` on `report.pdf` and both job-description PDFs |
| `day3-04-recon-py-output.png` | `recon.py` run + full `targets.json` (5 targets + excluded list) |
| `day3-05-homepage-source.png` | `grep` of generator/author meta tags and both HTML comments |
| `day3-06-about-page.png` | `grep` of Marcus Webb, vendor names, and tech stack |
| `day3-07-status-page.png` | 9 internal hostnames + decoded base64 credential |
| `day3-08-config-backup.png` | `config.php.bak` with DB password, hashes, TODOs |
| `day3-09-dashboard.png` | `json.tool` output with login events and 4 network segments |
| `day3-10-git-repo.png` | `.git/logs/HEAD` commit history + contributor e-mails + remote |

Copies of the ten PNGs are also kept in `evidence/day-3/` for a per-day folder layout.

## Key findings

- **Marcus Webb is CFO** and owns finance/procurement; the press page routes interviews through him.
- **Metadata-only identities:** Nadia Harper / `nharper-adm`, Maria Silva / `msilva`, Lena Fisher / `lfisher`, and service account `svc-ci`. None appear on `team.html`.
- **Grafana credential:** `nharper-adm:grafana-admin-debug-2026-09` (base64 comment on `status.html`).
- **Database credential:** `portal_app:M3rid1@n-Portal-2024!` on `db-internal.target.se-lab.test`.
- **Legacy hashes:** `nharper-adm` → `password`; `svc-ci` → `qwerty`.
- **Live target list:** Priya Nair, Omar Reyes, Lena Fisher, Kwame Osei, Dana Brooks.
- **Excluded decoys:** `hello@`, `press@`, `careers@` (role inboxes), `rohan.vance@` (left 2022).

## How to reproduce

```bash
cd ~/se-engagement
source .venv/bin/activate

# 1. Raw collection
curl -sS -D osint/headers.txt -o /dev/null http://127.0.0.1:8081/
curl -sS http://127.0.0.1:8081/ -o osint/index-source.html
curl -sS http://127.0.0.1:8081/about.html -o osint/about.html
curl -sS http://127.0.0.1:8081/status.html -o osint/status.html
curl -sS http://127.0.0.1:8081/robots.txt -o osint/robots.txt
curl -sS http://127.0.0.1:8081/sitemap.xml -o osint/sitemap.xml
curl -sS http://127.0.0.1:8081/config.php.bak -o osint/config.php.bak
curl -sS http://127.0.0.1:8081/monitoring/dashboard.json -o osint/dashboard.json
curl -sS http://127.0.0.1:8081/deploy/.git/config -o osint/git-config.txt
curl -sS http://127.0.0.1:8081/deploy/.git/logs/HEAD -o osint/git-log.txt
# ...PDFs as documented in osint/recon-methodology.md

# 2. Automation
cd osint && python recon.py

# 3. Acceptance
cd .. && bash evidence/validate_day3.sh
```

## Notes and deviations

- **Terminal evidence:** this session is headless (no GUI terminal), so the ten PNGs are terminal-style renders of **verbatim live command output**, generated by `evidence/terminal-logs/capture_day3.py`. Each transcript is stored beside the PNG in `evidence/terminal-logs/`. The images are not hand-written mock-ups; every line comes from the command shown in the `$` prompt.
- **Black-box discipline:** all findings were obtained through HTTP against `127.0.0.1:8081`. The target's source files were not used for the recon itself.
- **theHarvester null result:** `target.se-lab.test` is a reserved, fabricated name with no public DNS record, so public sources return no hosts, e-mails or people. This is documented as the expected null finding, not a failure.
- **Hostname count:** `status.html` itself lists 7 hosts. Two more (`db-internal.target.se-lab.test` from `config.php.bak` and the apex `target.se-lab.test`) were confirmed during the same pass, giving the 9 unique internal hostnames required by the checklist.
- **Threat model:** `roe/threat-model.md` was created/updated during Day-3 close-out so the pre-recon hypothesis is replaced by the confirmed findings. It contains no `[FILL IN]` placeholders and includes the Marcus Webb (CFO) row.
- **Safety:** no e-mail was sent and no real credential was used. The MailHog/GoPhish stack from Day 2 remains loopback-only.

## Close-out checklist

- [x] `recon-methodology.md` documents every technique in order (3.1–3.11).
- [x] At least 7 subdomains recorded from robots/sitemap/status (9 unique).
- [x] At least 3 metadata-only identities recorded (Nadia Harper, `nharper-adm`, `msilva`, `lfisher`, `svc-ci`).
- [x] `recon.py` runs cleanly and produces `targets.json`.
- [x] `targets.json` contains exactly 5 real people; role inboxes and stale ex-employee are excluded.
- [x] E-mail convention inferred as `first.last@target.se-lab.test`.
- [x] `recon-summary.md` replaces the Day-1 hypothesis with real findings.
- [x] `index-source.html` saved; generator tag and both comments found.
- [x] `about.html` saved; Marcus Webb CFO and 3 vendors identified.
- [x] `status.html` saved; 9 hostnames; base64 decoded to `nharper-adm` credential.
- [x] `config.php.bak` saved; DB password and 2 admin hashes recorded.
- [x] `dashboard.json` saved; 5 login events and 4 network segments recorded.
- [x] `git-config.txt` and `git-log.txt` saved; 6 commits and 4 contributor e-mails found.
- [x] `recon-methodology.md` has all 11 technique sections.
- [x] Threat model has no placeholders and includes Marcus Webb CFO.
- [x] All 10 Day-3 screenshots captured to `evidence/` (`day3-01` through `day3-10`).
