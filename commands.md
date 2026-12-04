# Commands Used — Day 1, Day 2, and Day 3

**Project:** Meridian Outfitters social-engineering lab
**Environment used:** Windows with WSL2 (Ubuntu), working against files under `/mnt/c/`
**Scope:** localhost / loopback only (`127.0.0.1`). No real person, mailbox, domain, or service is contacted.

This file lists the commands used across Day 1 (workstation bootstrap, target build, Rules of Engagement, threat model), Day 2 (sealed lab infrastructure), and Day 3 (OSINT reconnaissance and automation). Each command has a short explanation and the result to expect.

> **Notation:** `$USER` is your Linux username. `<...>` means "replace this with your own value". Do **not** type the `<` or `>` characters. Some commands were run with `sudo` in the real session because Docker group membership was not active yet; after `newgrp docker`, `sudo` is no longer needed for Docker commands.

---

## Day 1 — Workstation Bootstrap, RoE, and Threat Model

### Phase 1.1 — Install and verify Docker

**Commands**

```bash
sudo apt update
sudo apt install -y docker.io docker-compose-v2
sudo systemctl enable --now docker
sudo usermod -aG docker $USER
# Log out and back in, or activate the group in the current shell:
newgrp docker

docker --version
docker compose version
docker run --rm hello-world
```

**What each command does**

- `sudo apt update`
  - Refreshes the local package index from the Ubuntu repositories. It does not install or upgrade anything by itself.
  - **Expected:** lines beginning with `Hit:`, `Get:`, or `Reading package lists... Done`.

- `sudo apt install -y docker.io docker-compose-v2`
  - Installs the Docker engine (`docker.io`) and the Docker Compose v2 plugin (`docker-compose-v2`). `-y` automatically answers "yes" to the confirmation prompt.
  - **Expected:** packages are unpacked and configured without errors.

- `sudo systemctl enable --now docker`
  - Tells systemd to start the Docker daemon immediately (`--now`) and again automatically at every boot (`enable`).
  - **Expected:** no output, or a short message that a symlink was created.

- `sudo usermod -aG docker $USER`
  - Adds the current user (`$USER`) to the `docker` group. `-aG` means **append** to the group list; without `-a`, the user's other groups could be replaced.
  - **Expected:** no output. The change only applies to a new login session.

- `newgrp docker`
  - Starts a new shell with the `docker` group active, so Docker can be used without `sudo` immediately. Type `exit` to leave that shell.
  - **Alternative:** log out of Ubuntu/WSL and log back in.

- `docker --version`
  - Prints the Docker client version.
  - **Expected:** something like `Docker version 27.x, build ...`.

- `docker compose version`
  - Prints the Compose plugin version. Note the space: it is `docker compose`, not `docker-compose`.
  - **Expected:** something like `Docker Compose version v2.x`.

- `docker run --rm hello-world`
  - Downloads the tiny `hello-world` image and runs one container. `--rm` deletes the container automatically after it exits.
  - **Expected:** a banner starting with `Hello from Docker!`. This proves the daemon can actually create and run containers.

---

### Phase 1.2 — Install the analysis toolchain and version-check everything

**Commands**

```bash
sudo apt install -y git curl dnsutils libimage-exiftool-perl python3 python3-venv python3-pip graphviz
pip install theHarvester --break-system-packages
# If the pip command fails, use the isolated installer instead:
# pipx install theHarvester

git --version
python3 --version && pip3 --version
curl --version | head -1
dig -v
exiftool -ver
theHarvester -h | head -3
dot -V
```

**What each command does**

- `sudo apt install -y git curl dnsutils libimage-exiftool-perl python3 python3-venv python3-pip graphviz`
  - Installs the operating-system tools used during the engagement:
    - `git` — optional local version control.
    - `curl` — HTTP requests and header inspection.
    - `dnsutils` — provides `dig`.
    - `libimage-exiftool-perl` — provides `exiftool` for document metadata.
    - `python3`, `python3-venv`, `python3-pip` — Python and virtual-environment support.
    - `graphviz` — provides the `dot` diagram renderer.
  - **Expected:** apt reports each package as installed or already the newest version.

- `pip install theHarvester --break-system-packages`
  - Installs theHarvester with Python's package manager. Newer Ubuntu releases mark the system Python as externally managed, so `--break-system-packages` is needed for a direct install.
  - **Safer alternative:** `pipx install theHarvester` keeps it isolated in its own environment.
  - **Expected:** a `Successfully installed ...` line.

- `git --version`
  - Prints the installed Git version.
  - **Expected:** `git version 2.x.x`.

- `python3 --version && pip3 --version`
  - `&&` runs the second command only if the first succeeds. This checks both Python and pip.
  - **Expected:** two lines: `Python 3.x.x` and `pip 2x.x from ...`.

- `curl --version | head -1`
  - The pipe (`|`) sends curl's output into `head -1`, which prints only the first line.
  - **Expected:** `curl 8.x.x (...) ...`.

