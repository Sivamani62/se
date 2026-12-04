#!/usr/bin/env bash
# Day 3 acceptance check — proves every required deliverable before close-out.
# Works from either ~/se-engagement or /mnt/c/social_engg_project_STUDENT.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1

pass=0; fail=0
ok(){ echo "  [PASS] $*"; pass=$((pass+1)); }
no(){ echo "  [FAIL] $*"; fail=$((fail+1)); }

PY=""
for cand in "$ROOT/.venv/bin/python" "$HOME/se-engagement/.venv/bin/python"; do
  if [ -x "$cand" ]; then PY="$cand"; break; fi
done
[ -n "$PY" ] || PY="$(command -v python3)"

echo "== Day 3 OSINT + automation validation =="
echo "root: $ROOT"
echo

echo "-- Target reachability and headers --"
code=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8081/ 2>/dev/null || true)
[ "$code" = "200" ] && ok "target returns HTTP 200" || no "target returned $code"
headers=$(curl -sSI http://127.0.0.1:8081/ 2>/dev/null || true)
printf '%s\n' "$headers" | grep -qi '^X-App: Meridian-Portal/2.3.1' \
  && ok "X-App: Meridian-Portal/2.3.1 present" || no "X-App header missing"
custom=$(printf '%s\n' "$headers" | grep -cE '^(X-[A-Za-z-]+|Vary):')
[ "$custom" -ge 7 ] && ok "7 custom header signals present ($custom)" || no "only $custom custom headers"

echo "-- Surface enumeration --"
[ -s osint/robots.txt ] && ok "osint/robots.txt saved" || no "osint/robots.txt missing"
disallow=$(grep -c '^Disallow:' osint/robots.txt 2>/dev/null || echo 0)
[ "$disallow" -eq 6 ] && ok "6 disallowed paths in robots.txt" || no "robots.txt has $disallow disallowed paths"
[ -s osint/sitemap.xml ] && ok "osint/sitemap.xml saved" || no "osint/sitemap.xml missing"
locs=$(grep -c '<loc>' osint/sitemap.xml 2>/dev/null || echo 0)
[ "$locs" -eq 10 ] && ok "10 URLs in sitemap.xml" || no "sitemap.xml has $locs URLs"
hosts=$(grep -ohE '([A-Za-z0-9-]+\.)*target\.se-lab\.test' \
  osint/status.html osint/config.php.bak osint/dashboard.json osint/git-config.txt osint/sitemap.xml 2>/dev/null \
  | sort -u | wc -l)
[ "$hosts" -ge 9 ] && ok "$hosts unique internal hostnames recorded" || no "only $hosts internal hostnames"

echo "-- Document metadata --"
for f in osint/report.pdf osint/documents/jd-sre.pdf osint/documents/jd-finance-analyst.pdf osint/documents/quarterly-report.pdf; do
  [ -s "$f" ] && ok "$f saved" || no "$f missing"
done
report_meta=$(exiftool osint/report.pdf 2>/dev/null || true)
printf '%s\n' "$report_meta" | grep -q '^Author.*Nadia Harper' && ok "report.pdf Author = Nadia Harper" || no "report.pdf Author missing"
printf '%s\n' "$report_meta" | grep -q 'user: nharper-adm' && ok "report.pdf Creator leaks nharper-adm" || no "report.pdf Creator missing"
printf '%s\n' "$report_meta" | grep -q 'svc-ci@gitlab.target.se-lab.test' && ok "report.pdf Producer leaks svc-ci" || no "report.pdf Producer missing"
exiftool osint/documents/jd-sre.pdf 2>/dev/null | grep -q 'Last Modified By.*msilva' && ok "jd-sre.pdf Last Modified By = msilva" || no "jd-sre.pdf metadata missing"
exiftool osint/documents/jd-finance-analyst.pdf 2>/dev/null | grep -q 'Last Modified By.*lfisher' && ok "jd-finance-analyst.pdf Last Modified By = lfisher" || no "jd-finance metadata missing"

echo "-- theHarvester null result --"
[ -s osint/harvester-output.txt ] && ok "osint/harvester-output.txt saved" || no "harvester output missing"
grep -q 'No emails found' osint/harvester-output.txt 2>/dev/null && ok "theHarvester documented null result" || no "theHarvester null result not documented"

echo "-- Automation (recon.py) --"
[ -s osint/recon.py ] && ok "osint/recon.py exists" || no "osint/recon.py missing"
if [ -n "$PY" ]; then
  ( cd osint && "$PY" recon.py >/tmp/day3-recon-rerun.log 2>&1 )
  [ $? -eq 0 ] && ok "recon.py re-runs cleanly" || no "recon.py failed (see /tmp/day3-recon-rerun.log)"
else
  no "no Python interpreter available to re-run recon.py"
fi
"$PY" - <<'PYEOF'
import json, sys
d = json.load(open("osint/targets.json"))
assert d["naming_convention"] == "first.last@target.se-lab.test", d["naming_convention"]
assert len(d["targets"]) == 5, len(d["targets"])
assert len(d["excluded"]) >= 4, len(d["excluded"])
ex = {e["email"] for e in d["excluded"]}
for address in ("hello@target.se-lab.test", "press@target.se-lab.test",
                "careers@target.se-lab.test", "rohan.vance@target.se-lab.test"):
    assert address in ex, address
print("ok")
PYEOF
[ $? -eq 0 ] && ok "targets.json: convention, 5 targets, decoys excluded" || no "targets.json failed structural checks"

echo "-- Homepage source (3.6) --"
grep -q 'Meridian-CMS 4.2.1' osint/index-source.html && ok "meta generator Meridian-CMS 4.2.1" || no "generator tag missing"
grep -q 'C. Ellis' osint/index-source.html && ok "meta author C. Ellis" || no "author meta missing"
grep -q 'commit=a3f9d21' osint/index-source.html && ok "HTML comment commit a3f9d21" || no "commit comment missing"
grep -q 'built-by=svc-ci' osint/index-source.html && ok "HTML comment built-by=svc-ci" || no "builder comment missing"

echo "-- About page (3.7) --"
grep -q 'Marcus Webb' osint/about.html && ok "Marcus Webb (CFO) identified" || no "Marcus Webb missing"
vendors=$(grep -oE 'Cascade Freight Solutions|Alpine Textile Co-op|Kestrel Payments' osint/about.html | sort -u | wc -l)
[ "$vendors" -ge 2 ] && ok "$vendors vendor names recorded" || no "only $vendors vendors recorded"
for tech in 'Microsoft 365' 'Okta' 'Confluence' 'GitLab'; do
  grep -q "$tech" osint/about.html && ok "tech stack mentions $tech" || no "tech stack missing $tech"
done

echo "-- Status page (3.8) --"
token=$(grep -oP 'debug-token\(base64\): \K[A-Za-z0-9+/=]+' osint/status.html 2>/dev/null | base64 -d 2>/dev/null || true)
[ "$token" = "nharper-adm:grafana-admin-debug-2026-09" ] && ok "base64 token decodes to nharper-adm credential" || no "base64 token did not decode"

echo "-- Config backup (3.9) --"
grep -q 'M3rid1@n-Portal-2024!' osint/config.php.bak && ok "plaintext DB password recorded" || no "DB password missing"
hashes=$(grep -cE "'[a-z-]+' *=> *'[0-9a-f]{40}'" osint/config.php.bak 2>/dev/null || echo 0)
[ "$hashes" -ge 2 ] && ok "$hashes admin SHA-1 hashes recorded" || no "admin hashes missing"
grep -q 'TODO(nharper)' osint/config.php.bak && grep -q 'TODO(msilva)' osint/config.php.bak \
  && ok "both developer TODOs recorded" || no "developer TODOs missing"

echo "-- Dashboard (3.10) --"
"$PY" - <<'PYEOF'
import json
d = json.load(open("osint/dashboard.json"))
assert len(d["recent_logins"]) >= 4, len(d["recent_logins"])
assert len(d["network_segments"]) == 4, len(d["network_segments"])
assert len(d["alert_recipients"]) == 3, len(d["alert_recipients"])
print("ok")
PYEOF
[ $? -eq 0 ] && ok "dashboard: 4+ logins, 4 segments, 3 alert recipients" || no "dashboard JSON checks failed"

echo "-- Git repository (3.11) --"
grep -q 'git@gitlab.target.se-lab.test:web/meridian-portal.git' osint/git-config.txt && ok "GitLab remote URL recorded" || no "git remote missing"
emails=$(grep -oE '<[^>]+>' osint/git-log.txt | sort -u | wc -l)
[ "$emails" -ge 4 ] && ok "$emails unique contributor e-mails" || no "only $emails contributor e-mails"
commits=$(wc -l < osint/git-log.txt)
[ "$commits" -ge 4 ] && ok "$commits commit entries in git log" || no "only $commits commits"

echo "-- Methodology and summary --"
sections=$(grep -cE '^## [0-9]+\. Phase 3\.' osint/recon-methodology.md 2>/dev/null || echo 0)
[ "$sections" -eq 11 ] && ok "recon-methodology.md has all 11 phase sections" || no "methodology has $sections/11 sections"
[ -s osint/recon-summary.md ] && ok "osint/recon-summary.md written" || no "recon-summary.md missing"
grep -q 'Marcus Webb' osint/recon-summary.md && ok "summary includes Marcus Webb CFO finding" || no "summary missing CFO finding"
grep -q 'Metadata-only' osint/recon-summary.md && ok "summary includes metadata-only identities" || no "summary missing metadata identities"

echo "-- Threat model --"
if [ -s roe/threat-model.md ]; then
  ! grep -q '\[FILL IN\]' roe/threat-model.md && ok "threat model has no [FILL IN] placeholders" || no "threat model still has placeholders"
  grep -q 'Marcus Webb' roe/threat-model.md && grep -qi 'CFO' roe/threat-model.md \
    && ok "threat model includes Marcus Webb CFO row" || no "threat model missing Marcus Webb CFO row"
else
  no "roe/threat-model.md missing"
fi

echo "-- Evidence files --"
for f in \
  day3-01-http-headers.png \
  day3-02-hidden-paths.png \
  day3-03-pdf-metadata.png \
  day3-04-recon-py-output.png \
  day3-05-homepage-source.png \
  day3-06-about-page.png \
  day3-07-status-page.png \
  day3-08-config-backup.png \
  day3-09-dashboard.png \
  day3-10-git-repo.png; do
  if [ -s "evidence/$f" ]; then
    dims=$("$PY" -c 'import struct,sys;d=open(sys.argv[1],"rb").read(24);print(*struct.unpack(">II",d[16:24]))' "evidence/$f" 2>/dev/null || echo "0 0")
    set -- $dims
    if [ "${1:-0}" -ge 1000 ] && [ "${2:-0}" -ge 200 ]; then
      ok "evidence/$f present (${1}x${2})"
    else
      no "evidence/$f has unexpected dimensions ($dims)"
    fi
  else
    no "evidence/$f missing"
  fi
done

echo
echo "RESULT: $pass passed, $fail failed"
[ "$fail" -eq 0 ] && echo "Day 3 COMPLETE" || echo "Day 3 INCOMPLETE"
exit "$fail"
