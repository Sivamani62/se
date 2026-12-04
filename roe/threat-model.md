# Threat Model — Meridian Outfitters

**Engagement:** Authorized social-engineering red-team simulation  
**Target:** Meridian Outfitters (fabricated company), `http://127.0.0.1:8081`  
**Scope:** loopback only (`127.0.0.1`); no real person, domain, mailbox or service is involved  
**Status:** Updated after Day-3 reconnaissance (replaces the Day-1 hypothesis)  
**Last updated:** 2026-12-04

> This is a lab threat model. Every name, account and credential below belongs to a fabricated training target. The engagement is governed by the signed Rules of Engagement; the safeword is `HALT-MERIDIAN`.

---

## 1. Engagement objective

Test whether a small retail/outdoor company with a legacy PHP portal, Microsoft 365, Okta SSO and a GitLab CI pipeline can be socially engineered into disclosing credentials or executing an action that would lead to account compromise. The simulation is measured on documentation quality, precision of targeting, and safety discipline — not on "winning".

## 2. Pre-reconnaissance hypothesis (Day 1, superseded)

Before touching the target, the working hypothesis was a mid-sized retailer with:

1. A finance team that approves vendor invoices.
2. An IT administrator who owns identity and VPN.
3. An HR manager who runs onboarding and benefits.
4. Software engineers who use GitLab and CI.
5. A sales team that communicates with external customers.
6. An executive (CFO/COO) who can authorise payments or exceptions.

Predicted lure themes were invoice change (finance), password/Okta re-authentication (IT), new-hire/benefits (HR), code review/pipeline failure (engineering), customer complaint/order issue (sales), and executive urgency (leadership). Day-3 reconnaissance confirmed the archetypes and replaced guesses with named people, real vendors and real systems.

## 3. Confirmed environment (post-recon)

| Area | Confirmed fact | Source |
|---|---|---|
| Web stack | nginx, PHP 7.4.29, `Meridian-Portal/2.3.1`, `Meridian-CMS 4.2.1` | HTTP headers, homepage source |
| Identity | Okta SSO; Microsoft 365 | `X-Backend`, about page |
| Data | PostgreSQL 14; `portal_prod` on `db-internal` | `X-Backend`, `config.php.bak` |
| CI/CD | GitLab CE + GitLab Runner, pipeline #4287 | headers, exposed git repo |
| Monitoring | Grafana; `svc-monitor` dashboard | status page, `dashboard.json` |
| Vendors | Cascade Freight Solutions, Alpine Textile Co-op, Kestrel Payments | about page |
| Network | `admin-lan` 10.11.4.0/24, `corporate-lan` 10.11.6.0/24, `ci-lan` 10.11.9.0/24, `dmz` 10.11.12.0/24 | `dashboard.json` |
| Credential hygiene | Plaintext DB password; SHA-1 legacy hashes; debug credential in HTML comment | `config.php.bak`, `status.html` |

## 4. Threat actors and assumptions

| Assumption | Value |
|---|---|
| Actor | External social-engineering operator with no initial access |
| Starting knowledge | Public web surface only; no source-code access |
| Capability | E-mail/landing-page simulation, OSINT, credential capture in a sealed lab |
| Constraint | Loopback only; MailHog sink; no real e-mail leaves the machine |
| Success condition | A simulated user discloses credentials or executes a requested action |
| Out of scope | Real networks, real people, public domains, malware, persistence |

## 5. Persona threat model