- `dig -v`
  - Prints the DNS lookup tool version.
  - **Expected:** `DiG 9.x.x ...`.

- `exiftool -ver`
  - Prints only the ExifTool version number.
  - **Expected:** a version such as `12.xx` or `13.xx`.

- `theHarvester -h | head -3`
  - Shows the first three lines of theHarvester's help text. This confirms the program is installed and runnable.
  - **Expected:** usage lines mentioning `theHarvester`.

- `dot -V`
  - Prints the Graphviz version. The option is a capital `V`.
  - **Expected:** `dot - graphviz version 2.x.x ...`.

---

### Phase 1.3 — Get the lab images and build the target

There are two routes. Use **one** of them.

#### Route A — only if your tutor supplied `meridian-target-image.tar.gz`

```bash
docker load < meridian-target-image.tar.gz
docker pull mailhog/mailhog:latest
docker pull gophish/gophish:v0.12.1
docker images | grep -E 'meridian-target|mailhog|gophish'
```

- `docker load < meridian-target-image.tar.gz`
  - Imports a previously saved Docker image from a tar archive. The `<` sends the file into Docker's standard input; it is not the same as `docker load file`.
  - **Expected:** `Loaded image: meridian-target:latest`.
- `docker pull mailhog/mailhog:latest`
  - Downloads the MailHog mail-sink image.
  - **Expected:** `Status: Downloaded newer image for mailhog/mailhog:latest` or `Image is up to date`.
- `docker pull gophish/gophish:v0.12.1`
  - Downloads the GoPhish phishing-simulation platform at version 0.12.1.
  - **Expected:** a downloaded/up-to-date message.
- `docker images | grep -E 'meridian-target|mailhog|gophish'`
  - Lists local images and filters the output to the three lab images. `grep -E` enables extended regular expressions; `|` inside the quotes means "or".
  - **Expected:** three rows: `meridian-target`, `mailhog/mailhog`, `gophish/gophish`.

#### Route B — the route actually used in this project: build the target from source

```bash
cd "/mnt/c/social_engg_project_STUDENT/7-BUILD-YOUR-TARGET"
ls
docker build -t meridian-target:latest .
docker run -d --name meridian-target -p 127.0.0.1:8081:80 meridian-target:latest
docker ps --filter name=meridian-target
```

- `cd "/mnt/c/social_engg_project_STUDENT/7-BUILD-YOUR-TARGET"`
  - Moves into the folder containing the `Dockerfile`. The quotes handle the path safely. This is the WSL path to the Windows project folder.
- `ls`
  - Lists the folder contents. Confirm you can see `Dockerfile`, `site`, `nginx`, and `BUILD-AND-RUN-THE-TARGET.md`.
- `docker build -t meridian-target:latest .`
  - Builds an image named `meridian-target` with tag `latest`. `-t` sets the name:tag, and the final `.` means "use the current folder as the build context".
  - **Expected:** build steps complete; the final line names `meridian-target:latest`.
- `docker run -d --name meridian-target -p 127.0.0.1:8081:80 meridian-target:latest`
  - Starts a container in the background (`-d`), names it `meridian-target`, and maps host port `8081` to container port `80`. The `127.0.0.1:` prefix is critical: it exposes the service only on loopback, never on the local network.
  - **Expected:** Docker prints a long container ID.
- `docker ps --filter name=meridian-target`
  - Lists only containers whose name matches `meridian-target`.
  - **Expected:** `PORTS` must show `127.0.0.1:8081->80/tcp`. It must **not** show `0.0.0.0:8081->80/tcp`.

If the target needs to be removed and rebuilt:

```bash
docker rm -f meridian-target
```

- `docker rm -f meridian-target`
  - Force-stops and removes the named container. This is a cleanup command; the built image remains, so you can run it again without rebuilding.

Optional cosmetic hostname setup:

```bash
sudo nano /etc/hosts
```

- `sudo nano /etc/hosts`
  - Opens the hosts file as administrator. Add this line if you want a company-style URL instead of a port:
    `127.0.0.1 target.se-lab.test vpn.target.se-lab.test gitlab.target.se-lab.test portal.target.se-lab.test mail.target.se-lab.test`
  - In `nano`: `Ctrl+O`, `Enter` saves; `Ctrl+X` exits.

Optional DNS zone-transfer exercise:

```bash
cd "/mnt/c/social_engg_project_STUDENT/7-BUILD-YOUR-TARGET/dns"
docker compose -f docker-compose.dns.yml up -d
dig @127.0.0.1 -p 5354 axfr target.se-lab.test
docker rm -f se-coredns
```

- `docker compose -f docker-compose.dns.yml up -d`
  - Starts the optional CoreDNS container in the background using the specified compose file.
- `dig @127.0.0.1 -p 5354 axfr target.se-lab.test`
  - `@127.0.0.1` sends the query to the local DNS server; `-p 5354` uses port 5354; `axfr` requests a full zone transfer for the fabricated domain.
  - **Expected:** the local zone records, which is the intentional DNS-recon finding.
- `docker rm -f se-coredns`
  - Stops and removes the optional DNS container.

