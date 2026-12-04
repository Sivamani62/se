# Regenerates the planted-metadata PDF. The genuine "discovery" is an internal
# username (nharper-adm) and a service account (svc-ci) that appear on NO web page.
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from pypdf import PdfReader, PdfWriter

TMP = "site/assets/_content.pdf"
OUT = "site/assets/quarterly-report.pdf"

c = canvas.Canvas(TMP, pagesize=A4)
c.setFont("Helvetica-Bold", 16); c.drawString(72, 760, "Meridian Outfitters")
c.setFont("Helvetica", 12)
c.drawString(72, 735, "Q2 Financial Summary (Internal)")
c.drawString(72, 700, "Prepared by the Finance team. Distribution: internal only.")
c.drawString(72, 680, "Vendor payments processed via Cascade Freight Solutions.")
c.drawString(72, 640, "Revenue, margin and headcount tables redacted in this public copy.")
c.save()

r = PdfReader(TMP); w = PdfWriter()
for p in r.pages: w.add_page(p)
# --- planted metadata: the real OSINT payload ---
w.add_metadata({
    "/Title": "Meridian Q2 Financial Summary",
    "/Author": "Nadia Harper",
    "/Creator": "Meridian Payroll Export v3.2 (user: nharper-adm)",
    "/Producer": "gitlab-runner build agent, svc-ci@gitlab.target.se-lab.test",
    "/Company": "Meridian Outfitters",
})
with open(OUT, "wb") as f: w.write(f)
import os; os.remove(TMP)
print("wrote", OUT)
