#!/usr/bin/env bash
# Day 2 acceptance check — proves every deliverable before close-out.
set -u
cd /mnt/c/social_engg_project_STUDENT || exit 1
pass=0; fail=0
ok(){ echo "  [PASS] $*"; pass=$((pass+1)); }
no(){ echo "  [FAIL] $*"; fail=$((fail+1)); }

echo "== Day 2 sealed-lab validation =="

# 1. Target on 127.0.0.1:8081
if docker ps --filter name=meridian-target --format '{{.Ports}}' | grep -q '^127\.0\.0\.1:8081->80/tcp$'; then
  ok "meridian-target Up on 127.0.0.1:8081"
else no "meridian-target not loopback-bound on 8081"; fi
code=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8081/ || true)
[ "$code" = "200" ] && ok "target returns HTTP 200" || no "target returned $code"

# 2. Compose file loopback-only
if grep -q '127\.0\.0\.1' infra/docker-compose.yml && ! grep -Eq '[:"'"'"' ]0\.0\.0\.0:' infra/docker-compose.yml; then
  ok "infra/docker-compose.yml: every port on 127.0.0.1, no 0.0.0.0"
else no "compose file has a wildcard binding or missing loopback"; fi

# 3. Both services Up
for svc in se-mailhog se-gophish; do
  if docker inspect -f '{{.State.Running}}' "$svc" 2>/dev/null | grep -q true; then ok "$svc Up"; else no "$svc not running"; fi
done
[ "$(docker ps --format '{{.Ports}}' | grep -c '0\.0\.0\.0')" = "0" ] && ok "zero wildcard bindings across all containers" || no "a container is exposed on 0.0.0.0"

# 4. Credentials file private
cred=~/se-engagement/infra/credentials.local.md
[ -f "$cred" ] && ok "private credentials file exists" || no "credentials file missing"
[ "$(stat -c '%a' "$cred" 2>/dev/null)" = "600" ] && ok "credentials file mode 600" || no "credentials file is not 600"

# 5. Mail sink captured the message
total=$(curl -s http://127.0.0.1:8025/api/v2/messages | python3 -c 'import sys,json;print(json.load(sys.stdin)["total"])')
[ "$total" -ge 1 ] && ok "MailHog captured $total sink-test message(s)" || no "MailHog inbox is empty"

# 6. Evidence files
for f in day2-01-compose-file.png day2-02-compose-ps.png day2-03-gophish-dashboard.png day2-04-mailhog-sink.png; do
  [ -s "evidence/day-2/$f" ] && ok "evidence/day-2/$f present" || no "evidence/day-2/$f missing"
done

echo
echo "RESULT: $pass passed, $fail failed"
[ "$fail" -eq 0 ] && echo "Day 2 COMPLETE" || echo "Day 2 INCOMPLETE"
exit "$fail"