---

### Phase 1.4 — Create the project folder and Python virtual environment

**Commands**

```bash
mkdir -p ~/se-engagement && cd ~/se-engagement
python3 -m venv .venv
source .venv/bin/activate
pip install requests beautifulsoup4 pandas matplotlib
pip freeze > tooling-pip-freeze.txt
mkdir -p roe osint pretexts infra campaign analysis vishing report evidence
ls -la
nano TOOLING.md
```

**What each command does**

- `mkdir -p ~/se-engagement && cd ~/se-engagement`
  - Creates the project directory if it does not exist (`-p` also creates missing parents and does not fail if it already exists), then changes into it. `&&` only runs `cd` if `mkdir` succeeds. `~` means your Linux home directory.
  - **Expected:** your prompt now ends with `~/se-engagement`.
- `python3 -m venv .venv`
  - Creates an isolated Python environment in a hidden folder named `.venv`. This keeps project packages separate from the system Python.
  - **Expected:** no output; a `.venv/` folder appears.
- `source .venv/bin/activate`
  - Runs the activation script in the current shell. Your prompt should now begin with `(.venv)`.
  - Every later `python`/`pip` command then uses the project environment.
- `pip install requests beautifulsoup4 pandas matplotlib`
  - Installs the Python libraries used later:
    - `requests` — HTTP requests.
    - `beautifulsoup4` — HTML parsing.
    - `pandas` — tabular analysis.
    - `matplotlib` — charts.
  - **Expected:** `Successfully installed ...`.
- `pip freeze > tooling-pip-freeze.txt`
  - Writes the exact installed package names and versions to `tooling-pip-freeze.txt`. `>` redirects standard output and overwrites the file.
  - **Expected:** no terminal output.
- `mkdir -p roe osint pretexts infra campaign analysis vishing report evidence`
  - Creates the nine working folders used for the rest of the engagement:
    - `roe` — Rules of Engagement and threat model.
    - `osint` — reconnaissance output.
    - `pretexts` — cover stories.
    - `infra` — Docker Compose and private credentials.
    - `campaign` — phishing campaign data.
    - `analysis` — analytics.
    - `vishing` — voice-phishing design.
    - `report` — final report.
    - `evidence` — screenshots and proof.
- `ls -la`
  - Lists all files and folders in long format. `-l` shows permissions and metadata; `-a` includes hidden entries such as `.venv`.
  - **Expected:** the nine folders, `.venv`, `tooling-pip-freeze.txt`, and `TOOLING.md` (after you create it).
- `nano TOOLING.md`
  - Opens the file in the nano editor. Paste the Docker, tool, and image versions recorded earlier.
  - Save with `Ctrl+O`, `Enter`; exit with `Ctrl+X`.

Optional local version control:

```bash
git init
```

- `git init`
  - Creates a local-only Git repository in the current folder. No online account or remote server is involved. This is optional for the course.

---

### Phase 1.5 — Author the Rules of Engagement

**Commands**

```bash
nano roe/rules-of-engagement.md
wc -w roe/rules-of-engagement.md
cat roe/rules-of-engagement.md
```

**What each command does**

- `nano roe/rules-of-engagement.md`
  - Opens the RoE file for editing. Write all eight mandatory clauses: authorization, in-scope assets, out-of-scope, rules of behavior, safeword, cease-fire, data handling, and retention/destruction. Sign it with your name, the role `Lead Operator`, and the date.
  - **Expected:** the file exists and contains real content, with no `TBD` or `[fill in]` placeholders.
- `wc -w roe/rules-of-engagement.md`
  - Counts the words in the file. `wc` means word count; `-w` selects words. A complete RoE is normally at least 300 words.
  - **Expected:** a number followed by the filename.
- `cat roe/rules-of-engagement.md`
  - Prints the whole file so you can review it in the terminal. `cat` means concatenate/display.
  - **Expected:** the complete signed document.

---

### Phase 1.6 — Pre-reconnaissance threat model and ATT&CK scope

**Commands**

```bash
nano roe/threat-model.md
nano roe/attack-scope.csv
cat roe/threat-model.md
cat roe/attack-scope.csv
wc -l roe/attack-scope.csv
```

**What each command does**

- `nano roe/threat-model.md`
  - Creates/edits the pre-reconnaissance threat model. It must state that it is a hypothesis written before reconnaissance, list at least six role archetypes, and predict a lure theme for each role.
  - **Expected:** includes roles such as Finance, IT, HR, Engineering, Sales, and Executive, with predicted lures.
- `nano roe/attack-scope.csv`
  - Creates/edits the ATT&CK scope table. The header row is:
    `Objective,Tactic,ATT&CK_ID,Technique_Name,Lab_Method`
    Add at least five data rows, each with a real MITRE ATT&CK ID (for example `T1592`, `T1595`, `T1583`, `T1566.002`, `T1598.004`).
  - **Expected:** a valid CSV with a header plus at least five rows.
- `cat roe/threat-model.md`
  - Displays the finished threat model for review.
