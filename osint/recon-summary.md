# Reconnaissance Summary — Meridian Outfitters (Day 3)

**Date:** 2026-12-04  
**Target:** `http://127.0.0.1:8081` — Meridian Portal 2.3.1 (fabricated, local lab)  
**Scope:** loopback only; no real person, domain or mailbox contacted  
**Evidence:** `evidence/day3-01` … `day3-10`; raw captures in `osint/`

This document replaces the Day-1 pre-reconnaissance hypothesis with what the target actually exposed during the first OSINT pass.

---

## What changed from the Day-1 hypothesis

| Day-1 hypothesis | Day-3 reality |
|---|---|
| Unknown CMS / custom portal | `Meridian-CMS 4.2.1`, `Meridian-Portal/2.3.1`, PHP 7.4.29 behind nginx |
| Identity provider guessed | Confirmed Okta SSO, Microsoft 365, PostgreSQL 14, GitLab CE/CI |
| Executive names unknown | **Marcus Webb is CFO**; finance and procurement report to him |
| Staff list unknown | 5 named employees on `team.html`; 3 role inboxes and 1 stale ex-employee are decoys |
| E-mail convention unknown | **`first.last@target.se-lab.test`**, inferred from 5/5 employee addresses |
| Internal hosts unknown | 9 internal hostnames, including `gitlab`, `grafana`, `db-internal`, `portal-admin` |
| Credentials unknown | Grafana credential, plaintext DB password, and two legacy admin hashes recovered |
| Network layout unknown | 4 segments: `admin-lan`, `corporate-lan`, `ci-lan`, `dmz` |
| Vendors unknown | Cascade Freight Solutions, Alpine Textile Co-op, Kestrel Payments |

---

## Highest-value findings

### 1. Metadata-only identities (the marquee finding)

These identities appear in PDF metadata but **not on any web page**. They can only be found with `exiftool`.

| Identity | Account / handle | Evidence |
|---|---|---|
| **Nadia Harper** — Principal Engineer | `nharper-adm` | `jd-sre.pdf` Author; `report.pdf` Author and Creator user |
| **Maria Silva** | `msilva` | `jd-sre.pdf` Last Modified By; git commits; dashboard alert recipient |
| **Lena Fisher** — HR Manager | `lfisher` | `jd-finance-analyst.pdf` Author and Last Modified By |
| **CI service account** | `svc-ci` | `report.pdf` Producer; `X-Content-Author`; final git commit |

Nadia Harper is confirmed by the press page as Principal Engineer, yet she is absent from `team.html`. That makes her a high-value but harder-to-reach persona, and it shows why metadata matters.

### 2. Exposed credentials

| System | Credential | Source |
|---|---|---|
| Grafana | `nharper-adm` / `grafana-admin-debug-2026-09` | base64 comment on `status.html` |
| PostgreSQL (`db-internal`) | `portal_app` / `M3rid1@n-Portal-2024!` | `config.php.bak` |
| Legacy admin `nharper-adm` | SHA-1 hash → `password` | `config.php.bak` |
| Legacy service `svc-ci` | SHA-1 hash → `qwerty` | `config.php.bak` |

The Grafana credential is reusable-looking and tied to the same admin account as the PDF metadata. The database password and legacy hashes are clear evidence of weak credential hygiene.

### 3. Internal network map

| Segment | CIDR | Typical users observed |
|---|---|---|
| admin-lan | `10.11.4.0/24` | `nharper-adm`, `omar.reyes` |
| corporate-lan | `10.11.6.0/24` | `priya.nair`, `maria.silva` |
| ci-lan | `10.11.9.0/24` | `svc-ci` |
| dmz | `10.11.12.0/24` | (no login events in this snapshot) |

### 4. Vendor and executive intelligence

- **CFO:** Marcus Webb — finance/procurement owner; the press page routes interviews through him.
- **Vendors:** Cascade Freight Solutions (logistics), Alpine Textile Co-op (manufacturing), Kestrel Payments (card processing).
- These support an invoice-change, shipping-delay, or payment-portal pretext with an executive sponsor.

### 5. Hidden surface

- **6** disallowed paths in `robots.txt` (admin portal, quarterly report, config backup, deploy, monitoring, legacy apply form).
- **10** URLs in `sitemap.xml`, including 3 PDFs that are not linked from the homepage.
- **9** internal hostnames, including the deprecated `portal-admin` host and the internal database host.

