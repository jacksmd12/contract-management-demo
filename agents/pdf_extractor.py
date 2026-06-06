"""
Agent 1: PDF Extractor
Uses pdfplumber (local, free) to extract contact fields from uploaded PDFs.
Falls back to regex heuristics if LLM is unavailable.
"""
import re
import pdfplumber
from pathlib import Path
from typing import Any


FIELD_PATTERNS = {
    "email":     r"[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}",
    "phone":     r"(\+?1[\s.-]?)?(\(?\d{3}\)?[\s.-]?)[\d]{3}[\s.-]?\d{4}",
    "linkedin":  r"linkedin\.com/in/[\w-]+",
    "website":   r"https?://[^\s]+|www\.[^\s]+",
}

TITLE_KEYWORDS = [
    "CEO", "CTO", "CFO", "COO", "CMO", "CRO", "VP", "Vice President",
    "Director", "Manager", "President", "Partner", "Principal", "Head of",
    "Senior", "Lead", "Account Executive", "Sales", "Analyst", "Consultant",
    "Engineer", "Founder", "Owner",
]


def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract all text from a PDF using pdfplumber."""
    text_blocks = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            t = page.extract_text()
            if t:
                text_blocks.append(t)
    return "\n".join(text_blocks)


def heuristic_extract(text: str) -> dict[str, Any]:
    """
    Rule-based extraction for common contact fields.
    Returns a dict of field -> value (or None).
    """
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    result: dict[str, Any] = {}

    # Email
    m = re.search(FIELD_PATTERNS["email"], text)
    result["email"] = m.group(0) if m else None

    # Phone
    m = re.search(FIELD_PATTERNS["phone"], text)
    result["phone"] = m.group(0).strip() if m else None

    # LinkedIn
    m = re.search(FIELD_PATTERNS["linkedin"], text, re.IGNORECASE)
    result["linkedin"] = m.group(0) if m else None

    # Name: usually the first prominent non-keyword short line
    for line in lines[:8]:
        words = line.split()
        if 2 <= len(words) <= 5 and all(w[0].isupper() for w in words if w):
            skip = any(kw.lower() in line.lower() for kw in
                       ["inc", "corp", "llc", "ltd", "group", "company", "street", "ave", "suite"])
            if not skip:
                result["name"] = line
                break

    # Title
    for line in lines:
        for kw in TITLE_KEYWORDS:
            if kw.lower() in line.lower() and len(line) < 80:
                result["title"] = line.strip()
                break
        if "title" in result:
            break

    # Company: line near name/title containing Inc/Corp/LLC or ALL CAPS short
    for line in lines[:15]:
        if re.search(r"\b(Inc\.?|Corp\.?|LLC|Ltd\.?|Group|Co\.)\b", line, re.IGNORECASE):
            result["company"] = line.strip()
            break
        if line.isupper() and 2 <= len(line.split()) <= 6 and "company" not in result:
            result["company"] = line.strip()

    # Address: line with street number pattern
    m = re.search(r"\d+\s+\w+\s+(St|Ave|Blvd|Dr|Rd|Ln|Way|Pkwy|Suite|Ste)[.,]?[^\n]*", text, re.IGNORECASE)
    result["address"] = m.group(0).strip() if m else None

    # Deal stage (if present in PDF)
    stage_match = re.search(
        r"(stage|status|phase)[:\s]+([^\n]+)", text, re.IGNORECASE)
    result["deal_stage"] = stage_match.group(2).strip() if stage_match else None

    # Revenue / deal value
    rev_match = re.search(r"\$[\d,]+(?:\.\d{2})?(?:\s?[KMBkmb])?", text)
    result["revenue"] = rev_match.group(0) if rev_match else None

    # Notes: last meaningful paragraph
    paras = [p.strip() for p in text.split("\n\n") if len(p.strip()) > 40]
    result["notes"] = paras[-1][:200] if paras else None

    result["last_contact"] = None  # Requires LLM or date parsing heuristic

    return result


def llm_extract(text: str, api_key: str, model: str, log_fn=None) -> dict[str, Any]:
    """
    Use OpenRouter LLM to intelligently extract contact fields.
    Falls back to heuristic if API key missing.
    """
    import requests, json

    if not api_key:
        if log_fn:
            log_fn("  ⚠  No API key — using heuristic extraction")
        return heuristic_extract(text)

    prompt = f"""Extract the following contact fields from this text. 
Return ONLY valid JSON with these exact keys (use null if not found):
name, title, company, email, phone, linkedin, address, last_contact, deal_stage, revenue, notes

Text:
{text[:3000]}

JSON only, no markdown fences:"""

    try:
        resp = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://compass-reconciler.local",
            },
            json={
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 600,
                "temperature": 0,
            },
            timeout=30,
        )
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"].strip()
        # Strip markdown fences if present
        content = re.sub(r"^```json\s*|^```\s*|```$", "", content, flags=re.MULTILINE).strip()
        return json.loads(content)
    except Exception as e:
        if log_fn:
            log_fn(f"  ⚠  LLM extraction failed ({e}), using heuristics")
        return heuristic_extract(text)


class PDFExtractorAgent:
    """
    Agent 1: Processes a batch of PDF files and returns structured contacts.
    """

    def __init__(self, api_key: str = "", model: str = ""):
        self.api_key = api_key
        self.model = model
        self.log_fn = None

    def _log(self, msg: str):
        if self.log_fn:
            self.log_fn(msg)

    def run(self, pdf_paths: list[str]) -> list[dict]:
        """Process all PDFs and return list of contact dicts."""
        contacts = []
        for i, path in enumerate(pdf_paths):
            fname = Path(path).name
            self._log(f"📄 [{i+1}/{len(pdf_paths)}] Parsing: {fname}")
            try:
                self._log(f"   Running pdfplumber OCR…")
                text = extract_text_from_pdf(path)
                self._log(f"   Extracted {len(text)} chars — running field extraction…")

                if self.api_key and self.model:
                    self._log(f"   Calling LLM ({self.model[:30]})…")
                    contact = llm_extract(text, self.api_key, self.model, self._log)
                else:
                    self._log(f"   Using local heuristic extractor…")
                    contact = heuristic_extract(text)

                contact["_source_file"] = fname
                contact["_raw_text"] = text[:500]
                contacts.append(contact)
                self._log(f"   ✓ Extracted contact: {contact.get('name', 'Unknown')}")
            except Exception as e:
                self._log(f"   ✕ Error: {e}")
                contacts.append({"_source_file": fname, "_error": str(e)})

        self._log(f"📄 Extraction complete — {len(contacts)} contacts processed")
        return contacts