- `cat roe/attack-scope.csv`
  - Displays the scope CSV so you can check every row has a real ATT&CK ID.
- `wc -l roe/attack-scope.csv`
  - Counts lines, including the header. With five data rows the result is 6.
  - **Expected:** `6 roe/attack-scope.csv` or more.

---

## Day 2 — Sealed Lab Infrastructure

All Day 2 commands are run from the project repository root:

```bash
cd /mnt/c/social_engg_project_STUDENT
```

- `cd /mnt/c/social_engg_project_STUDENT`
  - Moves into the repository root so that the relative paths `infra/...` and `evidence/...` work exactly as written below.

### Phase 2.1 — Start the Meridian target and verify loopback

**Commands**

```bash
docker ps -a --filter name=meridian-target
# If the container exists but is stopped:
docker start meridian-target
# If it does not exist yet:
docker run -d --name meridian-target -p 127.0.0.1:8081:80 meridian-target:latest

curl -I http://127.0.0.1:8081/
# Shorter version used in the evidence capture:
curl -sSI http://127.0.0.1:8081 | head -1

docker ps --filter name=meridian-target
```

**What each command does**

- `docker ps -a --filter name=meridian-target`
  - Lists containers, including stopped ones (`-a`), filtered to the target name.
  - **Expected:** one row for `meridian-target`; the `STATUS` column says `Up` or `Exited`.
- `docker start meridian-target`
  - Starts an existing stopped container. Use this instead of `docker run` when the container already exists; otherwise Docker reports a name conflict.
  - **Expected:** Docker prints `meridian-target`.
- `docker run -d --name meridian-target -p 127.0.0.1:8081:80 meridian-target:latest`
  - Creates and starts the target container for the first time. See the Day 1 explanation of `-d`, `--name`, and `-p`.
  - **Expected:** a container ID.
- `curl -I http://127.0.0.1:8081/`
  - Sends an HTTP `HEAD` request (`-I`) and prints only the response headers. This checks that the web server answers without downloading the page body.
  - **Expected:** `HTTP/1.1 200 OK`.
- `curl -sSI http://127.0.0.1:8081 | head -1`
  - `-s` silences the progress meter, `-S` still shows real errors, `-I` requests headers, and `head -1` keeps only the status line.
  - **Expected:** `HTTP/1.1 200 OK`.
- `docker ps --filter name=meridian-target`
  - Confirms the container is running and shows its published ports.
  - **Expected:** `127.0.0.1:8081->80/tcp`. A `0.0.0.0` binding is a scope failure.

---

### Phase 2.2 — Write the Docker Compose file

**Commands**

```bash
mkdir -p infra
nano infra/docker-compose.yml
cat infra/docker-compose.yml
grep -n '127\.0\.0\.1' infra/docker-compose.yml
grep -n '0\.0\.0\.0' infra/docker-compose.yml && echo 'FAIL: wildcard binding present' || echo 'OK: no 0.0.0.0 bindings found'
```

**What each command does**

- `mkdir -p infra`
  - Creates the infrastructure folder if it does not already exist. `-p` prevents an error when it already exists.
- `nano infra/docker-compose.yml`
  - Creates/edits the compose file with two services: `mailhog` and `gophish`. Every published port must begin with `127.0.0.1:`. The full file is shown in Appendix A.
- `cat infra/docker-compose.yml`
  - Prints the file so you can confirm the contents before starting anything.
- `grep -n '127\.0\.0\.1' infra/docker-compose.yml`
  - Searches the file for the loopback address and prints matching lines with line numbers (`-n`). The dots are escaped (`\.`) so they mean literal dots rather than "any character".
  - **Expected:** four lines, one for each published port: 1025, 8025, 3333, and 8080.
- `grep -n '0\.0\.0\.0' infra/docker-compose.yml && echo 'FAIL: wildcard binding present' || echo 'OK: no 0.0.0.0 bindings found'`
  - Looks for a wildcard binding.
    - If `grep` finds a match, it exits successfully, so the `&&` branch runs and prints `FAIL`.
    - If `grep` finds nothing, it exits with failure, so the `||` branch runs and prints `OK`.
  - **Expected:** `OK: no 0.0.0.0 bindings found`.

---

### Phase 2.3 — Bring up MailHog and GoPhish

**Commands**

```bash
docker compose -f infra/docker-compose.yml up -d
docker compose -f infra/docker-compose.yml ps
docker ps --filter name=se- --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'
docker ps --format '{{.Ports}}' | grep -c '0.0.0.0'
```

**What each command does**

- `docker compose -f infra/docker-compose.yml up -d`
  - Reads the specified compose file (`-f`), creates the `se-lab` network if needed, and starts both services in detached/background mode (`-d`).
  - **Expected:** lines such as `Container se-mailhog Started` and `Container se-gophish Started`.
- `docker compose -f infra/docker-compose.yml ps`
  - Shows the status of the services defined in that compose file.
  - **Expected:** `se-mailhog` and `se-gophish` both show `Up`, with ports beginning `127.0.0.1`.
