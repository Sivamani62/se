#!/usr/bin/env bash
# evidence/day2-01-compose-file.png
# Show infra/docker-compose.yml with every 127.0.0.1 binding visible.
cd /mnt/c/social_engg_project_STUDENT || exit 1
clear
printf '\n'
printf '  DAY 2 / PHASE 2.2  -  infra/docker-compose.yml  (every published port is loopback-only)\n'
printf '  %s\n' "-------------------------------------------------------------------------------"
nl -ba infra/docker-compose.yml
printf '  %s\n' "-------------------------------------------------------------------------------"
printf '  Proof: grep for any 0.0.0.0 binding (must be EMPTY)\n\n'
grep -n '0\.0\.0\.0' infra/docker-compose.yml && echo '  !! FAIL: 0.0.0.0 binding found !!' || echo '  OK: no 0.0.0.0 bindings found'
printf '\n  Every ports: entry ->\n'
grep -n '127\.0\.0\.1' infra/docker-compose.yml
printf '\n'
