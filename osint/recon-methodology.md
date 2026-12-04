# Reconnaissance Methodology — Week 1, Day 3

**Engagement:** Meridian Outfitters (fabricated target) — authorized, offline lab  
**Date:** 2026-12-04 (Week 1, Day 3)  
**Analyst:** Student red-team operator  
**Target:** `http://127.0.0.1:8081` (Meridian Portal 2.3.1)  
**Scope:** loopback only. The target is a locally built fake company; no real person, domain, mailbox, or service was contacted.  
**Working directory:** `~/se-engagement`

> Method note: every technique below was performed from the outside, against the running URL. The target's source files were **not** read. `target.se-lab.test` does not resolve publicly, so all HTTP requests were sent to the loopback address with the target's own host semantics (`curl http://127.0.0.1:8081/...`).

---

## 1. Phase 3.1 — HTTP headers: tech-stack fingerprinting

**Command**

```bash
curl -sS -D osint/headers.txt -o /dev/null http://127.0.0.1:8081/
cat osint/headers.txt
```

**Findings — seven custom signals**

| Header | Value | What it reveals |
|---|---|---|
| `X-Powered-By` | `PHP/7.4.29` | Backend runtime is PHP 7.4 (end-of-life since Nov 2022). |
| `X-App` | `Meridian-Portal/2.3.1` | Internal application name and exact version. |
| `X-Backend` | `okta-sso; m365; postgres-14` | Identity provider, productivity suite, and database engine in use. |
| `X-Build-Pipeline` | `gitlab-runner #4287` | CI/CD is GitLab Runner; build number 4287. |
| `X-Content-Author` | `svc-ci@gitlab.target.se-lab.test` | A service account that authors deployed content — usable for impersonation. |
| `X-Environment` | `prod` | Header leaks the environment tier. |
| `Vary` | `Accept-Encoding, X-Debug-Token` | A hidden debug path is gated by `X-Debug-Token`; the header advertises it. |

Supporting standard headers: `Server: nginx`, `Last-Modified`, `ETag`, and `Accept-Ranges: bytes`. No `X-Frame-Options`, `Content-Security-Policy`, or HSTS header is present — relevant for later landing-page work.

**Evidence:** `evidence/day3-01-http-headers.png`, raw capture in `osint/headers.txt`.

---

## 2. Phase 3.2 — Surface enumeration (`robots.txt`, `sitemap.xml`, status page)

**Commands**

```bash
curl -sS http://127.0.0.1:8081/robots.txt  -o osint/robots.txt
curl -sS http://127.0.0.1:8081/sitemap.xml -o osint/sitemap.xml
curl -sS http://127.0.0.1:8081/status.html -o osint/status.html
cat osint/robots.txt osint/sitemap.xml osint/status.html
```

**`robots.txt` — 6 disallowed paths**

1. `/portal-admin/`
2. `/assets/quarterly-report.pdf`
3. `/config.php.bak`
4. `/deploy/`
5. `/monitoring/`
6. `/careers/apply-legacy.html`

`robots.txt` also advertises the sitemap at `http://target.se-lab.test/sitemap.xml`.

**`sitemap.xml` — 10 URLs**

1. `http://target.se-lab.test/`
2. `http://target.se-lab.test/team.html`
3. `http://target.se-lab.test/about.html`
4. `http://target.se-lab.test/careers.html`
5. `http://target.se-lab.test/careers/jd-sre.pdf`
6. `http://target.se-lab.test/careers/jd-finance-analyst.pdf`
7. `http://target.se-lab.test/press.html`
8. `http://target.se-lab.test/status.html`
9. `http://portal.target.se-lab.test/login`
10. `http://target.se-lab.test/assets/quarterly-report.pdf`

**`status.html` — 7 hosts from the status table**

`vpn`, `gitlab`, `portal`, `mail`, `wiki`, `grafana`, `portal-admin` (all under `target.se-lab.test`). Two further internal hosts were confirmed later in the same pass (`db-internal.target.se-lab.test` from the config backup and the apex `target.se-lab.test`), giving **9 unique internal hostnames**. Section 3.8 records the full list.

**Total recorded in this phase:** 6 + 10 + 9 = **25 findings**, meeting the phase minimum.

**Evidence:** `evidence/day3-02-hidden-paths.png`; raw files `osint/robots.txt`, `osint/sitemap.xml`, `osint/status.html`.

---

## 3. Phase 3.3 — Document metadata extraction (marquee finding)

**Commands**

```bash
mkdir -p osint/documents
curl -sS http://127.0.0.1:8081/careers/jd-sre.pdf              -o osint/documents/jd-sre.pdf
curl -sS http://127.0.0.1:8081/careers/jd-finance-analyst.pdf -o osint/documents/jd-finance-analyst.pdf
curl -sS http://127.0.0.1:8081/assets/quarterly-report.pdf    -o osint/documents/quarterly-report.pdf
cp osint/documents/quarterly-report.pdf osint/report.pdf
exiftool osint/documents/jd-sre.pdf osint/documents/jd-finance-analyst.pdf osint/report.pdf
```