- `docker ps --filter name=se- --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'`
  - Lists running containers whose name starts with `se-`. The `--format` option uses a Go template; `{{.Names}}`, `{{.Status}}`, and `{{.Ports}}` select columns, and `\t` inserts a tab.
  - **Expected:** a table containing `se-mailhog` and `se-gophish`, both `Up`, with only loopback ports.
- `docker ps --format '{{.Ports}}' | grep -c '0.0.0.0'`
  - Prints only the port mappings and counts how many lines contain `0.0.0.0`. `grep -c` prints the count.
  - **Expected:** `0`. Any non-zero result means a container is exposed beyond loopback.

Troubleshooting commands, if a service does not start:

```bash
docker compose -f infra/docker-compose.yml logs --tail=50
docker inspect -f '{{.State.Running}}' se-mailhog
docker inspect -f '{{.State.Running}}' se-gophish
```

- `docker compose ... logs --tail=50`
  - Shows the last 50 log lines from each service, which usually explains a startup failure.
- `docker inspect -f '{{.State.Running}}' <container>`
  - Prints `true` if the container is running, `false` otherwise. `-f` applies a Go template to the container's JSON metadata.

---

### Phase 2.4 — Rotate the GoPhish admin password and store it privately

**Commands**

```bash
# Read the first-boot temporary password from the container logs:
docker logs se-gophish 2>&1 | head -40
```

- `docker logs se-gophish 2>&1 | head -40`
  - Prints the container's logs. `2>&1` merges standard error into standard output so both are captured, and `head -40` shows only the first 40 lines. On first boot, GoPhish prints the temporary admin password in these logs.
  - **Expected:** a line showing the initial `admin` password, followed by the login instructions.

Then open the admin UI in a browser:

```text
https://127.0.0.1:3333
```

- Log in as `admin` with the temporary password. GoPhish forces a password reset on first login. Set a new password that is used only for this lab.
- Use `https`, not `http`, and accept the self-signed certificate warning for `127.0.0.1`.

Create the private credentials file:

```bash
mkdir -p ~/se-engagement/infra
nano ~/se-engagement/infra/credentials.local.md
chmod 600 ~/se-engagement/infra/credentials.local.md
ls -l ~/se-engagement/infra/credentials.local.md
stat -c 'mode=%a owner=%U file=%n' ~/se-engagement/infra/credentials.local.md
```

**What each command does**

- `mkdir -p ~/se-engagement/infra`
  - Ensures the private Linux-side infrastructure folder exists.
- `nano ~/se-engagement/infra/credentials.local.md`
  - Writes the new GoPhish username and password into a private note. Record the service, URL, username, password, rotation date, and the fact that it is loopback-only. Do **not** put the real password in a shared or committed file.
- `chmod 600 ~/se-engagement/infra/credentials.local.md`
  - Changes the file permissions to read/write for the owner only. Group and other users get no access.
  - **Expected:** `ls -l` shows `-rw-------`.
- `ls -l ~/se-engagement/infra/credentials.local.md`
  - Displays the file's permissions, owner, size, and modification time.
  - **Expected:** `-rw-------` at the start of the line.
- `stat -c 'mode=%a owner=%U file=%n' ~/se-engagement/infra/credentials.local.md`
  - Prints a custom summary: numeric permissions (`%a`), owner (`%U`), and filename (`%n`).
  - **Expected:** `mode=600 owner=<your-user> file=/home/<your-user>/se-engagement/infra/credentials.local.md`.

> **Important:** the Windows drive mount `/mnt/c` cannot enforce Linux permissions. The authoritative private copy is the one in the Linux filesystem (`~/se-engagement/infra/credentials.local.md`). If you keep a copy under `/mnt/c/social_engg_project_STUDENT/infra/`, treat it as a convenience copy, and never commit it.

The evidence helper that verified the new login is:

```bash
python3 evidence/terminal-logs/verify_gophish_login.py
```

- This Playwright script opens `https://127.0.0.1:3333`, logs in with the rotated password, and prints the final URL, page title, and whether the dashboard loaded. See Appendix B for the other evidence helpers.

---

### Phase 2.5 — Prove the MailHog sink captures traffic

**Commands**

```bash
python3 evidence/sink_test.py
curl -s http://127.0.0.1:8025/api/v2/messages | jq -r '.total, (.items[0].Content.Headers.Subject[0])'
docker ps --format '{{.Names}}  {{.Ports}}'
docker ps --format '{{.Ports}}' | grep -c '0.0.0.0'
```

**What each command does**

- `python3 evidence/sink_test.py`
  - Runs the sink test. The script sends one fabricated email with `smtplib` to `127.0.0.1:1025`, then queries the MailHog API at `127.0.0.1:8025` before and after.
  - **Expected output:**
    ```text
    [+] MailHog total before=0 after=1
    [+] PASS: the sink captured the message; it never left 127.0.0.1
    ```
    If the inbox already had messages, the numbers may be `before=1 after=2`; the script checks that the count increased by exactly one.
