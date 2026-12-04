#!/usr/bin/env python3
"""Day 2 / Phase 2.5 — prove the MailHog sink captures all outbound mail.

This sends one unmistakably-labelled message to the local MailHog SMTP listener
on 127.0.0.1:1025 and then prints how many messages the sink is holding via the
MailHog API on 127.0.0.1:8025. If the count goes up by one, the sealed lab caught
the message; it never leaves the machine.
"""
import json
import smtplib
import urllib.request
from email.message import EmailMessage

SMTP_HOST, SMTP_PORT = "127.0.0.1", 1025
API_URL = "http://127.0.0.1:8025/api/v2/messages"
FROM = "sink-test@target.se-lab.test"
TO = "lab.inbox@target.se-lab.test"
SUBJECT = "[LAB SIMULATION] Day 2 mail-sink test - sealed environment proof"


def total_messages() -> int:
    with urllib.request.urlopen(API_URL, timeout=5) as r:
        return json.load(r)["total"]


def main() -> None:
    msg = EmailMessage()
    msg["From"] = FROM
    msg["To"] = TO
    msg["Subject"] = SUBJECT
    msg.set_content(
        "MAILHOG SINK TEST\n"
        "=================\n"
        "This is a fabricated lab message sent to prove that all outbound SMTP from\n"
        "this workstation is captured locally by MailHog on 127.0.0.1:1025. No real\n"
        "person, mailbox or domain is involved. target.se-lab.test is a fabricated\n"
        "domain that does not resolve on the public internet.\n\n"
        "Engagement: Meridian Outfitters (fabricated target)\n"
        "Phase: Week 1 / Day 2 - Sealed Lab Infrastructure\n"
    )

    before = total_messages()
    with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10) as smtp:
        smtp.send_message(msg)
    after = total_messages()

    print(f"[+] SMTP relay : {SMTP_HOST}:{SMTP_PORT} (loopback only)")
    print(f"[+] From       : {FROM}")
    print(f"[+] To         : {TO}")
    print(f"[+] Subject    : {SUBJECT}")
    print(f"[+] MailHog total before={before} after={after}")
    if after == before + 1:
        print("[+] PASS: the sink captured the message; it never left 127.0.0.1")
    else:
        print("[!] FAIL: sink count did not increase -- stop and check MailHog")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
