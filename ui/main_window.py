"""
Main application window — PyQt6 dark-themed GUI
"""
import sys
import os
from pathlib import Path
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QSplitter,
    QPushButton, QLabel, QFileDialog, QLineEdit, QTextEdit,
    QTableWidget, QTableWidgetItem, QHeaderView, QTabWidget,
    QGroupBox, QComboBox, QProgressBar, QFrame, QScrollArea,
    QMessageBox, QSizePolicy, QDialog, QDialogButtonBox,
)
from PyQt6.QtCore import (
    Qt, QThread, pyqtSignal, QSize, QTimer, QSettings
)
from PyQt6.QtGui import QFont, QColor, QPixmap, QIcon, QPalette


# ─── Dark palette ──────────────────────────────────────────────────────────────

DARK_STYLE = """
QMainWindow, QWidget {
    background-color: #07070d;
    color: #e0e0e0;
    font-family: 'DM Sans', 'Segoe UI', sans-serif;
}
QGroupBox {
    background-color: #0e0e18;
    border: 1px solid #1e1e2a;
    border-radius: 8px;
    margin-top: 12px;
    padding-top: 6px;
    font-size: 11px;
    color: #555577;
    font-weight: bold;
    letter-spacing: 0.1em;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 6px;
}
QLineEdit, QComboBox {
    background: #0e0e18;
    border: 1px solid #2a2a3a;
    border-radius: 6px;
    padding: 6px 10px;
    color: #e0e0e0;
    font-size: 12px;
}
QLineEdit:focus, QComboBox:focus {
    border-color: #47bde8;
}
QComboBox::drop-down { border: none; }
QComboBox QAbstractItemView {
    background: #0e0e18;
    border: 1px solid #2a2a3a;
    color: #e0e0e0;
    selection-background-color: #1e1e2e;
}
QPushButton {
    background: #1a1a2a;
    border: 1px solid #2a2a3a;
    border-radius: 7px;
    padding: 8px 18px;
    color: #e0e0e0;
    font-size: 12px;
    font-weight: 500;
}
QPushButton:hover { background: #222236; border-color: #47bde8; }
QPushButton:pressed { background: #111120; }
QPushButton:disabled { color: #444; border-color: #1a1a2a; }
QPushButton#primary {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #47bde8, stop:1 #a847e8);
    border: none;
    color: #fff;
    font-weight: bold;
}
QPushButton#primary:hover { opacity: 0.9; }
QPushButton#primary:disabled {
    background: #1a1a2a;
    color: #444;
}
QPushButton#danger {
    background: #2e0d0d;
    border-color: #e8474733;
    color: #e84747;
}
QTextEdit {
    background: #0a0a12;
    border: 1px solid #1e1e2a;
    border-radius: 6px;
    color: #9090aa;
    font-family: 'Cascadia Code', 'Consolas', 'Courier New', monospace;
    font-size: 11px;
    padding: 4px;
}
QTableWidget {
    background: #0a0a12;
    border: 1px solid #1e1e2a;
    border-radius: 6px;
    gridline-color: #1a1a22;
    color: #e0e0e0;
    font-size: 11px;
}
QTableWidget::item:selected {
    background: #1e1e3a;
    color: #47bde8;
}
QHeaderView::section {
    background: #0e0e18;
    color: #555577;
    border: none;
    border-bottom: 1px solid #1e1e2a;
    border-right: 1px solid #1e1e2a;
    padding: 6px 8px;
    font-size: 10px;
    font-weight: bold;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}
QTabWidget::pane {
    border: 1px solid #1e1e2a;
    border-radius: 8px;
    background: #0e0e18;
}
QTabBar::tab {
    background: #0a0a12;
    border: 1px solid #1e1e2a;
    border-bottom: none;
    border-radius: 6px 6px 0 0;
    padding: 7px 16px;
    color: #555577;
    font-size: 11px;
    margin-right: 2px;
}
QTabBar::tab:selected {
    background: #0e0e18;
    color: #47bde8;
    border-top-color: #47bde8;
}
QProgressBar {
    background: #0a0a12;
    border: 1px solid #1e1e2a;
    border-radius: 4px;
    height: 6px;
    text-align: center;
    color: transparent;
}
QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #47bde8, stop:1 #a847e8);
    border-radius: 4px;
}
QScrollBar:vertical {
    background: #07070d;
    width: 8px;
    border-radius: 4px;
}
QScrollBar::handle:vertical {
    background: #1e1e2a;
    border-radius: 4px;
    min-height: 20px;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QLabel#section_title {
    color: #47bde8;
    font-size: 10px;
    font-weight: bold;
    letter-spacing: 0.15em;
}
QLabel#badge_match    { color: #47e8a0; background: #0d2e1e; border-radius: 4px; padding: 2px 8px; font-size: 10px; font-weight: bold; }
QLabel#badge_partial  { color: #e8c547; background: #2b2200; border-radius: 4px; padding: 2px 8px; font-size: 10px; font-weight: bold; }
QLabel#badge_mismatch { color: #e84747; background: #2e0d0d; border-radius: 4px; padding: 2px 8px; font-size: 10px; font-weight: bold; }
QLabel#badge_missing  { color: #888;    background: #1a1a1a; border-radius: 4px; padding: 2px 8px; font-size: 10px; font-weight: bold; }
QSplitter::handle { background: #1e1e2a; }
"""