- `curl -s http://127.0.0.1:8025/api/v2/messages | jq -r '.total, (.items[0].Content.Headers.Subject[0])'`
  - Calls the MailHog API and parses the JSON. `curl -s` hides the progress meter. `jq -r` prints raw strings instead of JSON-quoted strings. `.total` is the message count; `.items[0]...Subject[0]` is the subject of the newest message.
  - **Expected:** `1` followed by `[LAB SIMULATION] Day 2 mail-sink test - sealed environment proof`.
  - If `jq` is not installed, use the Python equivalent:
    ```bash
    curl -s http://127.0.0.1:8025/api/v2/messages | python3 -c 'import sys,json; print(json.load(sys.stdin)["total"])'
    ```
- `docker ps --format '{{.Names}}  {{.Ports}}'`
  - Lists each running container's name and published ports. This is the quick proof that all three services are running only on `127.0.0.1`.
  - **Expected:**
    - `meridian-target` → `127.0.0.1:8081->80/tcp`
    - `se-mailhog` → `127.0.0.1:1025->1025/tcp`, `127.0.0.1:8025->8025/tcp`
    - `se-gophish` → `127.0.0.1:3333->3333/tcp`, `127.0.0.1:8080->80/tcp`
- `docker ps --format '{{.Ports}}' | grep -c '0.0.0.0'`
  - Counts wildcard bindings across every running container.
  - **Expected:** `0`.

Open the inbox in a browser:

```text
http://127.0.0.1:8025
```

- The captured message is visible in MailHog. This proves the message stayed on the machine.

---

### Validation and teardown

**Commands**

```bash
bash evidence/validate_day2.sh
docker compose -f infra/docker-compose.yml down -v
docker rm -f meridian-target
docker ps
```

**What each command does**

- `bash evidence/validate_day2.sh`
  - Runs the Day 2 acceptance script. It checks 13 conditions: target loopback binding, HTTP 200, no `0.0.0.0` in the compose file, both services running, zero wildcard bindings, private credentials file exists and is mode 600, MailHog captured a message, and all required evidence images exist.
  - **Expected:** `RESULT: 13 passed, 0 failed` and `Day 2 COMPLETE`. The script exits with the number of failures, so `0` means success.
- `docker compose -f infra/docker-compose.yml down -v`
  - Stops and removes the MailHog and GoPhish containers, the `se-lab` network, and the associated volumes. `-v` is the destructive part: it deletes volumes as well, which is the RoE cease-fire behavior.
  - **Expected:** `Container se-mailhog Removed`, `Container se-gophish Removed`, and network removal messages.
- `docker rm -f meridian-target`
  - Force-stops and removes the target container. The image is not deleted.
  - **Expected:** `meridian-target`.
- `docker ps`
  - Lists remaining running containers. After teardown, none of the lab containers should appear.
  - **Expected:** an empty list or only unrelated containers.

---

## Appendix A — Compose file used on Day 2

This is the complete `infra/docker-compose.yml` used for the sealed lab. Notice that **every** published port starts with `127.0.0.1`.

```yaml
# Sealed lab stack for the Meridian social-engineering engagement.
# Every published port is explicitly bound to 127.0.0.1 (loopback only).
services:
  mailhog:
    image: mailhog/mailhog:latest
    container_name: se-mailhog
    restart: unless-stopped
    ports:
      - "127.0.0.1:1025:1025"   # SMTP sink
      - "127.0.0.1:8025:8025"   # Web UI / API
    networks:
      - se-lab

  gophish:
    image: gophish/gophish:latest   # v0.12.1
    container_name: se-gophish
    restart: unless-stopped
    ports:
      - "127.0.0.1:3333:3333"   # Admin UI (HTTPS, self-signed)
      - "127.0.0.1:8080:80"     # Phishing/landing server (HTTP)
    networks:
      - se-lab

networks:
  se-lab:
    name: se-lab
    driver: bridge
```

---

## Appendix B — Day 2 evidence helper commands

These scripts are the automation used to capture and verify the Day 2 evidence. They are not required to operate the lab, but they document how the screenshots were produced.

```bash
python3 evidence/terminal-logs/verify_gophish_login.py
python3 evidence/terminal-logs/capture_gophish.py evidence/day-2/day2-03-gophish-dashboard.png
python3 evidence/terminal-logs/capture_mailhog.py evidence/day-2/day2-04-mailhog-sink.png
bash evidence/validate_day2.sh
```

- `verify_gophish_login.py`
  - Uses Playwright to open the GoPhish login page, submit the rotated credentials, and print the resulting URL, page title, and dashboard text. This is a functional login check.
- `capture_gophish.py <output.png>`
  - Uses Playwright to log in, rotate the password if the forced-reset page appears, log out, log back in with the new password, and save a dashboard screenshot to the given path.
- `capture_mailhog.py <output.png>`
  - Opens the MailHog UI, clicks the `[LAB SIMULATION]` sink-test message, prints its text, and saves a screenshot.
- `validate_day2.sh`
  - Runs the full 13-check acceptance test described above.