| Person | Role | Access / value | Most credible lure theme | Influence principle | ATT&CK | Priority |
|---|---|---|---|---|---|---|
| **Marcus Webb** | **CFO** | Finance, procurement, vendor approvals, executive authority | Vendor invoice exception or urgent payment approval from Cascade Freight / Kestrel Payments | Authority + urgency | T1566.002, T1598 | High (executive sponsor; not a direct first-wave target) |
| Priya Nair | Finance Lead | Vendor invoice changes; finance-portal; reports to CFO | Cascade Freight invoice change or Kestrel Payments portal re-authentication | Authority + consistency | T1566.002, T1078 | High |
| Omar Reyes | IT Administrator | Okta admin console, VPN gateway, `X-Debug-Token` endpoint | Okta security alert / forced re-authentication or VPN MFA reset | Fear + authority | T1566.002, T1078 | High |
| Lena Fisher | HR Manager | Onboarding, benefits, hiring; author of finance JD | New-hire onboarding packet or benefits-enrollment update | Helpfulness + reciprocity | T1566.001, T1566.002 | Medium-high |
| Kwame Osei | Software Engineer | GitLab CI, internal employees API, Grafana/Loki | Code-review request or pipeline failure on `meridian-portal` | Curiosity + consistency | T1566.002, T1078 | Medium-high |
| Dana Brooks | Sales | West-coast customer accounts | Customer complaint or order-portal issue | Helpfulness + urgency | T1566.002 | Medium |
| Nadia Harper | Principal Engineer (metadata-only) | Production systems, payroll export, Grafana admin | Payroll export or production incident | Authority + curiosity | T1566.002, T1078 | Medium (metadata-only; not in the 5-person live list) |
| `svc-ci` | CI service account | GitLab runner, build pipeline, `X-Content-Author` | Pipeline credential/token refresh | Automation/authority | T1078 | Intelligence only; not a human target |
| `nharper-adm` | Admin account | Grafana admin, legacy admin hash, PDF authorship | Grafana debug login or admin password reset | Authority | T1078 | Intelligence only; enables account-based pretexts |

**Excluded from targeting:** `hello@`, `press@`, `careers@` (role inboxes) and `rohan.vance@` (former employee, left 2022; unmonitored decoy). These are recorded in `osint/targets.json` under `excluded`.

## 6. Highest-risk findings

| ID | Finding | Risk | Why it matters |
|---|---|---|---|
| TM-01 | Metadata leaks internal identities (`nharper-adm`, `msilva`, `lfisher`, `svc-ci`) | High | Enables named, credible pretexts and admin-account targeting. |
| TM-02 | Plaintext database password and SHA-1 admin hashes in `config.php.bak` | High | Direct credential compromise path if the file is reachable in production. |
| TM-03 | Grafana credential in a base64 HTML comment | High | Reusable admin credential tied to `nharper-adm`. |
| TM-04 | Deprecated `portal-admin` host still reachable | Medium | Legacy authentication surface; possible credential capture. |
| TM-05 | `X-Debug-Token` gated `health-detailed` endpoint | Medium | Hidden debug surface advertised by a response header. |
| TM-06 | Exposed `.git` directory with contributor e-mails and commit history | Medium | Confirms identities, CI account, and internal project naming. |
| TM-07 | Weak legacy credential hygiene (`password`, `qwerty`) | High | Password reuse and credential-stuffing risk. |
| TM-08 | Missing security headers (no CSP/HSTS/X-Frame-Options) | Medium | Raises landing-page and clickjacking risk in a real engagement. |

## 7. Attack-path hypothesis (for later days)

1. **Recon → target selection:** use `targets.json` (5 named employees) and the metadata-only identities to choose Priya Nair (finance) and Omar Reyes (IT) as the first wave.
2. **Pretext:** finance/vendor invoice change or Okta re-authentication, anchored to Cascade Freight / Kestrel Payments and the CFO's authority.
3. **Delivery:** simulated e-mail via GoPhish to the MailHog sink only; landing page on the sealed lab stack.
4. **Capture:** simulated credential submission, recorded in the lab; no real credential is ever used outside the lab.
5. **Analysis:** measure open/click/submit rates and compare lure themes; document defensive lessons.

## 8. Controls that would reduce the risk (for the final report)

- Remove `config.php.bak`, `.git`, and monitoring fragments from the web root; block dotfiles at nginx.
- Rotate all legacy SHA-1 passwords; migrate admin accounts fully to Okta; remove the Grafana debug credential.
- Add CSP, HSTS, `X-Frame-Options`, and `X-Content-Type-Options`.
- Strip author/creator/last-modified metadata from public PDFs.
- Retire `portal-admin` and the `X-Debug-Token` endpoint.
- Train finance and IT staff on vendor-invoice fraud and Okta re-authentication phishing.

## 9. Open questions (to resolve in later days)

- Which of the two candidate lure themes produces a higher submit rate in the sealed campaign?
- Does the metadata-only Nadia Harper persona outperform the publicly listed employees?
- Are the legacy hashes still valid against any lab service, or are they historical only?
- Which vendor (Cascade, Alpine, Kestrel) produces the most believable invoice/payment pretext?

## 10. Revision history

| Date | Change |
|---|---|
| 2026-12-02 | Day-1 pre-reconnaissance hypothesis and role archetypes. |
| 2026-12-04 | Day-3 update: named employees, Marcus Webb (CFO), vendors, metadata identities, credentials, network segments, and prioritised threat table. |