STATUS_COLORS = {
    "match":    ("#47e8a0", "#0d2e1e"),
    "partial":  ("#e8c547", "#2b2200"),
    "mismatch": ("#e84747", "#2e0d0d"),
    "missing":  ("#888888", "#1a1a1a"),
}

OPENROUTER_MODELS = [
    "openai/gpt-4o-mini",
    "openai/gpt-4o",
    "anthropic/claude-3-5-haiku",
    "anthropic/claude-sonnet-4-5",
    "google/gemini-flash-1.5",
    "meta-llama/llama-3.1-8b-instruct:free",
    "mistralai/mistral-7b-instruct:free",
]


# ─── Worker thread ─────────────────────────────────────────────────────────────

class ReconcilerWorker(QThread):
    log_signal     = pyqtSignal(str)
    progress       = pyqtSignal(int)
    agent_status   = pyqtSignal(str, str)   # agent_id, status (running/done/error)
    results_ready  = pyqtSignal(list)
    error          = pyqtSignal(str)

    def __init__(self, pdf_paths, excel_path, api_key, model):
        super().__init__()
        self.pdf_paths  = pdf_paths
        self.excel_path = excel_path
        self.api_key    = api_key
        self.model      = model

    def log(self, msg):
        self.log_signal.emit(msg)

    def run(self):
        try:
            from agents import (
                PDFExtractorAgent, CompassFetcherAgent,
                DiffAnalystAgent, UpdateAdvisorAgent,
            )

            # Agent 1 — PDF Extraction
            self.agent_status.emit("extractor", "running")
            self.log("═" * 50)
            self.log("AGENT 1 · PDF Extractor")
            self.log("═" * 50)
            extractor = PDFExtractorAgent(self.api_key, self.model)
            extractor.log_fn = self.log
            pdf_contacts = extractor.run(self.pdf_paths)
            self.agent_status.emit("extractor", "done")
            self.progress.emit(25)

            # Agent 2 — Compass Fetch
            self.agent_status.emit("fetcher", "running")
            self.log("\n" + "═" * 50)
            self.log("AGENT 2 · Compass Fetcher")
            self.log("═" * 50)
            fetcher = CompassFetcherAgent()
            fetcher.log_fn = self.log
            fetcher.run(self.excel_path)
            self.agent_status.emit("fetcher", "done")
            self.progress.emit(50)

            # Agent 3 — Diff Analysis
            self.agent_status.emit("comparator", "running")
            self.log("\n" + "═" * 50)
            self.log("AGENT 3 · Diff Analyst")
            self.log("═" * 50)
            analyst = DiffAnalystAgent()
            analyst.log_fn = self.log
            diff_results = analyst.run(pdf_contacts, fetcher)
            self.agent_status.emit("comparator", "done")
            self.progress.emit(75)

            # Agent 4 — Recommendations
            self.agent_status.emit("recommender", "running")
            self.log("\n" + "═" * 50)
            self.log("AGENT 4 · Update Advisor")
            self.log("═" * 50)
            advisor = UpdateAdvisorAgent(self.api_key, self.model)
            advisor.log_fn = self.log
            final_results = advisor.run(diff_results)
            self.agent_status.emit("recommender", "done")
            self.progress.emit(100)

            self.log("\n✓ Pipeline complete")
            self.results_ready.emit(final_results)

        except Exception as e:
            import traceback
            self.error.emit(f"{e}\n{traceback.format_exc()}")