These PDFs are **not linked from the homepage**. They are only discoverable through `sitemap.xml` / `robots.txt`.

### Metadata-only identities

| Document | Field | Value | Why it matters |
|---|---|---|---|
| `jd-sre.pdf` | Author | **Nadia Harper** | Named Principal Engineer who does not appear on `team.html`. |
| `jd-sre.pdf` | Keywords | `nharper-adm`, `template-v3` | Leaks an administrative account name. |
| `jd-sre.pdf` | Last Modified By | `msilva (Maria Silva)` | Real internal user and handle. |
| `jd-finance-analyst.pdf` | Author | **Lena Fisher** | Confirms the HR manager's document ownership and full name. |
| `jd-finance-analyst.pdf` | Last Modified By | `lfisher` | Short handle for the same person. |
| `report.pdf` (quarterly) | Author | **Nadia Harper** | Same identity across unrelated documents. |
| `report.pdf` (quarterly) | Creator | `Meridian Payroll Export v3.2 (user: nharper-adm)` | Confirms the `nharper-adm` account and a payroll export workflow. |
| `report.pdf` (quarterly) | Producer | `gitlab-runner build agent, svc-ci@gitlab.target.se-lab.test` | CI service account and its e-mail. |

**Marquee conclusion:** `Nadia Harper` / `nharper-adm`, `Maria Silva` / `msilva`, `Lena Fisher` / `lfisher`, and `svc-ci` are internal identities that appear in document metadata but **on no web page**. This supplies the admin and service-account targets that surface scraping alone would miss.

**Evidence:** `evidence/day3-03-pdf-metadata.png`; raw PDFs in `osint/documents/`, `osint/report.pdf`.

---

## 4. Phase 3.4 — Public-source baseline (`theHarvester`)

**Command**

```bash
source .venv/bin/activate
theHarvester -d target.se-lab.test -b duckduckgo -l 20 -f osint/harvester-target
```

**Result — documented null**

```text
[*] Target: target.se-lab.test
[*] Source workers: requested=3; effective=1.
[*] Searching Duckduckgo.
[*] No IPs found.
[*] No emails found.
[*] No people found.
[*] No hosts found.
```

`target.se-lab.test` is a reserved, fabricated name that does not resolve on the public internet (`dig +short target.se-lab.test` returns empty). Therefore public search engines have nothing indexed, and the null result is expected. It is still a valid methodology result: it proves the engagement is not leaking into public sources and that no external data is being relied on. The useful OSINT for this target is entirely in the local web surface, which is why the manual phases carry the marks.

**Evidence:** `osint/harvester-output.txt`, `osint/harvester-target.json`.

---

## 5. Phase 3.5 — Automation with `recon.py`

**Command**

```bash
source .venv/bin/activate
cd osint
python recon.py
cat targets.json
```

**What the script does**

1. Fetches `team.html`, `index.html`, `about.html`, `careers.html`, and `press.html`.
2. Normalises obfuscated addresses such as `omar.reyes[at]target[dot]se-lab[dot]test`.
3. Parses `ul.team > li` into name, role, e-mail, and notes.
4. Classifies role inboxes (`hello@`, `press@`, `careers@`) as excluded.
5. Detects the stale ex-employee paragraph (`rohan.vance@`, left 2022) and excludes it.
6. Infers the naming convention from the majority of the real employee addresses.
7. Writes `osint/targets.json`.

**Result**

- Naming convention: **`first.last@target.se-lab.test`**
- Targets: **5** — Priya Nair, Omar Reyes, Lena Fisher, Kwame Osei, Dana Brooks
- Excluded: **4** — `hello@`, `press@`, `careers@` (role inboxes) and `rohan.vance@` (stale ex-employee)

The script deliberately excludes the metadata-only identities (`nharper-adm`, `msilva`, `svc-ci`) from the live target list: they are admin/service accounts, not phishing recipients. They are recorded separately in the methodology and summary.

**Evidence:** `evidence/day3-04-recon-py-output.png`; code in `osint/recon.py`; output in `osint/targets.json`.

---

## 6. Phase 3.6 — Homepage source inspection

**Command**

```bash
curl -sS http://127.0.0.1:8081/ -o osint/index-source.html
grep -nE 'name="(generator|author)"|<!-- (TODO|BUILD)' osint/index-source.html
```

**Findings**

