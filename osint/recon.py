#!/usr/bin/env python3
"""recon.py — Meridian Outfitters OSINT automation (Week 1, Day 3).

Scrapes the public-facing pages of the running Meridian target, de-obfuscates
any e-mail addresses, separates real named employees from role inboxes and
stale decoys, and infers the corporate e-mail naming convention.

Output: osint/targets.json

Usage:
    source .venv/bin/activate
    cd osint
    python recon.py

Scope: loopback only (http://127.0.0.1:8081). The target is a fabricated lab.
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

import requests
from bs4 import BeautifulSoup

BASE_URL = "http://127.0.0.1:8081"
OUT_PATH = Path(__file__).resolve().parent / "targets.json"
TIMEOUT = 10

# Pages that describe people or publish contact addresses.
PEOPLE_PAGES = ["team.html", "index.html", "about.html", "careers.html", "press.html"]

# Local-parts that are team/role mailboxes, not real people.
ROLE_LOCAL_PARTS = {
    "hello",
    "info",
    "press",
    "careers",
    "hr",
    "jobs",
    "sales",
    "support",
    "security",
    "ops-alerts",
    "admin",
    "webmaster",
    "noreply",
    "no-reply",
}

EMAIL_RE = re.compile(
    r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}",
)
OBFUSCATED_RE = re.compile(
    r"[A-Za-z0-9._%+\-]+\s*(?:\[at\]|\(at\)|\s+at\s+)\s*"
    r"[A-Za-z0-9.\-]+\s*(?:\[dot\]|\(dot\)|\s+dot\s+)\s*[A-Za-z]{2,}",
    re.IGNORECASE,
)


def fetch(path: str) -> str:
    """Fetch one page from the running target."""
    url = f"{BASE_URL}/{path.lstrip('/')}"
    response = requests.get(url, timeout=TIMEOUT)
    response.raise_for_status()
    return response.text


def deobfuscate(text: str) -> str:
    """Turn `name [at] host [dot] tld` into `name@host.tld`."""
    cleaned = OBFUSCATED_RE.sub(
        lambda m: re.sub(r"\s*(\[at\]|\(at\)|\s+at\s+)\s*", "@", m.group(0), flags=re.IGNORECASE),
        text,
    )
    cleaned = re.sub(r"\s*(\[at\]|\(at\))\s*", "@", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*(\[dot\]|\(dot\))\s*", ".", cleaned, flags=re.IGNORECASE)
    return cleaned


def emails_in(text: str) -> list[str]:
    """Return every unique, lower-cased address in a block of text."""
    found: list[str] = []
    for match in EMAIL_RE.findall(deobfuscate(text)):
        address = match.strip().strip(".,;:").lower()
        if address not in found:
            found.append(address)
    return found


def parse_team_page(html: str) -> tuple[list[dict], str | None]:
    """Parse the team page into named employees and (optionally) a stale decoy."""
    soup = BeautifulSoup(html, "html.parser")
    employees: list[dict] = []

    for item in soup.select("ul.team > li"):
        name_node = item.select_one(".n")
        if name_node is None:
            continue
        name = name_node.get_text(" ", strip=True)
        block = item.get_text(" ", strip=True)
        addresses = emails_in(block)
        if not addresses:
            continue
        notes_node = item.select_one("small")
        notes = notes_node.get_text(" ", strip=True) if notes_node else ""

        # Role is the first comma-delimited field after the person's name.
        after_name = block.split(name, 1)[1] if name in block else block
        role_match = re.match(r"\s*,\s*([^,]+)", after_name)
        role = role_match.group(1).strip() if role_match else ""

        employees.append(
            {
                "name": name,
                "role": role,
                "email": addresses[0],
                "source": "team.html",
                "notes": notes,
            }
        )

    stale = None
    stale_node = soup.select_one("p.stale")
    if stale_node is not None:
        stale_addresses = emails_in(stale_node.get_text(" ", strip=True))
        if stale_addresses:
            stale = stale_addresses[0]

    return employees, stale


def infer_convention(employees: list[dict]) -> tuple[str, str]:
    """Infer first.last@domain from the majority of named employee addresses."""
    domain_votes: dict[str, int] = {}
    pattern_votes: dict[str, int] = {}
    for person in employees:
        local, _, domain = person["email"].partition("@")
        domain_votes[domain] = domain_votes.get(domain, 0) + 1
        parts = [p for p in re.split(r"[._-]", local) if p]
        if len(parts) == 2:
            pattern_votes["first.last"] = pattern_votes.get("first.last", 0) + 1
        elif len(parts) == 1:
            pattern_votes["first"] = pattern_votes.get("first", 0) + 1
        elif len(parts) >= 3:
            pattern_votes["other"] = pattern_votes.get("other", 0) + 1

    domain = max(domain_votes, key=domain_votes.get)
    pattern = max(pattern_votes, key=pattern_votes.get) if pattern_votes else "unknown"
    return pattern, domain


def main() -> None:
    pages = {page: fetch(page) for page in PEOPLE_PAGES}

    targets, stale_address = parse_team_page(pages["team.html"])
    targets = targets[:5]

    # Collect role inboxes from every public people/contact page.
    role_inboxes: list[dict] = []
    seen_role: set[str] = set()
    for page, html in pages.items():
        for address in emails_in(html):
            local = address.split("@", 1)[0]
            if local in ROLE_LOCAL_PARTS and address not in seen_role:
                seen_role.add(address)
                role_inboxes.append(
                    {
                        "email": address,
                        "reason": "Role inbox, not a named person",
                        "source": page,
                    }
                )

    excluded: list[dict] = list(role_inboxes)
    if stale_address:
        excluded.append(
            {
                "email": stale_address,
                "reason": "Stale ex-employee (left the company in 2022; mailbox unmonitored)",
                "source": "team.html",
            }
        )

    pattern, domain = infer_convention(targets)
    naming_convention = f"{pattern}@{domain}" if pattern != "unknown" else f"unknown@{domain}"

    result = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": BASE_URL,
        "naming_convention": naming_convention,
        "targets": targets,
        "excluded": excluded,
        "counts": {
            "targets": len(targets),
            "excluded": len(excluded),
            "role_inboxes": len(role_inboxes),
            "stale_ex_employees": 1 if stale_address else 0,
        },
    }

    OUT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    print("[+] Meridian OSINT automation complete")
    print(f"[+] Naming convention inferred : {naming_convention}")
    print(f"[+] Named targets               : {len(targets)}")
    print(f"[+] Excluded role inboxes       : {len(role_inboxes)}")
    print(f"[+] Excluded stale ex-employee  : {1 if stale_address else 0}")
    print(f"[+] JSON written                : {OUT_PATH}")


if __name__ == "__main__":
    main()