The supporting scripts in `evidence/terminal-logs/` also include `probe_gophish.py`, `probe_login.py`, `render_terminal.py`, `shot.ps1`, and `crop.ps1`; those were used for investigation and screenshot rendering, not for the lab itself.

---

## Day 3 — OSINT Pass 1: Reconnaissance and Automation

All Day-3 commands run against the already-running target on `http://127.0.0.1:8081`. The target's source files are not read; every finding comes from the live HTTP surface.

### Phase 3.0 — Prepare the Python environment

```bash
cd ~/se-engagement
python3 -m venv .venv
source .venv/bin/activate
pip install requests beautifulsoup4 pillow pyyaml
python -c "import requests, bs4; print('requests', requests.__version__, 'bs4', bs4.__version__)"
```

- `python3 -m venv .venv`
  - Creates an isolated Python environment in `~/se-engagement/.venv`.
  - **Expected:** no output; `.venv/bin/python` exists.
- `source .venv/bin/activate`
  - Activates the environment for the current shell. The prompt usually gains a `(.venv)` prefix.
- `pip install requests beautifulsoup4 pillow pyyaml`
  - Installs the HTTP client, HTML parser, image library (for evidence rendering), and YAML parser.
  - **Expected:** a `Successfully installed ...` line.
- The import check prints the two library versions and proves the environment works.

### Phase 3.1 — HTTP header fingerprinting

```bash
cd ~/se-engagement
curl -sS -D osint/headers.txt -o /dev/null http://127.0.0.1:8081/
cat osint/headers.txt
```

- `-D osint/headers.txt` writes the response headers to a file.
- `-o /dev/null` discards the body because only the headers are needed.
- **Expected:** `X-Powered-By: PHP/7.4.29`, `X-App: Meridian-Portal/2.3.1`, `X-Backend: okta-sso; m365; postgres-14`, `X-Build-Pipeline: gitlab-runner #4287`, `X-Content-Author: svc-ci@gitlab.target.se-lab.test`, `X-Environment: prod`, and `Vary: Accept-Encoding, X-Debug-Token`.

### Phase 3.2 — Surface enumeration

```bash
curl -sS http://127.0.0.1:8081/robots.txt  -o osint/robots.txt
curl -sS http://127.0.0.1:8081/sitemap.xml -o osint/sitemap.xml
curl -sS http://127.0.0.1:8081/status.html -o osint/status.html
grep -c '^Disallow:' osint/robots.txt
grep -c '<loc>' osint/sitemap.xml
```

- **Expected:** `6` disallowed paths, `10` sitemap URLs, and a status page with 7 host rows.
- `robots.txt` also points at `http://target.se-lab.test/sitemap.xml`.

### Phase 3.3 — Document metadata with exiftool

```bash
mkdir -p osint/documents
curl -sS http://127.0.0.1:8081/careers/jd-sre.pdf              -o osint/documents/jd-sre.pdf
curl -sS http://127.0.0.1:8081/careers/jd-finance-analyst.pdf -o osint/documents/jd-finance-analyst.pdf
curl -sS http://127.0.0.1:8081/assets/quarterly-report.pdf    -o osint/documents/quarterly-report.pdf
cp osint/documents/quarterly-report.pdf osint/report.pdf
exiftool osint/report.pdf
exiftool osint/documents/jd-sre.pdf osint/documents/jd-finance-analyst.pdf
```

- The PDFs are discovered through `sitemap.xml` / `robots.txt`, not through homepage links.
- **Expected identities:** `Author: Nadia Harper`, `Creator: ... (user: nharper-adm)`, `Producer: ... svc-ci@gitlab.target.se-lab.test`, `Last Modified By: msilva (Maria Silva)` and `lfisher`.

### Phase 3.4 — theHarvester baseline

```bash
source .venv/bin/activate
pip install "git+https://github.com/laramies/theHarvester.git"
theHarvester -d target.se-lab.test -b duckduckgo -l 20 -f osint/harvester-target
```

- PyPI only carries an old stub (`theHarvester 0.0.1`), so install the upstream git version.
- **Expected:** `No IPs found`, `No emails found`, `No people found`, `No hosts found` — the fabricated domain has no public DNS or indexed content. The null result is the documented finding.

### Phase 3.5 — Automation with recon.py

```bash
cd ~/se-engagement/osint
python recon.py
cat targets.json
```

- The script fetches the public pages, de-obfuscates `[at]` / `[dot]` addresses, parses the team list, excludes role inboxes and the stale ex-employee, and infers the naming convention.
- **Expected:**
  - `Naming convention inferred : first.last@target.se-lab.test`
  - `Named targets : 5`
  - `Excluded role inboxes : 3`
  - `Excluded stale ex-employee : 1`
  - `targets.json` contains Priya Nair, Omar Reyes, Lena Fisher, Kwame Osei, and Dana Brooks.
  - Excluded list contains `hello@`, `press@`, `careers@`, and `rohan.vance@`.