# ─── Agent status widget ───────────────────────────────────────────────────────

class AgentStatusWidget(QWidget):
    AGENTS = [
        ("extractor",  "📄", "PDF Extractor",   "#e8c547"),
        ("fetcher",    "🧭", "Compass Fetcher",  "#47bde8"),
        ("comparator", "🔍", "Diff Analyst",     "#a847e8"),
        ("recommender","🤖", "Update Advisor",   "#47e8a0"),
    ]

    def __init__(self):
        super().__init__()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        self._cards: dict[str, dict] = {}

        for agent_id, icon, name, color in self.AGENTS:
            card = QFrame()
            card.setStyleSheet(f"""
                QFrame {{
                    background: #0e0e18;
                    border: 1.5px solid #2a2a3a;
                    border-radius: 10px;
                    padding: 4px;
                }}
            """)
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(10, 8, 10, 8)
            card_layout.setSpacing(2)

            top_row = QHBoxLayout()
            icon_label = QLabel(icon)
            icon_label.setFont(QFont("Segoe UI Emoji", 18))
            top_row.addWidget(icon_label)
            status_dot = QLabel("●")
            status_dot.setStyleSheet("color: #2a2a3a; font-size: 10px;")
            status_dot.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            top_row.addWidget(status_dot)
            card_layout.addLayout(top_row)

            name_label = QLabel(name)
            name_label.setStyleSheet(f"color: {color}; font-size: 11px; font-weight: bold; font-family: 'Consolas', monospace;")
            card_layout.addWidget(name_label)

            step_label = QLabel("Pending")
            step_label.setStyleSheet("color: #444; font-size: 9px; font-family: 'Consolas', monospace;")
            card_layout.addWidget(step_label)

            layout.addWidget(card)
            self._cards[agent_id] = {
                "card": card, "dot": status_dot,
                "step": step_label, "color": color,
            }

    def set_status(self, agent_id: str, status: str):
        c = self._cards.get(agent_id)
        if not c:
            return
        color = c["color"]
        if status == "running":
            c["card"].setStyleSheet(f"QFrame {{ background: #0e0e18; border: 1.5px solid {color}; border-radius: 10px; }}")
            c["dot"].setStyleSheet(f"color: {color}; font-size: 10px;")
            c["step"].setText("Running…")
            c["step"].setStyleSheet(f"color: {color}; font-size: 9px; font-family: 'Consolas', monospace;")
        elif status == "done":
            c["card"].setStyleSheet(f"QFrame {{ background: #0e0e18; border: 1.5px solid {color}88; border-radius: 10px; }}")
            c["dot"].setStyleSheet(f"color: {color}; font-size: 10px;")
            c["step"].setText("✓ Complete")
            c["step"].setStyleSheet(f"color: {color}88; font-size: 9px; font-family: 'Consolas', monospace;")
        elif status == "error":
            c["card"].setStyleSheet("QFrame { background: #0e0e18; border: 1.5px solid #e84747; border-radius: 10px; }")
            c["dot"].setStyleSheet("color: #e84747; font-size: 10px;")
            c["step"].setText("✕ Error")

    def reset(self):
        for agent_id, c in self._cards.items():
            c["card"].setStyleSheet("QFrame { background: #0e0e18; border: 1.5px solid #2a2a3a; border-radius: 10px; }")
            c["dot"].setStyleSheet("color: #2a2a3a; font-size: 10px;")
            c["step"].setText("Pending")
            c["step"].setStyleSheet("color: #444; font-size: 9px; font-family: 'Consolas', monospace;")


