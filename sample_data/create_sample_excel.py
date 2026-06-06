import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Compass CRM Export"

headers = ["Name", "Title", "Company", "Email", "Phone", "LinkedIn",
           "Address", "Last Contact", "Deal Stage", "Revenue", "Notes"]

contacts = [
    ["Marcus Delacroix", "Director of Sales", "Nexlify Corporation",
     "marcus.d@nexlify.com", "+1 (312) 555-0194",
     "linkedin.com/in/mdelacroix", "200 W Monroe St, Chicago, IL 60606",
     "03/03/2026", "Qualified", "$480,000",
     "Initial discovery call completed. Budget confirmed."],
    ["Sarah Chen", "VP Marketing", "BluePeak Solutions",
     "s.chen@bluepeak.io", "+1 (415) 555-0221",
     "linkedin.com/in/sarahchen", "1 Market St, San Francisco, CA 94105",
     "04/15/2026", "Proposal Sent", "$220,000",
     "Interested in Q3 rollout. Needs legal review."],
    ["Jonathan Rivera", "Chief Revenue Officer", "Fortex Inc.",
     "j.rivera@fortex.com", "+1 (646) 555-0388",
     "linkedin.com/in/jrivera", "45 W 45th St, New York, NY 10036",
     "05/01/2026", "Negotiation", "$1,200,000",
     "Enterprise deal. Procurement involved."],
    ["Priya Nair", "Head of Procurement", "GreenStar Corp",
     "p.nair@greenstar.com", "+1 (512) 555-0477",
     "linkedin.com/in/priyanair", "900 Congress Ave, Austin, TX 78701",
     "02/20/2026", "Discovery", "$95,000",
     "Early stage. Budget not confirmed."],
    ["David Okafor", "Senior Account Manager", "Meridian Group",
     "d.okafor@meridiangroup.net", "+1 (713) 555-0512",
     "linkedin.com/in/davidokafor", "1000 Main St, Houston, TX 77002",
     "05/20/2026", "Closed Won", "$340,000",
     "Contract signed. Onboarding scheduled."],
]

# Write headers
for col, h in enumerate(headers, 1):
    c = ws.cell(row=1, column=col, value=h)
    c.fill = PatternFill("solid", fgColor="0E0E18")
    c.font = Font(color="47BDE8", bold=True)
    c.alignment = Alignment(horizontal="center")

# Write data
for row_i, contact in enumerate(contacts, 2):
    for col, val in enumerate(contact, 1):
        c = ws.cell(row=row_i, column=col, value=val)
        c.alignment = Alignment(vertical="center", wrap_text=True)

# Column widths
widths = [20, 22, 22, 28, 18, 26, 32, 14, 18, 14, 40]
for i, w in enumerate(widths, 1):
    ws.column_dimensions[ws.cell(row=1, column=i).column_letter].width = w

wb.save("sample_data/compass_export.xlsx")
print("Sample Compass Excel created: sample_data/compass_export.xlsx")