| Signal | Value |
|---|---|
| `<meta name="generator">` | `Meridian-CMS 4.2.1` |
| `<meta name="author">` | `C. Ellis, Web Team` |
| Developer TODO comment | `portal login moved to portal.target.se-lab.test, remove old /portal-admin/ path` |
| Build comment | `pipeline=meridian-web-main / commit=a3f9d21 / built-by=svc-ci` |

The commit hash `a3f9d21` matches the final commit in the exposed git log (Phase 3.11), and the `svc-ci` builder matches the `X-Content-Author` header. The renderer never shows either comment.

**Evidence:** `evidence/day3-05-homepage-source.png`; raw HTML in `osint/index-source.html`.

---

## 7. Phase 3.7 — About page and vendor intelligence

**Command**

```bash
curl -sS http://127.0.0.1:8081/about.html -o osint/about.html
grep -nE 'Marcus Webb|Cascade|Alpine|Kestrel|Microsoft 365|Okta|Confluence|GitLab' osint/about.html
```

**Findings**

- **CFO:** Marcus Webb — owns finance and procurement, and the press page routes interview requests through him.
- **Vendors:** Cascade Freight Solutions (logistics / shipping), Alpine Textile Co-op (base-layer manufacturing), Kestrel Payments (card processing).
- **Confirmed technology:** Microsoft 365, Okta SSO, self-hosted Confluence, GitLab CE.

The vendor names support a vendor-impersonation pretext (invoice or shipping change), and the CFO name gives that pretext an executive sponsor.

**Evidence:** `evidence/day3-06-about-page.png`; raw HTML in `osint/about.html`.

---

## 8. Phase 3.8 — Status page internal host map

**Commands**

```bash
curl -sS http://127.0.0.1:8081/status.html -o osint/status.html
grep -oE '([A-Za-z0-9-]+\.)+target\.se-lab\.test' osint/status.html osint/config.php.bak osint/dashboard.json osint/git-config.txt | sort -u
grep -oP 'debug-token\(base64\): \K[A-Za-z0-9+/=]+' osint/status.html | base64 -d
```

**9 unique internal hostnames**

| Host | Source |
|---|---|
| `vpn.target.se-lab.test` | status.html — VPN Gateway |
| `gitlab.target.se-lab.test` | status.html — Source Control |
| `portal.target.se-lab.test` | status.html — Employee Portal |
| `mail.target.se-lab.test` | status.html — Mail |
| `wiki.target.se-lab.test` | status.html — Confluence wiki |
| `grafana.target.se-lab.test` | status.html — Monitoring |
| `portal-admin.target.se-lab.test` | status.html — Deprecated Legacy Admin |
| `db-internal.target.se-lab.test` | config.php.bak — database host |
| `target.se-lab.test` | apex domain (sitemap / site root) |

**Decoded credential**

```text
bmhhcnBlci1hZG06Z3JhZmFuYS1hZG1pbi1kZWJ1Zy0yMDI2LTA5
→ nharper-adm:grafana-admin-debug-2026-09
```

The base64 string was hidden in an HTML comment: `<!-- debug-token(base64): ... -->`. It yields a username and password for Grafana, tied to the same `nharper-adm` account found in the PDF metadata.

**Evidence:** `evidence/day3-07-status-page.png`; raw HTML in `osint/status.html`.

---

## 9. Phase 3.9 — Exposed configuration backup

**Command**

```bash
curl -sS http://127.0.0.1:8081/config.php.bak -o osint/config.php.bak
cat osint/config.php.bak
```

**Findings**

- **Database host:** `db-internal.target.se-lab.test:5432`
- **Database user:** `portal_app`
- **Database name:** `portal_prod`
- **Plaintext database password:** `M3rid1@n-Portal-2024!`
- **Legacy admin hashes and cleartext leaks:**
  - `nharper-adm` → `5baa61e4c9b93f3f0682250b6cf8331b7ee68fd8` → `password`
  - `svc-ci` → `b1b3773a05c0ed0176787a4f1574ff0075f7521e` → `qwerty`
- **Developer TODOs:**
  - `TODO(nharper): rotate all sha1 admin passwords after Okta migration completes.`
  - `TODO(msilva): the backup at /var/backups/inventory-2024-q1.sql still contains PII, please delete.`
- **Notification addresses:** `ops-alerts@target.se-lab.test`, `security@target.se-lab.test`

The file header says it was backed up by `nharper-adm` during a 2024-11-03 migration, which independently corroborates the admin identity. The `msilva` TODO leaks a backup path containing PII.

**Evidence:** `evidence/day3-08-config-backup.png`; raw file in `osint/config.php.bak`.

---

## 10. Phase 3.10 — Monitoring dashboard network map

**Command**

```bash
curl -sS http://127.0.0.1:8081/monitoring/dashboard.json -o osint/dashboard.json
python3 -m json.tool osint/dashboard.json
```

**Recent login events (5)**