# ─── Results tables ────────────────────────────────────────────────────────────

class DiffTableWidget(QTableWidget):
    HEADERS = ["Contact", "Field", "PDF Value", "Compass Value", "Status", "Similarity"]

    def __init__(self):
        super().__init__(0, len(self.HEADERS))
        self.setHorizontalHeaderLabels(self.HEADERS)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.horizontalHeader().setStretchLastSection(True)
        self.verticalHeader().setVisible(False)
        self.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.setAlternatingRowColors(False)
        self.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.setWordWrap(True)
        col_widths = [160, 110, 220, 220, 90, 90]
        for i, w in enumerate(col_widths):
            self.setColumnWidth(i, w)

    def populate(self, results: list[dict]):
        self.setRowCount(0)
        for result in results:
            for field in result.get("fields", []):
                row = self.rowCount()
                self.insertRow(row)
                status = field["status"]
                fg, bg = STATUS_COLORS.get(status, ("#ccc", "#111"))
                vals = [
                    result["pdf_name"],
                    field["label"],
                    field.get("pdf_value") or "",
                    field.get("compass_value") or "",
                    status.upper(),
                    f"{field['similarity']:.0%}",
                ]
                for col, v in enumerate(vals):
                    item = QTableWidgetItem(str(v))
                    item.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
                    if col == 4:
                        item.setForeground(QColor(fg))
                        item.setBackground(QColor(bg))
                        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    self.setItem(row, col, item)
                self.setRowHeight(row, 28)


class RecommendationTableWidget(QTableWidget):
    HEADERS = ["Contact", "Field", "Action", "Severity", "Recommendation"]
    SEV_COLORS = {"HIGH": ("#e84747", "#2e0d0d"), "MEDIUM": ("#e8c547", "#2b2200"), "LOW": ("#47bde8", "#0d1a2e")}
    ACT_COLORS = {"UPDATE": "#47e8a0", "VERIFY": "#e8c547", "MERGE": "#a847e8", "ADD": "#47bde8", "CREATE": "#e84747"}

    def __init__(self):
        super().__init__(0, len(self.HEADERS))
        self.setHorizontalHeaderLabels(self.HEADERS)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.horizontalHeader().setStretchLastSection(True)
        self.verticalHeader().setVisible(False)
        self.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.setAlternatingRowColors(False)
        self.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.setWordWrap(True)
        for i, w in enumerate([160, 110, 80, 80, 400]):
            self.setColumnWidth(i, w)

    def populate(self, results: list[dict]):
        self.setRowCount(0)
        for result in results:
            for rec in result.get("recommendations", []):
                row = self.rowCount()
                self.insertRow(row)
                sev = rec.get("severity", "low").upper()
                act = rec.get("action", "")
                sev_fg, sev_bg = self.SEV_COLORS.get(sev, ("#ccc", "#111"))
                act_col = self.ACT_COLORS.get(act, "#ccc")
                vals = [
                    result["pdf_name"],
                    rec.get("label", rec.get("field", "")),
                    act,
                    sev,
                    rec.get("message", ""),
                ]
                for col, v in enumerate(vals):
                    item = QTableWidgetItem(str(v))
                    item.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
                    if col == 2:
                        item.setForeground(QColor(act_col))
                        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    elif col == 3:
                        item.setForeground(QColor(sev_fg))
                        item.setBackground(QColor(sev_bg))
                        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    self.setItem(row, col, item)
                self.setRowHeight(row, 36)


