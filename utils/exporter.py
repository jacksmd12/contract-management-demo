"""
Export utility: writes diff results to a formatted Excel workbook.
"""
import openpyxl
from openpyxl.styles import (
    PatternFill, Font, Alignment, Border, Side, numbers
)
from openpyxl.utils import get_column_letter
from pathlib import Path
import datetime


STATUS_FILLS = {
    "match":    PatternFill("solid", fgColor="0D2E1E"),
    "partial":  PatternFill("solid", fgColor="2B2200"),
    "mismatch": PatternFill("solid", fgColor="2E0D0D"),
    "missing":  PatternFill("solid", fgColor="1A1A1A"),
}

STATUS_FONTS = {
    "match":    Font(color="47E8A0", bold=True),
    "partial":  Font(color="E8C547", bold=True),
    "mismatch": Font(color="E84747", bold=True),
    "missing":  Font(color="888888", bold=True),
}

SEV_FILLS = {
    "high":   PatternFill("solid", fgColor="2E0D0D"),
    "medium": PatternFill("solid", fgColor="2B2200"),
    "low":    PatternFill("solid", fgColor="0D1A2E"),
}

HEADER_FILL = PatternFill("solid", fgColor="0E0E18")
HEADER_FONT = Font(color="47BDE8", bold=True, size=9)
DARK_BG     = PatternFill("solid", fgColor="07070D")
ROW_EVEN    = PatternFill("solid", fgColor="0E0E18")


def _thin_border():
    s = Side(border_style="thin", color="1E1E2A")
    return Border(left=s, right=s, top=s, bottom=s)


def _header_cell(ws, row, col, value, fill=None, font=None, wrap=False):
    cell = ws.cell(row=row, column=col, value=value)
    cell.fill = fill or HEADER_FILL
    cell.font = font or HEADER_FONT
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=wrap)
    cell.border = _thin_border()
    return cell


def export_results(diff_results: list[dict], output_path: str) -> str:
    wb = openpyxl.Workbook()

    # ── Sheet 1: Summary ──────────────────────────────────────────────────────
    ws_sum = wb.active
    ws_sum.title = "Summary"
    ws_sum.sheet_properties.tabColor = "47BDE8"

    headers = ["Contact (PDF)", "Compass Match", "Source File",
                "Match Found", "Overall Score", "Status"]
    for col, h in enumerate(headers, 1):
        _header_cell(ws_sum, 1, col, h)

    for row_i, result in enumerate(diff_results, 2):
        score = result["overall_score"]
        vals = [
            result["pdf_name"],
            result.get("compass_name") or "—",
            result.get("source_file", ""),
            "Yes" if result["match_found"] else "No",
            f"{score:.0%}",
            _score_label(score),
        ]
        fill = _score_fill(score)
        for col, v in enumerate(vals, 1):
            c = ws_sum.cell(row=row_i, column=col, value=v)
            c.alignment = Alignment(vertical="center", wrap_text=True)
            c.border = _thin_border()
            c.fill = ROW_EVEN if row_i % 2 == 0 else DARK_BG
            if col == 6:  # Status col
                c.fill = fill
                c.font = _score_font(score)

    # Column widths
    for col, w in zip(range(1, 7), [28, 28, 22, 12, 14, 14]):
        ws_sum.column_dimensions[get_column_letter(col)].width = w
    ws_sum.row_dimensions[1].height = 22
    ws_sum.freeze_panes = "A2"

    # ── Sheet 2: Field Diff ───────────────────────────────────────────────────
    ws_diff = wb.create_sheet("Field Diff")
    ws_diff.sheet_properties.tabColor = "A847E8"

    diff_headers = ["Contact", "Field", "PDF Value", "Compass Value", "Status", "Similarity"]
    for col, h in enumerate(diff_headers, 1):
        _header_cell(ws_diff, 1, col, h)

    row_i = 2
    for result in diff_results:
        for field in result.get("fields", []):
            status = field["status"]
            vals = [
                result["pdf_name"],
                field["label"],
                field.get("pdf_value") or "",
                field.get("compass_value") or "",
                status.upper(),
                f"{field['similarity']:.0%}",
            ]
            status_fill = STATUS_FILLS.get(status, DARK_BG)
            for col, v in enumerate(vals, 1):
                c = ws_diff.cell(row=row_i, column=col, value=v)
                c.alignment = Alignment(vertical="center", wrap_text=True)
                c.border = _thin_border()
                c.fill = ROW_EVEN if row_i % 2 == 0 else DARK_BG
                if col == 5:
                    c.fill = status_fill
                    c.font = STATUS_FONTS.get(status, Font(color="FFFFFF"))
            row_i += 1

    for col, w in zip(range(1, 7), [24, 16, 32, 32, 12, 12]):
        ws_diff.column_dimensions[get_column_letter(col)].width = w
    ws_diff.freeze_panes = "A2"

    # ── Sheet 3: Recommendations ──────────────────────────────────────────────
    ws_rec = wb.create_sheet("Recommendations")
    ws_rec.sheet_properties.tabColor = "47E8A0"

    rec_headers = ["Contact", "Field", "Action", "Severity", "Recommendation"]
    for col, h in enumerate(rec_headers, 1):
        _header_cell(ws_rec, 1, col, h)

    row_i = 2
    for result in diff_results:
        for rec in result.get("recommendations", []):
            sev = rec.get("severity", "low")
            vals = [
                result["pdf_name"],
                rec.get("label", rec.get("field", "")),
                rec.get("action", ""),
                sev.upper(),
                rec.get("message", ""),
            ]
            for col, v in enumerate(vals, 1):
                c = ws_rec.cell(row=row_i, column=col, value=v)
                c.alignment = Alignment(vertical="center", wrap_text=True)
                c.border = _thin_border()
                c.fill = SEV_FILLS.get(sev, DARK_BG) if col == 4 else (ROW_EVEN if row_i % 2 == 0 else DARK_BG)
                if col == 4:
                    c.font = Font(
                        color={"high": "E84747", "medium": "E8C547", "low": "47BDE8"}.get(sev, "FFFFFF"),
                        bold=True
                    )
            ws_rec.row_dimensions[row_i].height = 36
            row_i += 1

    for col, w in zip(range(1, 6), [24, 16, 12, 12, 60]):
        ws_rec.column_dimensions[get_column_letter(col)].width = w
    ws_rec.freeze_panes = "A2"

    wb.save(output_path)
    return output_path


def _score_label(score: float) -> str:
    if score >= 0.85: return "Strong Match"
    if score >= 0.60: return "Partial Match"
    if score >= 0.30: return "Weak Match"
    return "No Match"


def _score_fill(score: float) -> PatternFill:
    if score >= 0.85: return PatternFill("solid", fgColor="0D2E1E")
    if score >= 0.60: return PatternFill("solid", fgColor="2B2200")
    return PatternFill("solid", fgColor="2E0D0D")


def _score_font(score: float) -> Font:
    if score >= 0.85: return Font(color="47E8A0", bold=True)
    if score >= 0.60: return Font(color="E8C547", bold=True)
    return Font(color="E84747", bold=True)
