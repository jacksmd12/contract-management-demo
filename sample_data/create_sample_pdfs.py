"""Creates sample PDF contact files for testing without needing a PDF library."""
import sys
import os

# Try reportlab first, fall back to fpdf2, fall back to plain text
def create_sample_pdfs():
    try:
        from reportlab.lib.pagesizes import LETTER
        from reportlab.pdfgen import canvas
        _create_with_reportlab()
        return
    except ImportError:
        pass
    try:
        from fpdf import FPDF
        _create_with_fpdf()
        return
    except ImportError:
        pass
    _create_plain_text()


def _create_with_reportlab():
    from reportlab.lib.pagesizes import LETTER
    from reportlab.pdfgen import canvas as canv_mod
    from reportlab.lib import colors

    contacts = [
        {
            "name": "Marcus R. Delacroix",
            "title": "VP of Enterprise Sales",
            "company": "Nexlify Corp.",
            "email": "m.delacroix@nexlify.com",
            "phone": "+1 (312) 555-0194",
            "linkedin": "linkedin.com/in/marcusdelacroix",
            "address": "200 W Monroe St, Chicago, IL 60606",
            "stage": "Stage: Proposal Sent",
            "revenue": "$480,000",
            "notes": "Interested in enterprise tier. Follow up after Q2 close. Budget approved by CFO.",
        },
        {
            "name": "Sarah T. Chen",
            "title": "Vice President of Marketing",
            "company": "BluePeak Solutions Inc.",
            "email": "sarah.chen@bluepeak.io",
            "phone": "+1 (415) 555-0221",
            "linkedin": "linkedin.com/in/sarahchen-mktg",
            "address": "1 Market St, San Francisco, CA 94105",
            "stage": "Stage: Proposal Sent",
            "revenue": "$220,000",
            "notes": "Demo scheduled for June 15. Needs security questionnaire before sign-off.",
        },
        {
            "name": "Jonathan A. Rivera",
            "title": "Chief Revenue Officer",
            "company": "Fortex Inc.",
            "email": "j.rivera@fortex.com",
            "phone": "+1 (646) 555-0388",
            "linkedin": "linkedin.com/in/jrivera-cro",
            "address": "45 W 45th St, New York, NY 10036",
            "stage": "Stage: Negotiation",
            "revenue": "$1,250,000",
            "notes": "Expanded scope to include international offices. Procurement reviewing.",
        },
    ]

    os.makedirs("sample_data", exist_ok=True)
    for c in contacts:
        first = c["name"].split()[0].lower()
        fname = f"sample_data/contact_{first}.pdf"
        cv = canv_mod.Canvas(fname, pagesize=LETTER)
        w, h = LETTER

        # Header bar
        cv.setFillColorRGB(0.04, 0.04, 0.09)
        cv.rect(0, h - 110, w, 110, fill=1, stroke=0)

        # Name
        cv.setFillColorRGB(1, 1, 1)
        cv.setFont("Helvetica-Bold", 22)
        cv.drawString(40, h - 50, c["name"])

        # Title
        cv.setFillColorRGB(0.28, 0.74, 0.91)
        cv.setFont("Helvetica", 13)
        cv.drawString(40, h - 72, c["title"])

        # Company
        cv.setFillColorRGB(0.9, 0.77, 0.28)
        cv.setFont("Helvetica-Bold", 12)
        cv.drawString(40, h - 92, c["company"])

        # Body
        cv.setFillColorRGB(0.12, 0.12, 0.2)
        cv.rect(0, 0, w, h - 110, fill=1, stroke=0)

        cv.setFillColorRGB(0.8, 0.8, 0.9)
        cv.setFont("Helvetica", 11)
        body_items = [
            ("Email:",    c["email"]),
            ("Phone:",    c["phone"]),
            ("LinkedIn:", c["linkedin"]),
            ("Address:",  c["address"]),
            ("",          c["stage"]),
            ("Revenue:",  c["revenue"]),
        ]
        y = h - 145
        for label, val in body_items:
            if label:
                cv.setFont("Helvetica-Bold", 10)
                cv.setFillColorRGB(0.28, 0.74, 0.91)
                cv.drawString(40, y, label)
                cv.setFont("Helvetica", 10)
                cv.setFillColorRGB(0.8, 0.8, 0.9)
                cv.drawString(120, y, val)
            else:
                cv.setFont("Helvetica-Bold", 10)
                cv.setFillColorRGB(0.91, 0.77, 0.28)
                cv.drawString(40, y, val)
            y -= 24

        # Notes
        y -= 10
        cv.setFont("Helvetica-Bold", 10)
        cv.setFillColorRGB(0.28, 0.74, 0.91)
        cv.drawString(40, y, "Notes:")
        cv.setFont("Helvetica", 10)
        cv.setFillColorRGB(0.7, 0.7, 0.8)
        cv.drawString(40, y - 16, c["notes"][:80])
        if len(c["notes"]) > 80:
            cv.drawString(40, y - 30, c["notes"][80:160])

        cv.save()
        print(f"Created: {fname}")

    print("✓ Sample PDFs created in sample_data/")


def _create_with_fpdf():
    """Fallback: fpdf2"""
    print("Using fpdf2 for sample PDFs...")
    from fpdf import FPDF

    contacts = [
        ("Marcus R. Delacroix", "VP of Enterprise Sales", "Nexlify Corp.",
         "m.delacroix@nexlify.com", "+1 (312) 555-0194",
         "200 W Monroe St, Chicago, IL 60606", "Proposal Sent", "$480,000"),
        ("Sarah T. Chen", "Vice President of Marketing", "BluePeak Solutions Inc.",
         "sarah.chen@bluepeak.io", "+1 (415) 555-0221",
         "1 Market St, San Francisco, CA 94105", "Proposal Sent", "$220,000"),
    ]

    os.makedirs("sample_data", exist_ok=True)
    for name, title, company, email, phone, addr, stage, rev in contacts:
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 18)
        pdf.cell(0, 12, name, ln=True)
        pdf.set_font("Helvetica", size=12)
        pdf.cell(0, 8, title, ln=True)
        pdf.cell(0, 8, company, ln=True)
        pdf.ln(4)
        pdf.set_font("Helvetica", size=10)
        for label, val in [("Email", email), ("Phone", phone),
                            ("Address", addr), ("Stage", stage), ("Revenue", rev)]:
            pdf.cell(0, 7, f"{label}: {val}", ln=True)
        fname = f"sample_data/contact_{name.split()[0].lower()}.pdf"
        pdf.output(fname)
        print(f"Created: {fname}")


def _create_plain_text():
    """Last resort: plain text files (rename to .pdf for basic testing)"""
    print("Warning: No PDF library found. Creating plain text samples.")
    os.makedirs("sample_data", exist_ok=True)
    content = """Marcus R. Delacroix
VP of Enterprise Sales
Nexlify Corp.

Email: m.delacroix@nexlify.com
Phone: +1 (312) 555-0194
LinkedIn: linkedin.com/in/marcusdelacroix
Address: 200 W Monroe St, Chicago, IL 60606
Stage: Proposal Sent
Revenue: $480,000

Notes: Interested in enterprise tier. Follow up after Q2 close."""
    with open("sample_data/contact_marcus.txt", "w") as f:
        f.write(content)
    print("Created plain text sample (rename .txt to .pdf for basic testing)")
    print("Install reportlab for proper PDF: pip install reportlab")


if __name__ == "__main__":
    create_sample_pdfs()