# ─── Main Window ───────────────────────────────────────────────────────────────

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.settings  = QSettings("CompassReconciler", "App")
        self.pdf_paths  = []
        self.excel_path = ""
        self.worker     = None
        self.results    = []

        self.setWindowTitle("Compass Contact Reconciler  ·  Multiagent Demo")
        self.setMinimumSize(1200, 800)
        self.resize(1400, 900)
        self.setStyleSheet(DARK_STYLE)

        self._build_ui()
        self._load_settings()

    # ── UI construction ────────────────────────────────────────────────────────

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(16, 12, 16, 12)
        root.setSpacing(10)

        root.addWidget(self._build_header())
        root.addWidget(self._build_agent_status())

        splitter = QSplitter(Qt.Orientation.Vertical)
        splitter.addWidget(self._build_top_panel())
        splitter.addWidget(self._build_results_panel())
        splitter.setSizes([320, 540])
        root.addWidget(splitter, 1)

        root.addWidget(self._build_progress_bar())

    def _build_header(self) -> QWidget:
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(0, 0, 0, 0)

        title = QLabel("◈  Compass Contact Reconciler")
        title.setStyleSheet("color: #47bde8; font-size: 18px; font-weight: bold; font-family: 'Consolas', monospace;")
        h.addWidget(title)

        sub = QLabel("Multiagent PDF ↔ CRM Intelligence")
        sub.setStyleSheet("color: #333355; font-size: 11px; margin-left: 10px;")
        h.addWidget(sub)
        h.addStretch()

        self.btn_diagram = QPushButton("🗺  Architecture")
        self.btn_diagram.clicked.connect(self._show_diagram)
        h.addWidget(self.btn_diagram)

        self.btn_export = QPushButton("📥  Export Results")
        self.btn_export.setEnabled(False)
        self.btn_export.clicked.connect(self._export_results)
        h.addWidget(self.btn_export)

        self.btn_run = QPushButton("▶  Run Agents")
        self.btn_run.setObjectName("primary")
        self.btn_run.setMinimumWidth(140)
        self.btn_run.clicked.connect(self._run_agents)
        h.addWidget(self.btn_run)

        return w

    def _build_agent_status(self) -> QWidget:
        self.agent_status_widget = AgentStatusWidget()
        return self.agent_status_widget

    def _build_top_panel(self) -> QWidget:
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(10)

        h.addWidget(self._build_file_panel(), 2)
        h.addWidget(self._build_config_panel(), 1)
        h.addWidget(self._build_log_panel(), 2)

        return w

    def _build_file_panel(self) -> QGroupBox:
        box = QGroupBox("INPUT FILES")
        v = QVBoxLayout(box)
        v.setSpacing(8)

        # PDF section
        pdf_title = QLabel("PDF BATCH  (Sales Contacts)")
        pdf_title.setObjectName("section_title")
        v.addWidget(pdf_title)

        pdf_row = QHBoxLayout()
        self.pdf_label = QLabel("No files selected")
        self.pdf_label.setStyleSheet("color: #444; font-size: 11px;")
        self.pdf_label.setWordWrap(True)
        pdf_row.addWidget(self.pdf_label, 1)
        btn_pdf = QPushButton("Browse PDFs…")
        btn_pdf.setMaximumWidth(120)
        btn_pdf.clicked.connect(self._browse_pdfs)
        pdf_row.addWidget(btn_pdf)
        v.addLayout(pdf_row)

        # Excel section
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color: #1e1e2a;")
        v.addWidget(sep)

        excel_title = QLabel("EXCEL FILE  (Compass CRM Export)")
        excel_title.setObjectName("section_title")
        v.addWidget(excel_title)

        excel_row = QHBoxLayout()
        self.excel_label = QLabel("No file selected")
        self.excel_label.setStyleSheet("color: #444; font-size: 11px;")
        excel_row.addWidget(self.excel_label, 1)
        btn_excel = QPushButton("Browse Excel…")
        btn_excel.setMaximumWidth(120)
        btn_excel.clicked.connect(self._browse_excel)
        excel_row.addWidget(btn_excel)
        v.addLayout(excel_row)

        v.addStretch()
        return box

    def _build_config_panel(self) -> QGroupBox:
        box = QGroupBox("OPENROUTER CONFIG  (optional)")
        v = QVBoxLayout(box)
        v.setSpacing(8)

        v.addWidget(QLabel("API Key:"))
        self.api_key_input = QLineEdit()
        self.api_key_input.setPlaceholderText("sk-or-v1-…  (leave blank for local mode)")
        self.api_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.api_key_input.textChanged.connect(self._save_settings)
        v.addWidget(self.api_key_input)

        show_btn = QPushButton("Show / Hide")
        show_btn.setMaximumWidth(100)
        show_btn.clicked.connect(self._toggle_api_key)
        v.addWidget(show_btn)

        v.addWidget(QLabel("Model:"))
        self.model_combo = QComboBox()
        self.model_combo.addItems(OPENROUTER_MODELS)
        self.model_combo.currentTextChanged.connect(self._save_settings)
        v.addWidget(self.model_combo)

        note = QLabel("Without an API key, extraction uses\nlocal heuristics (pdfplumber + regex).")
        note.setStyleSheet("color: #333355; font-size: 9px;")
        note.setWordWrap(True)
        v.addWidget(note)
        v.addStretch()

        return box

    def _build_log_panel(self) -> QGroupBox:
        box = QGroupBox("AGENT LOG")
        v = QVBoxLayout(box)
        v.setContentsMargins(6, 6, 6, 6)

        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        self.log_output.setPlaceholderText("Agent activity will appear here…")
        v.addWidget(self.log_output)

        btn_clear = QPushButton("Clear")
        btn_clear.setMaximumWidth(60)
        btn_clear.clicked.connect(self.log_output.clear)
        v.addWidget(btn_clear, alignment=Qt.AlignmentFlag.AlignRight)

        return box

    def _build_results_panel(self) -> QTabWidget:
        self.tabs = QTabWidget()

        # Summary tab
        self.summary_widget = self._build_summary_tab()
        self.tabs.addTab(self.summary_widget, "📊  Summary")

        # Diff tab
        self.diff_table = DiffTableWidget()
        self.tabs.addTab(self.diff_table, "⊞  Field Diff")

        # Recommendations tab
        self.rec_table = RecommendationTableWidget()
        self.tabs.addTab(self.rec_table, "✎  Recommendations")

        return self.tabs

    def _build_summary_tab(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(12, 12, 12, 12)

        # Score cards row
        cards_row = QHBoxLayout()
        cards_row.setSpacing(10)
        self.score_cards = {}
        for key, label, color in [
            ("total",    "Contacts",      "#47bde8"),
            ("matched",  "Matched",       "#47e8a0"),
            ("new",      "New Contacts",  "#e8c547"),
            ("avg_score","Avg. Score",    "#a847e8"),
            ("high_recs","High Priority", "#e84747"),
        ]:
            card = QFrame()
            card.setStyleSheet(f"QFrame {{ background: #0e0e18; border: 1px solid {color}33; border-radius: 10px; }}")
            card_v = QVBoxLayout(card)
            card_v.setContentsMargins(16, 12, 16, 12)
            val_label = QLabel("—")
            val_label.setStyleSheet(f"color: {color}; font-size: 26px; font-weight: bold; font-family: 'Consolas', monospace;")
            val_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            key_label = QLabel(label)
            key_label.setStyleSheet("color: #444; font-size: 10px;")
            key_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            card_v.addWidget(val_label)
            card_v.addWidget(key_label)
            cards_row.addWidget(card)
            self.score_cards[key] = val_label

        v.addLayout(cards_row)

        # Per-contact table
        lbl = QLabel("PER-CONTACT RESULTS")
        lbl.setObjectName("section_title")
        lbl.setContentsMargins(0, 10, 0, 4)
        v.addWidget(lbl)

        self.contact_table = QTableWidget(0, 5)
        self.contact_table.setHorizontalHeaderLabels(
            ["Contact (PDF)", "Compass Match", "Source File", "Score", "Summary"])
        self.contact_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.contact_table.horizontalHeader().setStretchLastSection(True)
        self.contact_table.verticalHeader().setVisible(False)
        self.contact_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.contact_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.contact_table.setWordWrap(True)
        for i, w2 in enumerate([180, 180, 140, 100, 300]):
            self.contact_table.setColumnWidth(i, w2)
        v.addWidget(self.contact_table, 1)

        return w

    def _build_progress_bar(self) -> QWidget:
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(8)

        self.status_label = QLabel("Ready — load files and click Run Agents")
        self.status_label.setStyleSheet("color: #333355; font-size: 10px; font-family: 'Consolas', monospace;")
        h.addWidget(self.status_label)

        self.progress = QProgressBar()
        self.progress.setValue(0)
        self.progress.setMaximumHeight(6)
        h.addWidget(self.progress, 1)

        return w

    # ── Actions ────────────────────────────────────────────────────────────────

    def _browse_pdfs(self):
        paths, _ = QFileDialog.getOpenFileNames(
            self, "Select PDF Files", "", "PDF Files (*.pdf)")
        if paths:
            self.pdf_paths = paths
            names = [Path(p).name for p in paths]
            self.pdf_label.setText(f"{len(paths)} file(s): " + ", ".join(names[:3]) +
                                   ("…" if len(names) > 3 else ""))
            self.pdf_label.setStyleSheet("color: #47e8a0; font-size: 11px;")
            self._check_ready()

    def _browse_excel(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Compass Excel Export", "",
            "Excel Files (*.xlsx *.xls *.csv)")
        if path:
            self.excel_path = path
            self.excel_label.setText(Path(path).name)
            self.excel_label.setStyleSheet("color: #47e8a0; font-size: 11px;")
            self._check_ready()

    def _check_ready(self):
        ready = bool(self.pdf_paths and self.excel_path)
        self.btn_run.setEnabled(ready)

    def _toggle_api_key(self):
        if self.api_key_input.echoMode() == QLineEdit.EchoMode.Password:
            self.api_key_input.setEchoMode(QLineEdit.EchoMode.Normal)
        else:
            self.api_key_input.setEchoMode(QLineEdit.EchoMode.Password)

    def _run_agents(self):
        if self.worker and self.worker.isRunning():
            return

        self.results = []
        self.log_output.clear()
        self.agent_status_widget.reset()
        self.progress.setValue(0)
        self.diff_table.setRowCount(0)
        self.rec_table.setRowCount(0)
        self.btn_run.setEnabled(False)
        self.btn_export.setEnabled(False)
        self._set_status("Running agents…")

        api_key = self.api_key_input.text().strip()
        model   = self.model_combo.currentText()

        self.worker = ReconcilerWorker(
            self.pdf_paths, self.excel_path, api_key, model)
        self.worker.log_signal.connect(self._append_log)
        self.worker.progress.connect(self.progress.setValue)
        self.worker.agent_status.connect(self.agent_status_widget.set_status)
        self.worker.results_ready.connect(self._on_results)
        self.worker.error.connect(self._on_error)
        self.worker.start()

    def _append_log(self, msg: str):
        self.log_output.append(msg)
        self.log_output.verticalScrollBar().setValue(
            self.log_output.verticalScrollBar().maximum())

    def _on_results(self, results: list):
        self.results = results
        self.diff_table.populate(results)
        self.rec_table.populate(results)
        self._populate_summary(results)
        self.btn_run.setEnabled(True)
        self.btn_export.setEnabled(True)
        self._set_status(f"✓ Complete — {len(results)} contacts processed")
        self.tabs.setCurrentIndex(0)

    def _on_error(self, msg: str):
        self.btn_run.setEnabled(True)
        self._set_status("✕ Error — see log")
        QMessageBox.critical(self, "Agent Error", msg[:500])

    def _populate_summary(self, results: list):
        matched   = sum(1 for r in results if r["match_found"])
        new_ct    = len(results) - matched
        avg_score = (sum(r["overall_score"] for r in results) / len(results)) if results else 0
        high_recs = sum(
            1 for r in results
            for rec in r.get("recommendations", [])
            if rec.get("severity") == "high"
        )

        self.score_cards["total"].setText(str(len(results)))
        self.score_cards["matched"].setText(str(matched))
        self.score_cards["new"].setText(str(new_ct))
        self.score_cards["avg_score"].setText(f"{avg_score:.0%}")
        self.score_cards["high_recs"].setText(str(high_recs))

        self.contact_table.setRowCount(0)
        for result in results:
            row = self.contact_table.rowCount()
            self.contact_table.insertRow(row)
            score = result["overall_score"]
            fg, bg = STATUS_COLORS.get(
                "match" if score >= 0.85 else "partial" if score >= 0.6 else "mismatch",
                ("#ccc", "#111")
            )
            vals = [
                result["pdf_name"],
                result.get("compass_name") or "— (New)",
                result.get("source_file", ""),
                f"{score:.0%}",
                result.get("summary", ""),
            ]
            for col, v in enumerate(vals):
                item = QTableWidgetItem(str(v))
                item.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
                if col == 3:
                    item.setForeground(QColor(fg))
                    item.setBackground(QColor(bg))
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.contact_table.setItem(row, col, item)
            self.contact_table.setRowHeight(row, 30)

    def _export_results(self):
        if not self.results:
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Results", "compass_reconciliation_results.xlsx",
            "Excel Files (*.xlsx)")
        if path:
            from utils.exporter import export_results
            try:
                export_results(self.results, path)
                QMessageBox.information(self, "Export Complete",
                    f"Results saved to:\n{path}")
            except Exception as e:
                QMessageBox.critical(self, "Export Error", str(e))

    def _show_diagram(self):
        diag = DiagramDialog(self)
        diag.exec()

    def _set_status(self, msg: str):
        self.status_label.setText(msg)

    # ── Settings ───────────────────────────────────────────────────────────────

    def _save_settings(self):
        self.settings.setValue("api_key", self.api_key_input.text())
        self.settings.setValue("model",   self.model_combo.currentText())

    def _load_settings(self):
        key   = self.settings.value("api_key", "")
        model = self.settings.value("model", OPENROUTER_MODELS[0])
        self.api_key_input.setText(key)
        idx = self.model_combo.findText(model)
        if idx >= 0:
            self.model_combo.setCurrentIndex(idx)
        self._check_ready()


