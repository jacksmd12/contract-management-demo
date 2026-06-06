"""
Agent 2: Compass Excel Fetcher
Reads an Excel file (Compass CRM export) and builds a searchable contact index.
"""
import pandas as pd
from pathlib import Path


# Column name aliases: maps common Compass export headers → our canonical keys
COLUMN_ALIASES = {
    "name":         ["name", "full name", "contact name", "contact"],
    "title":        ["title", "job title", "position", "role"],
    "company":      ["company", "company name", "organization", "account", "firm"],
    "email":        ["email", "email address", "e-mail", "primary email"],
    "phone":        ["phone", "phone number", "mobile", "cell", "direct"],
    "linkedin":     ["linkedin", "linkedin url", "linkedin profile"],
    "address":      ["address", "street address", "mailing address", "location"],
    "last_contact": ["last contact", "last activity", "last contacted", "last touch"],
    "deal_stage":   ["deal stage", "stage", "pipeline stage", "opportunity stage", "status"],
    "revenue":      ["revenue", "deal value", "amount", "arr", "opportunity value"],
    "notes":        ["notes", "note", "comments", "description"],
}


def normalize_col(col_name: str) -> str | None:
    """Map a raw Excel column header to a canonical key."""
    low = col_name.lower().strip()
    for canonical, aliases in COLUMN_ALIASES.items():
        if low in aliases:
            return canonical
    return None


class CompassFetcherAgent:
    """
    Agent 2: Loads Compass Excel export, normalizes columns, indexes contacts.
    """

    def __init__(self):
        self.log_fn = None
        self.records: list[dict] = []
        self.raw_df: pd.DataFrame | None = None
        self.unmapped_cols: list[str] = []

    def _log(self, msg: str):
        if self.log_fn:
            self.log_fn(msg)

    def run(self, excel_path: str) -> list[dict]:
        self._log(f"🧭 Loading Compass export: {Path(excel_path).name}")
        
        try:
            # Try reading — support both .xlsx and .xls
            df = pd.read_excel(excel_path, dtype=str)
            df = df.fillna("")
            self.raw_df = df
            self._log(f"   Loaded {len(df)} rows × {len(df.columns)} columns")
        except Exception as e:
            self._log(f"   ✕ Failed to read Excel: {e}")
            return []

        # Map columns
        col_map: dict[str, str] = {}
        self.unmapped_cols = []
        for col in df.columns:
            canonical = normalize_col(col)
            if canonical:
                col_map[col] = canonical
            else:
                self.unmapped_cols.append(col)

        self._log(f"   Mapped {len(col_map)}/{len(df.columns)} columns")
        if self.unmapped_cols:
            self._log(f"   Unmapped cols (kept as-is): {', '.join(self.unmapped_cols[:5])}")

        # Build records
        self.records = []
        for _, row in df.iterrows():
            record: dict = {}
            for raw_col, canon in col_map.items():
                record[canon] = str(row[raw_col]).strip()
            # Keep unmapped columns under their original names
            for col in self.unmapped_cols:
                record[col] = str(row[col]).strip()
            self.records.append(record)

        self._log(f"🧭 Compass index ready — {len(self.records)} contacts loaded")
        return self.records

    def find_match(self, pdf_contact: dict) -> dict | None:
        """
        Find the best matching Compass record for a PDF contact.
        Priority: email match > name fuzzy match > company+name match.
        """
        pdf_email = (pdf_contact.get("email") or "").lower().strip()
        pdf_name  = _normalize_name(pdf_contact.get("name") or "")

        # 1. Exact email match
        if pdf_email:
            for rec in self.records:
                if (rec.get("email") or "").lower().strip() == pdf_email:
                    return rec

        # 2. Fuzzy name match
        if pdf_name:
            for rec in self.records:
                rec_name = _normalize_name(rec.get("name") or "")
                if rec_name and _name_similarity(pdf_name, rec_name) >= 0.75:
                    return rec

        # 3. Company + partial name
        pdf_company = _normalize_name(pdf_contact.get("company") or "")
        if pdf_name and pdf_company:
            for rec in self.records:
                rec_name    = _normalize_name(rec.get("name") or "")
                rec_company = _normalize_name(rec.get("company") or "")
                if pdf_company and rec_company and pdf_company in rec_company:
                    if pdf_name and rec_name and pdf_name.split()[0] in rec_name:
                        return rec

        return None


def _normalize_name(name: str) -> str:
    return name.lower().strip().replace(".", "").replace(",", "")


def _name_similarity(a: str, b: str) -> float:
    """Simple token overlap similarity."""
    tokens_a = set(a.split())
    tokens_b = set(b.split())
    if not tokens_a or not tokens_b:
        return 0.0
    return len(tokens_a & tokens_b) / max(len(tokens_a), len(tokens_b))