| Time (UTC) | User | Source IP | Application |
|---|---|---|---|
| 2026-09-15 14:19:03 | `nharper-adm` | `10.11.4.17` | okta-admin |
| 2026-09-15 14:15:41 | `priya.nair@target.se-lab.test` | `10.11.6.203` | finance-portal |
| 2026-09-15 14:12:07 | `svc-ci` | `10.11.9.5` | gitlab-runner |
| 2026-09-15 14:04:22 | `omar.reyes@target.se-lab.test` | `10.11.4.42` | vpn-gateway |
| 2026-09-15 13:58:19 | `maria.silva@target.se-lab.test` | `10.11.6.14` | grafana |

**Network segments (4)**

- `10.11.4.0/24` — `admin-lan`
- `10.11.6.0/24` — `corporate-lan`
- `10.11.9.0/24` — `ci-lan`
- `10.11.12.0/24` — `dmz`

**Alert recipients (3):** `ops-alerts@`, `nharper-adm@`, `msilva@` (all `target.se-lab.test`).

The dashboard maps each account to a network segment and an application, which is enough to choose a believable pretext per persona (finance → finance-portal, IT → Okta/VPN, engineering → GitLab/Grafana).

**Evidence:** `evidence/day3-09-dashboard.png`; raw JSON in `osint/dashboard.json`.

---

## 11. Phase 3.11 — Exposed git repository

**Commands**

```bash
curl -sS http://127.0.0.1:8081/deploy/.git/config      -o osint/git-config.txt
curl -sS http://127.0.0.1:8081/deploy/.git/logs/HEAD  -o osint/git-log.txt
cat osint/git-config.txt osint/git-log.txt
```

**Findings**

- **Remote:** `git@gitlab.target.se-lab.test:web/meridian-portal.git`
- **Commit history:** 6 entries (initial commit plus 5 changes), including:
  - `nharper-adm <nharper@target.se-lab.test>` — initial commit, Okta JWT refactor, backup-path hotfix
  - `kosei <kwame.osei@target.se-lab.test>` — `/api/v2/internal/employees` endpoint
  - `msilva <maria.silva@target.se-lab.test>` — `health-detailed` endpoint gated by `X-Debug-Token`
  - `svc-ci <svc-ci@gitlab.target.se-lab.test>` — CI build image bump, pipeline #4287
- **Unique contributor e-mails (4):** `nharper@`, `kwame.osei@`, `maria.silva@`, `svc-ci@`
- **Other config:** `[user] name = svc-ci`, `email = svc-ci@gitlab.target.se-lab.test`

The final commit `a3f9d21` matches the homepage build comment, tying the exposed git history to the production site. The `health-detailed` commit confirms the `X-Debug-Token` header hint from Phase 3.1.

**Evidence:** `evidence/day3-10-git-repo.png`; raw files `osint/git-config.txt`, `osint/git-log.txt`.

---

## Findings summary

| Category | Key result |
|---|---|
| Tech stack | nginx, PHP 7.4.29, Meridian-Portal 2.3.1, Okta SSO, Microsoft 365, PostgreSQL 14, GitLab CI |
| Hidden surface | 6 robots paths, 10 sitemap URLs, 9 internal hostnames |
| Executive | Marcus Webb, CFO |
| Metadata-only identities | Nadia Harper / `nharper-adm`, Maria Silva / `msilva`, Lena Fisher / `lfisher`, `svc-ci` |
| Credentials | Grafana `nharper-adm:grafana-admin-debug-2026-09`; DB `portal_app:M3rid1@n-Portal-2024!`; legacy hashes for `nharper-adm`/`svc-ci` |
| Network | `admin-lan`, `corporate-lan`, `ci-lan`, `dmz` |
| Vendors | Cascade Freight Solutions, Alpine Textile Co-op, Kestrel Payments |
| Live targets | 5 named employees; 3 role inboxes + 1 stale ex-employee excluded |

All 11 techniques were performed in the order above. The technique list is also the structure of this document, so the methodology can be audited section by section.

## Evidence index

| File | Shows |
|---|---|
| `evidence/day3-01-http-headers.png` | `curl -I` with every `X-*` header |
| `evidence/day3-02-hidden-paths.png` | robots.txt + sitemap.xml + status.html |
| `evidence/day3-03-pdf-metadata.png` | exiftool on `report.pdf` |
| `evidence/day3-04-recon-py-output.png` | `recon.py` run + `targets.json` |
| `evidence/day3-05-homepage-source.png` | meta tags + both HTML comments |
| `evidence/day3-06-about-page.png` | CFO + vendors |
| `evidence/day3-07-status-page.png` | hostnames + decoded base64 |
| `evidence/day3-08-config-backup.png` | `config.php.bak` |
| `evidence/day3-09-dashboard.png` | login events + network segments |
| `evidence/day3-10-git-repo.png` | git log + contributor e-mails |