# ─── Architecture diagram dialog ───────────────────────────────────────────────

class DiagramDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Multiagent Architecture")
        self.setMinimumSize(1000, 620)
        self.setStyleSheet(DARK_STYLE)

        v = QVBoxLayout(self)

        self.img_label = QLabel("Generating diagram…")
        self.img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.img_label.setStyleSheet("color: #47bde8; font-size: 14px;")

        scroll = QScrollArea()
        scroll.setWidget(self.img_label)
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: #07070d; }")
        v.addWidget(scroll)

        btn_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        btn_box.rejected.connect(self.reject)

        save_btn = QPushButton("💾  Save PNG…")
        save_btn.clicked.connect(self._save_png)
        btn_box.addButton(save_btn, QDialogButtonBox.ButtonRole.ActionRole)

        v.addWidget(btn_box)
        self._diagram_path = None

        QTimer.singleShot(100, self._generate)

    def _generate(self):
        try:
            import tempfile, os
            from utils.diagram import generate_architecture_diagram
            tmp = tempfile.mktemp(suffix=".png")
            generate_architecture_diagram(tmp)
            self._diagram_path = tmp
            pix = QPixmap(tmp)
            self.img_label.setPixmap(
                pix.scaled(self.img_label.size() * 2,
                           Qt.AspectRatioMode.KeepAspectRatio,
                           Qt.TransformationMode.SmoothTransformation))
            self.img_label.setPixmap(pix)
            self.img_label.adjustSize()
        except Exception as e:
            self.img_label.setText(f"Error generating diagram:\n{e}")

    def _save_png(self):
        if not self._diagram_path:
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Architecture Diagram",
            "compass_multiagent_architecture.png", "PNG (*.png)")
        if path:
            import shutil
            shutil.copy(self._diagram_path, path)
            QMessageBox.information(self, "Saved", f"Diagram saved to:\n{path}")
