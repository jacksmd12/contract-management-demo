# Compass Contact Reconciler

**Multiagent AI demo** — compares a batch of PDF sales contacts against a Compass CRM Excel export, field-by-field, and generates prioritized update recommendations.

![Architecture](assets/architecture.png)

---

## Features

| Feature | Detail |
|---|---|
| **4 AI Agents** | Orchestrated sequential pipeline |
| **Local PDF extraction** | `pdfplumber` — free, no API needed |
| **Excel CRM support** | Any `.xlsx` / `.xls` Compass export |
| **OpenRouter LLM** | Optional — enhances extraction & recommendations |
| **Visual diff table** | Match / Partial / Mismatch per field |
| **Export to Excel** | Dark-themed formatted results workbook |
| **Architecture diagram** | Auto-generated PNG, saveable |
| **Settings persistence** | API key & model saved between sessions |

---

## Quickstart

```bash
# 1. Clone
git clone https://github.com/YOUR_USERNAME/compass-reconciler.git
cd compass-reconciler

# 2. Install dependencies
pip install -r requirements.txt

# 3. (Optional) Generate sample data
cd sample_data
python create_sample_excel.py
python create_sample_pdfs.py   # requires: pip install reportlab
cd ..

# 4. Launch
python main.py
```

> **Python 3.10+** required. Tested on Windows 11, macOS 14, Ubuntu 24.

---

## Agent Pipeline

```
📂 PDF Batch ──► [Agent 1: PDF Extractor] ──► contacts JSON
                          │ pdfplumber (local)
                          │ Regex heuristics
                          │ OpenRouter LLM (optional)

📊 Excel CRM ──► [Agent 2: Compass Fetcher] ──► CRM index
                          │ pandas / openpyxl
                          │ Column normalization
                          │ Fuzzy name matching

contacts + index ──► [Agent 3: Diff Analyst] ──► diff report
                          │ SequenceMatcher
                          │ Field similarity scoring
                          │ Status classification

diff report ──► [Agent 4: Update Advisor] ──► action items
                          │ Rule-based engine
                          │ Severity scoring
                          │ OpenRouter LLM (optional)

action items ──► 📋 Results UI + Excel Export
```

---

## OpenRouter Setup (Optional)

1. Sign up at [openrouter.ai](https://openrouter.ai)
2. Generate an API key
3. Paste into the **OpenRouter Config** panel in the app
4. Select a model (GPT-4o Mini recommended for cost efficiency)

**Without an API key**, the app runs fully locally using `pdfplumber` + regex heuristics — no internet connection required.

---

## Compass Excel Format

The app auto-maps common column name variations. Recognized headers include:

| Canonical Field | Accepted Column Names |
|---|---|
| `name` | Name, Full Name, Contact Name |
| `title` | Title, Job Title, Position, Role |
| `company` | Company, Organization, Account |
| `email` | Email, Email Address, Primary Email |
| `phone` | Phone, Mobile, Direct |
| `deal_stage` | Deal Stage, Stage, Pipeline Stage |
| `revenue` | Revenue, Deal Value, ARR, Amount |
| ... | (see `agents/compass_fetcher.py` for full list) |

---

## Project Structure

```
compass_reconciler/
├── main.py                      # Entry point
├── requirements.txt
├── README.md
├── agents/
│   ├── pdf_extractor.py         # Agent 1 — pdfplumber + LLM
│   ├── compass_fetcher.py       # Agent 2 — Excel loader + fuzzy match
│   ├── diff_analyst.py          # Agent 3 — field comparison
│   └── update_advisor.py        # Agent 4 — recommendations
├── ui/
│   └── main_window.py           # PyQt6 dark-themed GUI
├── utils/
│   ├── diagram.py               # matplotlib architecture diagram
│   └── exporter.py              # Excel results export
├── sample_data/
│   ├── create_sample_excel.py   # Generates compass_export.xlsx
│   └── create_sample_pdfs.py    # Generates contact PDFs
└── assets/
    └── architecture.png         # Auto-generated diagram
```

---

## Screenshots

*Run the app and click "🗺 Architecture" to see the live diagram.*

---

## License

MIT — see [LICENSE](LICENSE)
