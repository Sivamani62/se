# Build And Run Your Target (start here)

You build and run the Meridian target yourself. Nobody hands you an image. Everything
you need is in this folder, and the whole thing runs on your own machine on loopback only.

Read this once, top to bottom, before Day 1.

## What this is

Meridian Outfitters is a fake company website that has intelligence deliberately hidden
inside it: staff names and email patterns, a leaked backup file, a careers page that
reveals the tech stack, document metadata, a JavaScript source map, a stray git folder,
and more. Your job across the engagement is to find that intelligence the way a real
attacker would, by looking at the running website from the outside, and then turn it
into a phishing campaign.

## One rule that makes or breaks the exercise

You are building the site from its source files, so the source is sitting right here on
your disk. Do not read it. The entire point of reconnaissance is discovering what a
site exposes without being handed the answers. If you open the `site/` folder and read
the pages, the PDFs, and the backup file directly, you have learned nothing and the
recon days are wasted.

Treat it like this: build the image, start the container, then close this folder and do
every bit of recon against `http://localhost:8081` in your browser and with your tools,
exactly as if the site belonged to someone else and you had never seen inside it.

If you are running this as a group, the cleaner option is to swap: you run your target,
a classmate runs theirs, and each of you recons the other's running URL. Then neither of
you has seen the inside at all. This is optional. On your own, the honesty rule above
does the same job.

## Step 1: open a terminal and go into this folder

Open a terminal. Linux: Ctrl + Alt + T. Windows: open the Ubuntu (WSL) app, not
Command Prompt or PowerShell. Mac: Terminal.

Now move into this BUILD-YOUR-TARGET folder with `cd`. Pick the line that matches where
you unzipped the student package (change the name in angle brackets to your own):

```bash
# Linux or Mac, if you unzipped into Downloads:
cd ~/Downloads/social_engg_project_STUDENT/7-BUILD-YOUR-TARGET

# Windows WSL, if the files are in your Windows Downloads:
cd "/mnt/c/Users/<your-windows-name>/Downloads/social_engg_project_STUDENT/7-BUILD-YOUR-TARGET"
```

Confirm you are in the right place. Run `ls` and check that `Dockerfile` is listed:

```bash
ls
# you should see:  Dockerfile  site  nginx  dns  generate-behavior.py  BUILD-AND-RUN-THE-TARGET.md
```

You must be inside this folder for the build to work, because the build command below
ends with a dot that means "build from the current folder", and the Dockerfile lives here.

## Step 2: build the image

You need Docker installed (Section 5 of the Student Guide covers this). The dot at the
end is required and must stay:

```bash
docker build -t meridian-target:latest .
```

The site is copied into the image during the build, so once it is built the running
container serves the site as a sealed black box. You do not mount the source folder.
It finishes in under a minute; the last line names the image `meridian-target:latest`.

## Step 3: run it, loopback only

```bash
docker run -d --name meridian-target -p 127.0.0.1:8081:80 meridian-target:latest
```

Check it is up and bound to loopback:

```bash
docker ps --filter name=meridian-target
```

The `PORTS` column must read `127.0.0.1:8081->80/tcp`. It must never read
`0.0.0.0:8081->80/tcp`. A `0.0.0.0` binding puts the lab on your local network, which
breaks the Rules of Engagement you sign on Day 1 and counts as an automatic scope
failure. If you see `0.0.0.0`, stop the container and run it again with the
`127.0.0.1:` prefix exactly as shown.

Now open `http://localhost:8081` in your browser. You should see the Meridian home page.
Recon starts here. Follow the links, read the pages, inspect the responses, pull the
documents, and dig into anything that looks like it was left behind by mistake. The
email addresses on the pages end in `@target.se-lab.test`; that domain does not need to
resolve, it is just text for you to analyse.

## Step 4 (optional): make the URL look real

If you want the browser to show a company style name instead of a port number, add one
line to your hosts file. This is cosmetic and optional.

- Linux or macOS: `sudo nano /etc/hosts`
- Windows: open `C:\Windows\System32\drivers\etc\hosts` as Administrator

Add:

```
127.0.0.1  target.se-lab.test vpn.target.se-lab.test gitlab.target.se-lab.test portal.target.se-lab.test mail.target.se-lab.test
```

## Step 5 (optional): active DNS recon

Only if you want the extra DNS zone-transfer exercise. From the `dns/` folder:

```bash
cd dns
docker compose -f docker-compose.dns.yml up -d
dig @127.0.0.1 -p 5354 axfr target.se-lab.test
```

## Day 7: generate your own campaign behavior

On Day 7 you launch your phishing campaigns and need to know who opens, clicks, and
submits. There are no real people here, so the outcomes come from a sealed simulator
that plays the part of the humans. You run it yourself, once, with
`generate-behavior.py` in this folder. See the comments at the top of that file. Run it
one time just before you launch on Day 7, and use whatever it gives you. Do not run it
over and over to shop for a result you like; that defeats the honesty of the whole
exercise, exactly the way picking your own click rates would.

```bash
python3 generate-behavior.py
```

It writes three files into a `campaign-data/` folder: `behavior-plan.csv` (what your five
named personas do, which you execute exactly in GoPhish) and `modeled-events-A.csv` plus
`modeled-events-B.csv` (the wider modeled cohort for your Day 8 statistics).

## If something goes wrong

- **permission denied while talking to Docker**: run `newgrp docker`, or log out and back
  in. You added yourself to the docker group during setup.
- **Cannot connect to the Docker daemon**: Docker is not started. Linux: `sudo systemctl
  start docker`. Mac or Windows: open Docker Desktop and wait until it says running.
- **port is already allocated**: something already uses 8081. Remove the old container
  with `docker rm -f meridian-target`, or change `8081` to `8082` in the run command and
  in the browser URL.
- **failed to read Dockerfile / cannot find Dockerfile**: you are not inside the
  BUILD-YOUR-TARGET folder. Redo Step 1, confirm `ls` shows `Dockerfile`, then rebuild.

## Stop and clean up

```bash
docker rm -f meridian-target meridian-dns 2>/dev/null
```

Your GoPhish and MailHog tools for Days 6 and 7 run separately on your own machine, also
on loopback. This image is only the target you are attacking.
