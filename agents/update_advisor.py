"""
Agent 4: Update Advisor
Generates prioritized CRM update recommendations using LLM or rule-based logic.
"""
import re
import requests
from typing import Any


SEVERITY_RULES = {
    "email":       "high",
    "name":        "high",
    "title":       "medium",
    "deal_stage":  "high",
    "company":     "medium",
    "phone":       "medium",
    "linkedin":    "low",
    "address":     "low",
    "last_contact": "medium",
    "revenue":     "high",
    "notes":       "low",
}

ACTION_MAP = {
    "mismatch": "UPDATE",
    "partial":  "VERIFY",
    "missing":  "ADD",
    "match":    None,
}


class UpdateAdvisorAgent:
    """
    Agent 4: Produces actionable recommendations from diff results.
    """

    def __init__(self, api_key: str = "", model: str = ""):
        self.api_key = api_key
        self.model   = model
        self.log_fn  = None

    def _log(self, msg: str):
        if self.log_fn:
            self.log_fn(msg)

    def run(self, diff_results: list[dict]) -> list[dict]:
        """Generate recommendations for all diff results."""
        self._log(f"🤖 Generating recommendations for {len(diff_results)} contacts…")
        all_recs = []
        for result in diff_results:
            recs = self._advise_one(result)
            result["recommendations"] = recs
            all_recs.extend(recs)
        self._log(f"🤖 Advisory complete — {len(all_recs)} total action items")
        return diff_results

    def _advise_one(self, result: dict) -> list[dict]:
        if not result["match_found"]:
            return [{
                "field":    "all",
                "label":    "New Contact",
                "action":   "CREATE",
                "severity": "high",
                "message":  f"No Compass record found for '{result['pdf_name']}'. "
                             "Add as a new contact to Compass.",
            }]

        rule_recs = self._rule_based(result["fields"])

        # Try LLM enhancement if API key available
        if self.api_key and self.model:
            try:
                llm_recs = self._llm_advise(result, rule_recs)
                self._log(f"   🤖 LLM enhanced recommendations for {result['pdf_name']}")
                return llm_recs
            except Exception as e:
                self._log(f"   ⚠ LLM advisory failed ({e}), using rule-based")

        return rule_recs

    def _rule_based(self, fields: list[dict]) -> list[dict]:
        recs = []
        for f in fields:
            action = ACTION_MAP.get(f["status"])
            if action is None:
                continue
            recs.append({
                "field":    f["key"],
                "label":    f["label"],
                "action":   action,
                "severity": SEVERITY_RULES.get(f["key"], "low"),
                "message":  _default_message(f),
            })
        # Sort by severity
        order = {"high": 0, "medium": 1, "low": 2}
        recs.sort(key=lambda r: order.get(r["severity"], 3))
        return recs

    def _llm_advise(self, result: dict, rule_recs: list[dict]) -> list[dict]:
        """Ask LLM to refine and enrich recommendations."""
        import json

        field_summary = "\n".join(
            f"- {f['label']}: PDF='{f['pdf_value']}' | Compass='{f['compass_value']}' | Status={f['status']}"
            for f in result["fields"]
            if f["status"] != "match"
        )

        prompt = f"""You are a CRM data quality advisor. Given field-level differences between a PDF sales contact and a CRM record, generate concise update recommendations.

Contact: {result['pdf_name']} (PDF) vs {result['compass_name']} (Compass)
Overall match: {result['overall_score']:.0%}

Field differences:
{field_summary}

Return a JSON array of recommendation objects with keys: field, label, action (UPDATE/VERIFY/MERGE/ADD/CREATE), severity (high/medium/low), message (1-2 sentences, specific and actionable).

JSON array only, no markdown:"""

        resp = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://compass-reconciler.local",
            },
            json={
                "model": self.model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 800,
                "temperature": 0.1,
            },
            timeout=30,
        )
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"].strip()
        content = re.sub(r"^```json\s*|^```\s*|```$", "", content, flags=re.MULTILINE).strip()
        llm_recs = json.loads(content)
        # Ensure required fields exist
        for r in llm_recs:
            r.setdefault("field", "unknown")
            r.setdefault("label", r.get("field", "?").title())
            r.setdefault("action", "VERIFY")
            r.setdefault("severity", "medium")
            r.setdefault("message", "Review this field.")
        return llm_recs


def _default_message(field: dict) -> str:
    key    = field["key"]
    status = field["status"]
    pdf_v  = field["pdf_value"] or "(empty)"
    cmp_v  = field["compass_value"] or "(empty)"

    if status == "mismatch":
        return f"PDF shows '{pdf_v}' but Compass has '{cmp_v}'. Update Compass with the PDF value if more recent."
    elif status == "partial":
        return f"PDF ('{pdf_v}') and Compass ('{cmp_v}') partially match. Verify which is correct before updating."
    elif status == "missing":
        side = "PDF" if not field["pdf_value"] else "Compass"
        val  = field["compass_value"] if not field["pdf_value"] else field["pdf_value"]
        return f"Field only present in {side} ('{val}'). Add to the other source."
    return ""
