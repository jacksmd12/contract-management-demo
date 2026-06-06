"""
Architecture diagram generator.
Produces a high-quality visual of the multiagent pipeline using matplotlib.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import matplotlib.patheffects as pe
from pathlib import Path
import math


# ─── Color palette ────────────────────────────────────────────────────────────
BG        = "#07070d"
PANEL_BG  = "#0e0e18"
BORDER    = "#1e1e2a"

AGENT_COLORS = {
    "extractor":   {"face": "#e8c547", "glow": "#e8c54755"},
    "fetcher":     {"face": "#47bde8", "glow": "#47bde855"},
    "comparator":  {"face": "#a847e8", "glow": "#a847e855"},
    "recommender": {"face": "#47e8a0", "glow": "#47e8a055"},
}

AGENTS = [
    {
        "id":    "extractor",
        "name":  "PDF Extractor",
        "sub":   "Agent 1",
        "icon":  "📄",
        "tools": ["pdfplumber (local)", "Regex heuristics", "OpenRouter LLM (opt.)"],
        "input": "PDF Batch",
        "output": "Structured\nContacts JSON",
    },
    {
        "id":    "fetcher",
        "name":  "Compass Fetcher",
        "sub":   "Agent 2",
        "icon":  "🧭",
        "tools": ["pandas / openpyxl", "Column normalization", "Fuzzy name index"],
        "input": "Excel CRM Export",
        "output": "CRM Record\nIndex",
    },
    {
        "id":    "comparator",
        "name":  "Diff Analyst",
        "sub":   "Agent 3",
        "icon":  "🔍",
        "tools": ["SequenceMatcher", "Field similarity", "Status classifier"],
        "input": "Contacts +\nCRM Index",
        "output": "Diff Report\n(per contact)",
    },
    {
        "id":    "recommender",
        "name":  "Update Advisor",
        "sub":   "Agent 4",
        "icon":  "🤖",
        "tools": ["Rule engine", "Severity scorer", "OpenRouter LLM (opt.)"],
        "input": "Diff Report",
        "output": "Action Items\n+ Export",
    },
]


def draw_rounded_rect(ax, x, y, w, h, radius=0.3, color="#1a1a2a", alpha=1.0, zorder=1):
    fancy = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={radius}",
        linewidth=0, facecolor=color, alpha=alpha, zorder=zorder,
    )
    ax.add_patch(fancy)
    return fancy


def draw_agent_card(ax, cx, cy, agent, w=3.2, h=4.8):
    col = AGENT_COLORS[agent["id"]]

    # Shadow / glow
    glow = FancyBboxPatch(
        (cx - w/2 - 0.08, cy - h/2 - 0.08), w + 0.16, h + 0.16,
        boxstyle="round,pad=0,rounding_size=0.35",
        linewidth=0, facecolor=col["glow"], zorder=2,
    )
    ax.add_patch(glow)

    # Card body
    body = FancyBboxPatch(
        (cx - w/2, cy - h/2), w, h,
        boxstyle="round,pad=0,rounding_size=0.28",
        linewidth=1.5, edgecolor=col["face"], facecolor="#0e0e18", zorder=3,
    )
    ax.add_patch(body)

    # Top color bar
    bar = FancyBboxPatch(
        (cx - w/2, cy + h/2 - 0.55), w, 0.55,
        boxstyle="round,pad=0,rounding_size=0.28",
        linewidth=0, facecolor=col["face"], zorder=4,
    )
    ax.add_patch(bar)

    # Sub-label (Agent N)
    ax.text(cx - w/2 + 0.18, cy + h/2 - 0.3, agent["sub"],
            fontsize=7, color="#00000088", fontfamily="monospace",
            va="center", ha="left", zorder=5, fontstyle="italic")

    # Agent name
    ax.text(cx, cy + h/2 - 0.28, agent["name"],
            fontsize=10, color="#ffffff", fontfamily="monospace",
            va="center", ha="center", fontweight="bold", zorder=5)

    # Tools list
    tool_y = cy + h/2 - 1.0
    ax.text(cx, tool_y, "TOOLS", fontsize=6.5, color=col["face"],
            va="top", ha="center", fontfamily="monospace",
            fontweight="bold", zorder=5)
    for i, tool in enumerate(agent["tools"]):
        ax.text(cx - w/2 + 0.22, tool_y - 0.35 - i*0.42, f"▸ {tool}",
                fontsize=7.5, color="#aaaacc", va="top", ha="left",
                fontfamily="monospace", zorder=5)

    # Input / Output chips
    for label, val, ypos, c in [
        ("IN",  agent["input"],  cy - h/2 + 1.05, "#334"),
        ("OUT", agent["output"], cy - h/2 + 0.1,  "#133"),
    ]:
        chip = FancyBboxPatch(
            (cx - w/2 + 0.18, ypos), w - 0.36, 0.72,
            boxstyle="round,pad=0,rounding_size=0.12",
            linewidth=0.8,
            edgecolor=col["face"] + "55",
            facecolor=c, zorder=4,
        )
        ax.add_patch(chip)
        ax.text(cx - w/2 + 0.30, ypos + 0.62, label,
                fontsize=5.5, color=col["face"], va="top",
                fontfamily="monospace", fontweight="bold", zorder=5)
        ax.text(cx, ypos + 0.36, val,
                fontsize=7, color="#cccccc", va="center", ha="center",
                fontfamily="monospace", zorder=5)


def draw_arrow(ax, x1, y1, x2, y2, color="#444466", label=""):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(
            arrowstyle="-|>",
            color=color, lw=1.8,
            connectionstyle="arc3,rad=0.0",
        ),
        zorder=6,
    )
    if label:
        mx, my = (x1+x2)/2, (y1+y2)/2
        ax.text(mx, my + 0.22, label,
                fontsize=7, color=color, ha="center", va="bottom",
                fontfamily="monospace",
                bbox=dict(facecolor=BG, edgecolor="none", pad=1),
                zorder=7)


def generate_architecture_diagram(output_path: str = "assets/architecture.png"):
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    fig_w, fig_h = 18, 11
    fig, ax = plt.subplots(figsize=(fig_w, fig_h))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, fig_w)
    ax.set_ylim(0, fig_h)
    ax.axis("off")

    # ── Title ──────────────────────────────────────────────────────────────────
    ax.text(fig_w/2, fig_h - 0.55,
            "Compass Contact Reconciler — Multiagent Architecture",
            fontsize=16, color="#ffffff", ha="center", va="top",
            fontfamily="monospace", fontweight="bold", zorder=10)
    ax.text(fig_w/2, fig_h - 1.05,
            "PDF Batch  ↔  Compass CRM Excel  ·  Local extraction · OpenRouter LLM (optional)",
            fontsize=9, color="#555577", ha="center", va="top",
            fontfamily="monospace", zorder=10)

    # ── Input sources ──────────────────────────────────────────────────────────
    src_y = 7.2
    for lbl, x, col in [
        ("[PDF] PDF Batch\n(Sales Contacts)", 1.8, "#e8c547"),
        ("[XLS] Excel Export\n(Compass CRM)",  5.1, "#47bde8"),
    ]:
        chip = FancyBboxPatch((x - 1.2, src_y - 0.5), 2.4, 1.0,
                              boxstyle="round,pad=0,rounding_size=0.18",
                              linewidth=1.2, edgecolor=col+"99",
                              facecolor="#11111f", zorder=3)
        ax.add_patch(chip)
        ax.text(x, src_y, lbl, fontsize=8.5, color=col, ha="center",
                va="center", fontfamily="monospace", fontweight="bold", zorder=4)

    # ── Four agent cards (horizontal) ─────────────────────────────────────────
    card_w, card_h = 3.2, 4.8
    card_y = 3.5  # center y
    spacing = 4.3
    start_x = 2.3

    positions = []
    for i, agent in enumerate(AGENTS):
        cx = start_x + i * spacing
        cy = card_y
        positions.append((cx, cy))
        draw_agent_card(ax, cx, cy, agent, card_w, card_h)

    # ── Arrows between cards ──────────────────────────────────────────────────
    colors = ["#e8c547", "#47bde8", "#a847e8"]
    labels = ["contacts\nJSON", "index\nlookup", "diff\nreport"]
    for i in range(len(positions) - 1):
        x1 = positions[i][0]   + card_w/2
        x2 = positions[i+1][0] - card_w/2
        y  = card_y
        draw_arrow(ax, x1, y, x2, y, color=colors[i], label=labels[i])

    # ── Input arrows from sources to agents 1 & 2 ─────────────────────────────
    draw_arrow(ax, 1.8, src_y - 0.5, positions[0][0] - 0.1, card_y + card_h/2,
               color="#e8c54799")
    draw_arrow(ax, 5.1, src_y - 0.5, positions[1][0] - 0.1, card_y + card_h/2,
               color="#47bde899")

    # ── Output from Agent 4 ───────────────────────────────────────────────────
    out_x = positions[-1][0] + card_w/2 + 0.15
    out_y = card_y
    draw_arrow(ax, out_x, out_y, out_x + 1.0, out_y, color="#47e8a0")
    chip = FancyBboxPatch((out_x + 1.0, out_y - 0.52), 2.1, 1.04,
                          boxstyle="round,pad=0,rounding_size=0.15",
                          linewidth=1.2, edgecolor="#47e8a099",
                          facecolor="#0d1f17", zorder=3)
    ax.add_patch(chip)
    ax.text(out_x + 2.05, out_y,
            "[RPT] Report\n+ Excel Export",
            fontsize=8.5, color="#47e8a0", ha="center", va="center",
            fontfamily="monospace", fontweight="bold", zorder=4)

    # ── Bottom legend ──────────────────────────────────────────────────────────
    legend_items = [
        ("■", "#e8c547", "Match"),
        ("■", "#47bde8", "Partial"),
        ("■", "#a847e8", "Mismatch"),
        ("■", "#47e8a0", "Recommendation"),
        ("—", "#555577", "Data flow"),
    ]
    lx = 1.5
    for sym, col, lbl in legend_items:
        ax.text(lx, 0.45, sym, fontsize=11, color=col, ha="left",
                fontfamily="monospace", zorder=10)
        ax.text(lx + 0.35, 0.45, lbl, fontsize=8, color="#667",
                ha="left", va="center", fontfamily="monospace", zorder=10)
        lx += 2.4

    # ── Orchestrator band ─────────────────────────────────────────────────────
    orch = FancyBboxPatch((0.4, 0.85), fig_w - 0.8, 7.3,
                          boxstyle="round,pad=0,rounding_size=0.4",
                          linewidth=1, edgecolor="#1e1e3a",
                          facecolor="#ffffff08", zorder=0)
    ax.add_patch(orch)
    ax.text(0.75, 8.22, "ORCHESTRATOR  (Python QThread — sequential pipeline)",
            fontsize=7.5, color="#333355", fontfamily="monospace",
            va="bottom", zorder=1)

    plt.tight_layout(pad=0.2)
    plt.savefig(output_path, dpi=150, bbox_inches="tight",
                facecolor=BG, edgecolor="none")
    plt.close()
    return output_path


if __name__ == "__main__":
    path = generate_architecture_diagram("assets/architecture.png")
    print(f"Saved: {path}")