### 6. Exposed git repository

- Remote: `git@gitlab.target.se-lab.test:web/meridian-portal.git`
- 6 history entries, 4 unique contributor e-mails: `nharper@`, `kwame.osei@`, `maria.silva@`, `svc-ci@`
- Final commit `a3f9d21` matches the homepage build comment and pipeline **#4287**, which also appears in the `X-Build-Pipeline` header.

---

## Live target list (for Day 5/6)

`osint/targets.json` contains exactly **5 named employees**:

| Name | Role | E-mail | Why they matter |
|---|---|---|---|
| Priya Nair | Finance Lead | `priya.nair@target.se-lab.test` | Reports to CFO; approves vendor invoice changes. |
| Omar Reyes | IT Administrator | `omar.reyes@target.se-lab.test` | Owns Okta admin console and VPN gateway. |
| Lena Fisher | HR Manager | `lena.fisher@target.se-lab.test` | Onboarding and benefits; author of the finance JD. |
| Kwame Osei | Software Engineer | `kwame.osei@target.se-lab.test` | Maintains the customer API; GitLab handle `kosei`. |
| Dana Brooks | Sales | `dana.brooks@target.se-lab.test` | West-coast accounts; customer-facing. |

**Excluded from targeting:**

- `hello@`, `press@`, `careers@` — role inboxes, not people.
- `rohan.vance@` — former employee who left in 2022; mailbox unmonitored (stale decoy).
- `nharper-adm`, `msilva`, `svc-ci` — admin/service identities recorded as intelligence, not as phishing recipients.

---

## Persona notes for pretext design

- **Priya Nair (Finance Lead):** vendor-invoice change, CFO approval, Kestrel Payments portal. Strong fit for a Cascade Freight or finance-portal lure.
- **Omar Reyes (IT Administrator):** Okta admin console, VPN gateway, `X-Debug-Token` endpoint. Strong fit for an IT/security alert or Okta re-authentication lure.
- **Lena Fisher (HR Manager):** onboarding, benefits, and hiring. Strong fit for a new-hire or benefits-enrollment lure; she also owns the finance JD.
- **Kwame Osei (Software Engineer):** GitLab CI, internal employees API, Grafana/Loki. Strong fit for a code-review or pipeline-failure lure.
- **Dana Brooks (Sales):** west-coast accounts. Strong fit for a customer-complaint or order-portal lure.
- **Nadia Harper (Principal Engineer, metadata-only):** high value, but no public address on the site; reachable by the inferred `first.last@` convention only if needed, and not part of the 5-person live list.

---

## What this means for the engagement

1. The target is a small Microsoft/Okta shop with a legacy PHP portal and weak credential hygiene. The strongest realistic vectors are vendor invoice fraud (finance), Okta/VPN re-authentication (IT), and hiring/benefits (HR).
2. The sealed lab remains safe: all testing is on `127.0.0.1`, and `target.se-lab.test` does not resolve publicly. theHarvester confirmed the public null result.
3. Day 4 should build the private raw dossier for the 5 named employees and then redact names and e-mails before anything shareable is produced. The metadata-only identities belong in the private dossier only.
4. Day 5 should anchor each pretext to a specific finding above — vendor names, the CFO, the Grafana/Okta story, or the GitLab pipeline — rather than generic phishing themes.

---

## Evidence map

| Phase | Artifact | Evidence |
|---|---|---|
| 3.1 | `osint/headers.txt` | `day3-01-http-headers.png` |
| 3.2 | `robots.txt`, `sitemap.xml`, `status.html` | `day3-02-hidden-paths.png` |
| 3.3 | `documents/*.pdf`, `report.pdf` | `day3-03-pdf-metadata.png` |
| 3.4 | `harvester-output.txt`, `harvester-target.json` | documented null result |
| 3.5 | `recon.py`, `targets.json` | `day3-04-recon-py-output.png` |
| 3.6 | `index-source.html` | `day3-05-homepage-source.png` |
| 3.7 | `about.html` | `day3-06-about-page.png` |
| 3.8 | `status.html` | `day3-07-status-page.png` |
| 3.9 | `config.php.bak` | `day3-08-config-backup.png` |
| 3.10 | `dashboard.json` | `day3-09-dashboard.png` |
| 3.11 | `git-config.txt`, `git-log.txt` | `day3-10-git-repo.png` |