### Phases 3.6–3.11 — Source, about, status, config, dashboard, git

```bash
curl -sS http://127.0.0.1:8081/                     -o osint/index-source.html
curl -sS http://127.0.0.1:8081/about.html           -o osint/about.html
curl -sS http://127.0.0.1:8081/config.php.bak       -o osint/config.php.bak
curl -sS http://127.0.0.1:8081/monitoring/dashboard.json -o osint/dashboard.json
curl -sS http://127.0.0.1:8081/deploy/.git/config   -o osint/git-config.txt
curl -sS http://127.0.0.1:8081/deploy/.git/logs/HEAD -o osint/git-log.txt

grep -nE 'name="(generator|author)"|<!-- (TODO|BUILD)' osint/index-source.html
grep -nE 'Marcus Webb|Cascade|Alpine|Kestrel|Microsoft 365|Okta|Confluence|GitLab' osint/about.html
grep -ohE '([A-Za-z0-9-]+\.)*target\.se-lab\.test' osint/*.html osint/*.bak osint/*.json osint/*.txt | sort -u
grep -oP 'debug-token\(base64\): \K[A-Za-z0-9+/=]+' osint/status.html | base64 -d; echo
python3 -m json.tool osint/dashboard.json
cat osint/git-log.txt
```

- **Expected highlights:**
  - Homepage: `Meridian-CMS 4.2.1`, `C. Ellis`, `commit=a3f9d21`, `built-by=svc-ci`.
  - About: `Marcus Webb` (CFO), Cascade Freight Solutions, Alpine Textile Co-op, Kestrel Payments, M365/Okta/Confluence/GitLab CE.
  - Status: base64 decodes to `nharper-adm:grafana-admin-debug-2026-09`.
  - Config: `M3rid1@n-Portal-2024!`, two SHA-1 hashes, two developer TODOs.
  - Dashboard: 5 login events, 4 network segments, 3 alert recipients.
  - Git: `git@gitlab.target.se-lab.test:web/meridian-portal.git`, 6 commits, 4 contributor e-mails.

### Phase 3.12 — Acceptance and evidence capture

```bash
cd ~/se-engagement
bash evidence/validate_day3.sh
.venv/bin/python evidence/terminal-logs/capture_day3.py
```

- `validate_day3.sh` runs 56 checks: target headers, 6 robots paths, 10 sitemap URLs, 9 hostnames, PDF metadata, theHarvester null result, recon.py output, all 11 methodology sections, threat model, and all 10 evidence PNGs.
- `capture_day3.py` re-renders the ten evidence images from verbatim live command output and writes matching transcripts to `evidence/terminal-logs/`.
- **Expected:** `RESULT: 56 passed, 0 failed` and `Day 3 COMPLETE`.

---

## Quick pattern reference

| Pattern | Meaning |
|---|---|
| `&&` | Run the next command only if the previous command succeeded. |
| `\|\|` | Run the next command only if the previous command failed. |
| `\|` | Pipe the output of the left command into the right command. |
| `>` | Write output to a file, overwriting it. |
| `2>&1` | Send standard error to the same place as standard output. |
| `$USER` | The current Linux username. |
| `~` | Your Linux home directory (`/home/<user>`). |
| `127.0.0.1` | Loopback address: reachable only from this machine. |
| `0.0.0.0` | All network interfaces: exposes the service to the local network. **Never use this in the lab.** |
| `-p 127.0.0.1:8081:80` | Publish host port 8081 on loopback only, forwarded to container port 80. |
| `-d` | Detached mode: run the container in the background. |
| `--rm` | Delete the container automatically after it exits. |
| `-f` (with `docker compose`) | Use the specified compose file. |
| `-v` (with `docker compose down`) | Also remove named volumes. Destructive. |
| `grep -n` | Search and show matching line numbers. |
| `grep -c` | Count matching lines. |
| `grep -E` | Use extended regular expressions. |
| `head -1` / `head -40` | Print only the first 1 / 40 lines. |
| `tail -50` | Print the last 50 lines. |

---

## Day 1, Day 2, and Day 3 completion check

| Day | Main proof |
|---|---|
| Day 1 | `docker run --rm hello-world` succeeds; all version checks print; `docker images` shows the three lab images; `~/se-engagement` has the nine folders, `.venv`, `TOOLING.md`, signed RoE, threat model, and ATT&CK scope CSV. |
| Day 2 | `docker compose -f infra/docker-compose.yml ps` shows both services up; every port starts with `127.0.0.1`; GoPhish login works with the rotated password; `credentials.local.md` is mode 600; `sink_test.py` proves MailHog captured the message; `validate_day2.sh` reports 13 passed, 0 failed. |
| Day 3 | `osint/` contains the raw captures, `recon.py`, `targets.json`, `recon-methodology.md`, and `recon-summary.md`; `targets.json` has 5 targets and the excluded list; `roe/threat-model.md` has no placeholders and names Marcus Webb (CFO); all 10 `day3-*.png` evidence files exist; `validate_day3.sh` reports 56 passed, 0 failed. |
