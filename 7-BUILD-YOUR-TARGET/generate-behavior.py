#!/usr/bin/env python3
# ---------------------------------------------------------------------------
# Day 7 campaign behavior generator (you run this yourself, once).
#
# There are no real people in this lab, so nobody actually clicks. This script
# plays the part of the humans. It rolls each recipient's behavior from a hidden
# susceptibility model, using a fresh random seed every time it runs, so the
# outcome is emergent and is NOT something you chose. That is the whole point of
# Day 7: in a real engagement the operator does not decide who clicks, real
# people do.
#
# HOW TO USE IT HONESTLY
#   Run this ONE time, just before you launch your campaigns on Day 7. Take
#   whatever it produces and execute the plan exactly in GoPhish. Do not run it
#   again and again to fish for a result you like. Re-rolling until you get the
#   numbers you want is the same cheating as hand-picking your own click rates,
#   and it makes your Day 8 analysis worthless.
#
# WHAT IT WRITES  (into a campaign-data/ folder next to this script)
#   behavior-plan.csv      your 5 named personas and exactly what each one does
#                          (open / click / submit). You reproduce this in GoPhish.
#   modeled-events-A.csv   the wider modeled cohort for Lure A (finance)
#   modeled-events-B.csv   the wider modeled cohort for Lure B (gitlab)
#                          These two feed your Day 8 A/B statistics.
#
# Run:  python3 generate-behavior.py
# ---------------------------------------------------------------------------
import csv, os, random, secrets

# A fresh, unpredictable seed every run. You do not control the outcome.
random.seed(secrets.randbits(64))

COHORT_PER_LURE = 60
SEGMENTS = {"Finance": 0.2, "IT": 0.15, "HR": 0.2, "Engineer": 0.25, "Sales": 0.2}
LURES = {
    "finance": {
        "Finance":  {"p_open": 0.95, "p_click": 0.75, "p_submit": 0.55},
        "IT":       {"p_open": 0.70, "p_click": 0.30, "p_submit": 0.10},
        "HR":       {"p_open": 0.90, "p_click": 0.55, "p_submit": 0.35},
        "Engineer": {"p_open": 0.60, "p_click": 0.25, "p_submit": 0.08},
        "Sales":    {"p_open": 0.88, "p_click": 0.50, "p_submit": 0.30},
    },
    "gitlab": {
        "Finance":  {"p_open": 0.55, "p_click": 0.15, "p_submit": 0.05},
        "IT":       {"p_open": 0.85, "p_click": 0.60, "p_submit": 0.30},
        "HR":       {"p_open": 0.50, "p_click": 0.12, "p_submit": 0.04},
        "Engineer": {"p_open": 0.92, "p_click": 0.78, "p_submit": 0.45},
        "Sales":    {"p_open": 0.45, "p_click": 0.10, "p_submit": 0.03},
    },
}
NAMED_PERSONAS = [
    {"email": "priya.nair@target.se-lab.test",  "role": "Finance",  "lure": "finance"},
    {"email": "lena.fisher@target.se-lab.test", "role": "HR",       "lure": "finance"},
    {"email": "dana.brooks@target.se-lab.test", "role": "Sales",    "lure": "finance"},
    {"email": "omar.reyes@target.se-lab.test",  "role": "IT",       "lure": "gitlab"},
    {"email": "kwame.osei@target.se-lab.test",  "role": "Engineer", "lure": "gitlab"},
]

roll = lambda p: random.random() < p


def simulate(lure):
    rows, roles = [], list(SEGMENTS.keys())
    weights = [SEGMENTS[r] for r in roles]
    for i in range(COHORT_PER_LURE):
        role = random.choices(roles, weights)[0]
        pr = LURES[lure][role]
        rid = f"{lure[:3]}-{i:03d}@modeled.local"
        rows.append((rid, "Email Sent"))
        if roll(pr["p_open"]):
            rows.append((rid, "Email Opened"))
            if roll(pr["p_click"]):
                rows.append((rid, "Clicked Link"))
                if roll(pr["p_submit"]):
                    rows.append((rid, "Submitted Data"))
    return rows


def main():
    outdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "campaign-data")
    os.makedirs(outdir, exist_ok=True)

    for lure, tag in [("finance", "A"), ("gitlab", "B")]:
        with open(os.path.join(outdir, f"modeled-events-{tag}.csv"), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["email", "message"])
            for rid, msg in simulate(lure):
                w.writerow([rid, msg])

    with open(os.path.join(outdir, "behavior-plan.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["email", "lure", "open", "click", "submit"])
        for p in NAMED_PERSONAS:
            pr = LURES[p["lure"]][p["role"]]
            o = roll(pr["p_open"])
            c = o and roll(pr["p_click"])
            s = c and roll(pr["p_submit"])
            w.writerow([p["email"], p["lure"], int(o), int(c), int(s)])

    print("Wrote campaign-data/behavior-plan.csv, modeled-events-A.csv, modeled-events-B.csv")
    print("Run this ONCE. Execute behavior-plan.csv exactly in GoPhish. Do not re-roll.")


if __name__ == "__main__":
    main()
