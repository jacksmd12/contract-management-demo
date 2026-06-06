"""
Agent 3: Diff Analyst
Field-by-field comparison between PDF contacts and Compass records.
Produces a structured diff report with match status and confidence scores.
"""
import re
from difflib import SequenceMatcher
from typing import Any


CANONICAL_FIELDS = [
    ("name",         "Full Name"),
    ("title",        "Title"),
    ("company",      "Company"),
    ("email",        "Email"),
    ("phone",        "Phone"),
    ("linkedin",     "LinkedIn"),
    ("address",      "Address"),
    ("last_contact", "Last Contact"),
    ("deal_stage",   "Deal Stage"),
    ("revenue",      "Revenue"),
    ("notes",        "Notes"),
]


def normalize(value: Any) -> str:
    if value is None:
        return ""
    s = str(value).strip().lower()
    s = re.sub(r"[\s\-().+]", "", s)  # remove whitespace and punctuation
    return s


def field_similarity(a: str, b: str) -> float:
    a_n, b_n = normalize(a), normalize(b)
    if not a_n and not b_n:
        return 1.0
    if not a_n or not b_n:
        return 0.0
    if a_n == b_n:
        return 1.0
    return SequenceMatcher(None, a_n, b_n).ratio()


def classify_status(sim: float) -> str:
    if sim >= 0.95:
        return "match"
    elif sim >= 0.60:
        return "partial"
    elif sim > 0.0:
        return "mismatch"
    else:
        return "missing"


class DiffAnalystAgent:
    """
    Agent 3: Compares a PDF contact dict against a Compass record dict.
    Returns a full diff report.
    """

    def __init__(self):
        self.log_fn = None

    def _log(self, msg: str):
        if self.log_fn:
            self.log_fn(msg)

    def compare_contact(self, pdf: dict, compass: dict | None, source_file: str = "") -> dict:
        """
        Returns a diff result dict for one contact pair.
        """
        self._log(f"🔍 Comparing: {pdf.get('name', source_file)}")

        if compass is None:
            self._log(f"   ✕ No Compass match found — flagging as NEW CONTACT")
            return {
                "source_file": source_file,
                "pdf_name": pdf.get("name", "Unknown"),
                "compass_name": None,
                "match_found": False,
                "overall_score": 0.0,
                "fields": [],
                "summary": "No matching Compass record found. Recommend adding as new contact.",
            }

        self._log(f"   Matched to Compass record: {compass.get('name', '?')}")
        self._log(f"   Normalizing {len(CANONICAL_FIELDS)} fields…")

        field_results = []
        scores = []

        for key, label in CANONICAL_FIELDS:
            pdf_val     = str(pdf.get(key) or "").strip()
            compass_val = str(compass.get(key) or "").strip()
            sim         = field_similarity(pdf_val, compass_val)
            status      = classify_status(sim)
            scores.append(sim)

            field_results.append({
                "key":         key,
                "label":       label,
                "pdf_value":   pdf_val or None,
                "compass_value": compass_val or None,
                "similarity":  round(sim, 3),
                "status":      status,
            })

            self._log(f"   [{status.upper():8s}] {label}: {sim:.0%} match")

        overall = sum(scores) / len(scores) if scores else 0.0
        self._log(f"   Overall score: {overall:.0%}")

        return {
            "source_file":   source_file,
            "pdf_name":      pdf.get("name", "Unknown"),
            "compass_name":  compass.get("name", "Unknown"),
            "match_found":   True,
            "overall_score": round(overall, 3),
            "fields":        field_results,
            "summary":       _generate_summary(field_results, overall),
        }

    def run(self, pdf_contacts: list[dict], compass_fetcher) -> list[dict]:
        """Run diff for all PDF contacts against the Compass index."""
        self._log(f"🔍 Starting diff analysis for {len(pdf_contacts)} contacts…")
        results = []
        for contact in pdf_contacts:
            if "_error" in contact:
                continue
            compass_match = compass_fetcher.find_match(contact)
            result = self.compare_contact(
                contact, compass_match,
                source_file=contact.get("_source_file", "")
            )
            results.append(result)

        matches    = sum(1 for r in results if r["match_found"])
        no_matches = len(results) - matches
        self._log(f"🔍 Diff complete — {matches} matched, {no_matches} new contacts")
        return results


def _generate_summary(fields: list[dict], score: float) -> str:
    mismatches = [f["label"] for f in fields if f["status"] == "mismatch"]
    partials   = [f["label"] for f in fields if f["status"] == "partial"]
    missing    = [f["label"] for f in fields if f["status"] == "missing"]

    parts = []
    if mismatches:
        parts.append(f"Mismatches in: {', '.join(mismatches)}.")
    if partials:
        parts.append(f"Partial matches: {', '.join(partials)}.")
    if missing:
        parts.append(f"Missing from one source: {', '.join(missing)}.")
    if not parts:
        parts.append("All fields align well.")

    return f"Overall {score:.0%} match. " + " ".join(parts)
