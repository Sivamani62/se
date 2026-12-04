#!/usr/bin/env python3
"""Generate job-description PDFs with rich, discoverable metadata."""
import os, sys
try:
    from pypdf import PdfWriter, PdfReader
    from pypdf.generic import NameObject, TextStringObject, DictionaryObject
except ImportError:
    from PyPDF2 import PdfWriter, PdfReader
    from PyPDF2.generic import NameObject, TextStringObject, DictionaryObject

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import LETTER
import io

def make_pdf(text, out_path, metadata):
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=LETTER)
    y = 720
    for line in text.split("\n"):
        c.drawString(72, y, line[:95])
        y -= 14
        if y < 60:
            c.showPage(); y = 720
    c.save()
    buf.seek(0)

    reader = PdfReader(buf)
    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    # Rich metadata (this is the actual find)
    writer.add_metadata({
        f"/{k}": v for k, v in metadata.items()
    })
    with open(out_path, "wb") as f:
        writer.write(f)
    print("wrote", out_path)

SRE_TEXT = """Site Reliability Engineer

Meridian Outfitters
Location: Remote (US) or hybrid Seattle
Reports to: Nadia Harper, Principal Engineer

About the Role
You will be part of the platform team responsible for keeping the Meridian
customer portal, internal APIs, and CI/CD pipeline running. Day-to-day work
includes on-call rotation, incident response, capacity planning, and paved-road
improvements for the application teams.

Required Experience
- 4+ years operating production Linux systems
- Deep familiarity with Docker, Kubernetes, and container image supply chains
- Comfort with Grafana, Loki, and Prometheus
- Experience with Okta or a comparable IdP
- On-call experience with a mature incident-management process

Nice to Have
- Familiarity with GitLab CI, GitLab Runner
- Postgres tuning experience
- Cisco AnyConnect VPN admin experience

How to Apply
Send resume to careers@target.se-lab.test.
"""

FIN_TEXT = """Finance Analyst

Meridian Outfitters
Location: Hybrid Seattle
Reports to: Priya Nair, Finance Lead

About the Role
Support the finance team with monthly close, vendor payment processing, and
quarterly reporting. Work directly with our CFO Marcus Webb on capital planning.

Required Experience
- 2+ years in a corporate finance role
- Advanced Excel (pivots, XLOOKUP, Power Query)
- Familiarity with a major ERP (we run NetSuite)

How to Apply
Send resume to careers@target.se-lab.test.
"""

os.makedirs(os.path.dirname(sys.argv[1]) or ".", exist_ok=True)
make_pdf(SRE_TEXT, sys.argv[1], {
    "Title": "Meridian SRE Job Description v2",
    "Author": "Nadia Harper",
    "Creator": "Microsoft Word for Microsoft 365 MSO (16.0.17328.20124) 64-bit",
    "Producer": "Microsoft Office Word",
    "Subject": "SRE role, Q2 2026 hiring plan",
    "Keywords": "sre, hiring, meridian, nharper-adm, template-v3",
    "Company": "Meridian Outfitters",
    "LastModifiedBy": "msilva (Maria Silva)",
    "RevisionNumber": "12",
    "TotalEditingTime": "4 hours 27 minutes",
})
make_pdf(FIN_TEXT, sys.argv[2], {
    "Title": "Finance Analyst JD",
    "Author": "Lena Fisher",
    "Creator": "Microsoft Word for Microsoft 365 MSO (16.0.17328.20124) 64-bit",
    "Producer": "Microsoft Office Word",
    "Subject": "Finance hiring, Q3 2026",
    "Keywords": "finance, hiring, meridian, hr-template",
    "Company": "Meridian Outfitters",
    "LastModifiedBy": "lfisher",
})
