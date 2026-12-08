#!/usr/bin/env python3
"""
build_pdf.py
Generates professional PDF and DOCX versions of the Shiptivitas feature
recommendations document.

Run from repository root:
    analytics/.venv/bin/python3 analytics/scripts/build_pdf.py
"""
import os, sys, csv, io, textwrap
from datetime import date

try:
    from fpdf import FPDF, XPos, YPos
    from PIL import Image
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
    from docx import Document
    from docx.shared import Pt, Cm, RGBColor, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
    import docx.opc.constants
except ImportError as e:
    sys.exit(f"Missing: {e}\nRun: analytics/.venv/bin/pip install fpdf2 python-docx matplotlib pillow")

# ── Paths ────────────────────────────────────────────────────────────────────
REPO   = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHARTS = os.path.join(REPO, "analytics", "charts")
TMP    = os.path.join(REPO, "analytics", "scripts", "_tmp_pdf")
os.makedirs(TMP, exist_ok=True)

PDF_OUT  = os.path.expanduser("~/Desktop/shiptivitas-feature-recommendations.pdf")
DOCX_OUT = os.path.expanduser("~/Desktop/shiptivitas-feature-recommendations.docx")

RELEASE  = "2018-06-02"
TODAY    = date.today().isoformat()

# ── Colour palette ───────────────────────────────────────────────────────────
NAVY    = (44,  62,  80)
ORANGE  = (232,119, 59)
GREEN   = (46, 204,113)
RED     = (231, 76, 60)
AMBER   = (243,156, 18)
LGREY   = (236,240,241)
MGREY   = (127,140,141)
DGREY   = (52,  73,  94)
WHITE   = (255,255,255)

def rgb_hex(r, g, b):
    return f"#{r:02x}{g:02x}{b:02x}"

# ===========================================================================
# WIREFRAME RENDERING -- produce PNG for each feature wireframe
# ===========================================================================

def _kb_card(ax, x, y, w, h, title, sub="", accent=None):
    """Draw a Kanban card rectangle."""
    fc = "#FFFFFF"
    ec = "#D5DBDB"
    lw = 1.0
    if accent:
        ec = accent
        lw = 2.5
    rect = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.01",
                           facecolor=fc, edgecolor=ec, linewidth=lw)
    ax.add_patch(rect)
    ax.text(x + 0.015, y + h - 0.025, title,
            fontsize=6.5, va="top", ha="left", color="#2C3E50",
            fontweight="bold", wrap=True,
            bbox=dict(boxstyle="square,pad=0", facecolor="none", edgecolor="none"))
    if sub:
        ax.text(x + 0.015, y + 0.018, sub,
                fontsize=5.0, va="bottom", ha="left", color=accent or "#7F8C8D")

def _kb_col(ax, x, y, w, h, title, badge_col, badge_txt):
    """Draw a column header + background."""
    # Background
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0",
                                facecolor="#FAFAFA", edgecolor="#BDC3C7", linewidth=0.8))
    # Header
    ax.add_patch(plt.Rectangle((x, y+h-0.065), w, 0.065,
                                facecolor="#ECF0F1", edgecolor="#BDC3C7", linewidth=0.8))
    ax.text(x+0.015, y+h-0.033, title.upper(),
            fontsize=6.5, va="center", ha="left", color="#2C3E50", fontweight="bold")
    # Badge
    bx = x+w-0.055
    by = y+h-0.048
    ax.add_patch(FancyBboxPatch((bx, by), 0.045, 0.028,
                                boxstyle="round,pad=0.005",
                                facecolor=badge_col+"22", edgecolor=badge_col, linewidth=0.8))
    ax.text(bx+0.0225, by+0.014, badge_txt,
            fontsize=5.5, va="center", ha="center", color=badge_col, fontweight="bold")

def wireframe_stall_alerts():
    """Wireframe 1: Stall Alerts on Kanban board."""
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    # Top bar
    ax.add_patch(plt.Rectangle((0, 0.88), 1, 0.12, color=rgb_hex(*NAVY)))
    ax.text(0.5, 0.945, "SHIPTIVITAS  --  Kanban Board", color="white",
            ha="center", va="center", fontsize=10, fontweight="bold")
    for xi, col in [(0.025,"#E74C3C"), (0.055,"#F39C12"), (0.085,"#2ECC71")]:
        ax.add_patch(plt.Circle((xi, 0.945), 0.012, color=col))

    # Three columns
    cw, cy, ch = 0.315, 0.0, 0.87
    gaps = [0, 0.0025, 0.005]
    titles   = ["Backlog",    "In Progress",  "Complete"]
    badges   = [("#2980B9","8"), ("#E67E22","6"), ("#27AE60","12")]

    for i, (t, (bc, bn)) in enumerate(zip(titles, badges)):
        cx = i * (cw + 0.0025)
        _kb_col(ax, cx, cy, cw, ch, t, bc, bn)

    # Backlog cards
    _kb_card(ax, 0.01, 0.73, 0.295, 0.08, "Carroll, Lindgren", "Added 3 days ago")
    _kb_card(ax, 0.01, 0.63, 0.295, 0.08, "Russel & Wilderman", "Added 5 days ago")
    _kb_card(ax, 0.01, 0.53, 0.295, 0.08, "Waelchi-Haag", "Added 7 days ago")

    # Stall banner
    ax.add_patch(FancyBboxPatch((0.325, 0.75), 0.295, 0.055,
                                boxstyle="round,pad=0.005",
                                facecolor="#FDEAEA", edgecolor="#E74C3C", linewidth=1.2))
    ax.text(0.4725, 0.778, "[!]  2 cards stalled >7 days -- action needed",
            ha="center", va="center", fontsize=6.0, color="#C0392B", fontweight="bold")

    # In-progress stalled cards
    _kb_card(ax, 0.325, 0.63, 0.295, 0.095,
             "Leuschke Group", "[!] Stalled · 12 days in progress", accent="#E74C3C")
    ax.add_patch(FancyBboxPatch((0.558, 0.676), 0.055, 0.025,
                                boxstyle="round,pad=0.003",
                                facecolor="#FDEAEA", edgecolor="#E74C3C", linewidth=0.8))
    ax.text(0.5855, 0.689, "12 days", ha="center", va="center",
            fontsize=5.0, color="#E74C3C", fontweight="bold")

    _kb_card(ax, 0.325, 0.52, 0.295, 0.095,
             "Jacobson, Mertz & Kiehn", "[!] Stalled · 8 days", accent="#E67E22")
    ax.add_patch(FancyBboxPatch((0.558, 0.567), 0.055, 0.025,
                                boxstyle="round,pad=0.003",
                                facecolor="#FEF5E7", edgecolor="#E67E22", linewidth=0.8))
    ax.text(0.5855, 0.580, "8 days", ha="center", va="center",
            fontsize=5.0, color="#E67E22", fontweight="bold")

    _kb_card(ax, 0.325, 0.42, 0.295, 0.08, "Mayert-Lesch", "In progress · 2 days")

    # Complete cards
    _kb_card(ax, 0.6525, 0.73, 0.295, 0.08, "Kunde Group", "v Completed Jul 7")
    _kb_card(ax, 0.6525, 0.63, 0.295, 0.08, "Luettgen-Kling", "v Completed Jul 5")
    _kb_card(ax, 0.6525, 0.53, 0.295, 0.08, "Sanford Ltd", "v Completed Jul 3")

    # User flow arrow strip
    ax.add_patch(plt.Rectangle((0, 0), 1, 0.095, color="#F8F9FA"))
    ax.axhline(0.095, color="#BDC3C7", linewidth=0.5)
    steps = ["Card ages\n>7 days", "Banner\nappears", "User sees\nalert", "User moves\ncard", "Banner\nclears"]
    colors = [NAVY, DGREY, DGREY, DGREY, GREEN]
    for si, (step, col) in enumerate(zip(steps, colors)):
        sx = 0.1 + si * 0.195
        ax.add_patch(FancyBboxPatch((sx-0.075, 0.008), 0.14, 0.072,
                                    boxstyle="round,pad=0.005",
                                    facecolor=rgb_hex(*col)+"22",
                                    edgecolor=rgb_hex(*col), linewidth=1.0))
        ax.text(sx-0.005, 0.044, f"{si+1}", ha="center", va="center",
                fontsize=7, fontweight="bold", color=rgb_hex(*col))
        ax.text(sx+0.025, 0.044, step, ha="center", va="center",
                fontsize=5.5, color="#2C3E50", multialignment="center")
        if si < 4:
            ax.annotate("", xy=(sx+0.12, 0.044), xytext=(sx+0.07, 0.044),
                        arrowprops=dict(arrowstyle="->", color="#95A5A6", lw=1.2))

    fig.tight_layout(pad=0)
    path = os.path.join(TMP, "wf1_stall_alerts.png")
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path

def wireframe_daily_digest():
    """Wireframe 2: Daily Digest notification panel."""
    fig, (axL, axR) = plt.subplots(1, 2, figsize=(8.5, 4.2),
                                   gridspec_kw={"width_ratios": [1, 1.3]})
    fig.patch.set_facecolor("white")

    # ── Left: Digest card ──────────────────────────────────────────────────
    axL.set_xlim(0, 1); axL.set_ylim(0, 1)
    axL.axis("off")
    axL.set_title("In-App / Email Digest", fontsize=9, fontweight="bold",
                  color=rgb_hex(*DGREY), pad=6)

    card_x, card_w = 0.08, 0.84
    # Header bar
    axL.add_patch(FancyBboxPatch((card_x, 0.78), card_w, 0.17,
                                 boxstyle="round,pad=0.01",
                                 facecolor=rgb_hex(*NAVY), edgecolor="none"))
    axL.text(card_x+card_w/2, 0.87, "Your Shiptivitas Summary",
             ha="center", va="center", fontsize=7.5, color="white", fontweight="bold")
    axL.text(card_x+card_w/2, 0.805, "Thursday, 12 July 2018",
             ha="center", va="center", fontsize=6.5, color="#BDC3C7")

    # Section backgrounds
    sections = [
        (0.57, 0.20, "[OK] Completed This Week", GREEN,
         ["Kunde Group -- marked complete Jul 10",
          "Luettgen-Kling -- marked complete Jul 11"]),
        (0.35, 0.21, "⏳  In Progress  (3 cards)", AMBER,
         ["Leuschke Group -- [!] 12 days",
          "Jacobson, Mertz -- 8 days",
          "Mayert-Lesch -- 2 days"]),
        (0.17, 0.17, "[>] Suggested Next: Top Backlog", (41,128,185),
         ["Carroll, Lindgren -- Priority 1 in backlog"]),
    ]
    for sy, sh, label, lc, items in sections:
        axL.add_patch(FancyBboxPatch((card_x, sy), card_w, sh,
                                     boxstyle="square,pad=0",
                                     facecolor="white", edgecolor="#ECF0F1", linewidth=0.8))
        axL.text(card_x+0.025, sy+sh-0.025, label, fontsize=5.8, va="top",
                 color=rgb_hex(*lc), fontweight="bold")
        for ii, item in enumerate(items):
            axL.text(card_x+0.055, sy+sh-0.058-(ii*0.045), f"- {item}",
                     fontsize=5.2, va="top", color="#2C3E50")

    # CTA button
    axL.add_patch(FancyBboxPatch((card_x, 0.03), card_w, 0.11,
                                 boxstyle="round,pad=0.005",
                                 facecolor=rgb_hex(*ORANGE), edgecolor="none"))
    axL.text(card_x+card_w/2, 0.085, "Open My Board  ->",
             ha="center", va="center", fontsize=8, color="white", fontweight="bold")

    # ── Right: User flow ───────────────────────────────────────────────────
    axR.set_xlim(0, 1); axR.set_ylim(0, 1)
    axR.axis("off")
    axR.set_title("User Flow", fontsize=9, fontweight="bold",
                  color=rgb_hex(*DGREY), pad=6)

    flow_steps = [
        (NAVY,  "1", "Nightly Job", "7 am query on\ncard_change_history"),
        (DGREY, "2", "Digest Built", "Personalised\nsummary assembled"),
        (AMBER, "3", "Notification", "Email delivered\n+ in-app badge"),
        (DGREY, "4", "User Reads", "Opens email\nor in-app panel"),
        (GREEN, "5", "Return Visit", "Clicks CTA ->\nboard opens = DAU"),
    ]
    bx, bw, bh = 0.08, 0.84, 0.13
    for fi, (col, num, title, desc) in enumerate(flow_steps):
        by = 0.82 - fi * 0.165
        axR.add_patch(FancyBboxPatch((bx, by), bw, bh,
                                     boxstyle="round,pad=0.008",
                                     facecolor=rgb_hex(*col)+"18",
                                     edgecolor=rgb_hex(*col), linewidth=1.2))
        # Number circle
        axR.add_patch(plt.Circle((bx+0.065, by+bh/2), 0.038,
                                 color=rgb_hex(*col), zorder=3))
        axR.text(bx+0.065, by+bh/2, num, ha="center", va="center",
                 fontsize=8, color="white", fontweight="bold", zorder=4)
        axR.text(bx+0.14, by+bh*0.72, title,
                 fontsize=7, va="center", color=rgb_hex(*col), fontweight="bold")
        axR.text(bx+0.14, by+bh*0.28, desc,
                 fontsize=5.5, va="center", color="#2C3E50", multialignment="left")
        if fi < 4:
            axR.annotate("", xy=(bx+bw/2, by-0.012), xytext=(bx+bw/2, by+0.005),
                         arrowprops=dict(arrowstyle="->", color="#95A5A6", lw=1.2))

    fig.tight_layout(pad=0.5)
    path = os.path.join(TMP, "wf2_daily_digest.png")
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path

def wireframe_triage_mode():
    """Wireframe 3: Backlog Triage Mode."""
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    # App top bar
    ax.add_patch(plt.Rectangle((0, 0.88), 1, 0.12, color=rgb_hex(*NAVY)))
    ax.text(0.42, 0.945, "SHIPTIVITAS  --  Kanban Board", color="white",
            ha="center", va="center", fontsize=10, fontweight="bold")
    for xi, col in [(0.025,"#E74C3C"), (0.055,"#F39C12"), (0.085,"#2ECC71")]:
        ax.add_patch(plt.Circle((xi, 0.945), 0.012, color=col))
    # Triage toggle button
    ax.add_patch(FancyBboxPatch((0.73, 0.918), 0.24, 0.044,
                                boxstyle="round,pad=0.005",
                                facecolor=rgb_hex(*ORANGE), edgecolor="none"))
    ax.text(0.85, 0.940, "⚙  Triage Mode: ON",
            ha="center", va="center", fontsize=7, color="white", fontweight="bold")

    # Wide backlog column
    bw = 0.44
    _kb_col(ax, 0.0, 0.0, bw, 0.87, "Backlog", "#2980B9", "8")

    # Triage toolbar
    ax.add_patch(plt.Rectangle((0.0, 0.795), bw, 0.038, color="#ECF0F1"))
    ax.text(0.015, 0.814, "Sort:", fontsize=5.5, va="center", color="#34495E")
    for bi, (lbl, active) in enumerate([("Priority",True),("Due Date",False),("Age",False)]):
        bx2 = 0.065 + bi * 0.09
        fc = rgb_hex(*NAVY) if active else "white"
        tc = "white"       if active else "#2C3E50"
        ax.add_patch(FancyBboxPatch((bx2, 0.800), 0.078, 0.028,
                                    boxstyle="round,pad=0.003",
                                    facecolor=fc, edgecolor="#BDC3C7", linewidth=0.6))
        ax.text(bx2+0.039, 0.814, lbl, ha="center", va="center",
                fontsize=5.0, color=tc)
    ax.text(0.345, 0.814, "Archive Selected (0)",
            fontsize=5.0, va="center", color="#E74C3C", ha="center")

    # Triage cards
    priority_data = [
        ("Carroll, Lindgren & Schoen", "Added 3 days ago", "#E74C3C", "[H] High"),
        ("Russel & Wilderman",         "Added 5 days ago", "#F39C12", "[M] Med"),
        ("Waelchi-Haag (archived)",    "Archived Jul 10",  "#BDC3C7", None),
        ("Mayert-Lesch",               "No priority set",  "#BDC3C7", "-- Set --"),
    ]
    for ci, (name, sub, ac, pri) in enumerate(priority_data):
        cy2 = 0.72 - ci * 0.105
        alpha = 0.4 if "archived" in name.lower() else 1.0
        ax.add_patch(FancyBboxPatch((0.01, cy2), bw-0.02, 0.085,
                                    boxstyle="round,pad=0.005",
                                    facecolor="white", edgecolor=ac, linewidth=1.0,
                                    alpha=alpha))
        # checkbox
        ax.add_patch(FancyBboxPatch((0.02, cy2+0.028), 0.022, 0.028,
                                    boxstyle="round,pad=0.002",
                                    facecolor="white", edgecolor="#BDC3C7", linewidth=0.8,
                                    alpha=alpha))
        # title
        style = {"s":name,"fontsize":6.0,"va":"center","color":"#2C3E50",
                 "fontweight":"bold","alpha":alpha}
        ax.text(0.055, cy2+0.055, **style)
        ax.text(0.055, cy2+0.022, sub, fontsize=5.0, va="center",
                color=ac, alpha=alpha)
        # priority badge or restore
        if pri is None:
            ax.text(bw-0.025, cy2+0.042, "Restore",
                    fontsize=5.0, va="center", ha="right", color="#27AE60", alpha=alpha)
        else:
            ax.add_patch(FancyBboxPatch((bw-0.085, cy2+0.027), 0.07, 0.028,
                                        boxstyle="round,pad=0.003",
                                        facecolor=ac+"22", edgecolor=ac, linewidth=0.6))
            ax.text(bw-0.05, cy2+0.041, pri, ha="center", va="center",
                    fontsize=5.0, color=ac)
            # archive btn
            ax.add_patch(FancyBboxPatch((bw-0.085, cy2+0.002), 0.07, 0.022,
                                        boxstyle="round,pad=0.002",
                                        facecolor="white", edgecolor="#E74C3C", linewidth=0.6))
            ax.text(bw-0.05, cy2+0.013, "Archive", ha="center", va="center",
                    fontsize=4.8, color="#E74C3C")

    # Normal in-progress column
    cw2 = 0.265
    _kb_col(ax, 0.455, 0.0, cw2, 0.87, "In Progress", "#E67E22", "4")
    _kb_card(ax, 0.465, 0.73, cw2-0.02, 0.085, "Leuschke Group", "🔴 High · 12 days", accent="#E74C3C")
    _kb_card(ax, 0.465, 0.63, cw2-0.02, 0.085, "Jacobson, Mertz", "🟡 Med · 8 days", accent="#F39C12")

    # Complete column
    _kb_col(ax, 0.735, 0.0, 0.265, 0.87, "Complete", "#27AE60", "12")
    _kb_card(ax, 0.745, 0.73, 0.245, 0.085, "Kunde Group", "v Completed Jul 7")
    _kb_card(ax, 0.745, 0.63, 0.245, 0.085, "Luettgen-Kling", "v Completed Jul 5")

    # User flow strip
    ax.add_patch(plt.Rectangle((0, 0), 1, 0.095, color="#F8F9FA"))
    ax.axhline(0.095, color="#BDC3C7", linewidth=0.5)
    steps2 = ["Enable\nTriage", "Sort by\nPriority", "Assign\nLabels", "Archive\nStale Cards", "Cleaner\nBacklog"]
    colors2 = [ORANGE, NAVY, AMBER, RED, GREEN]
    for si, (step, col) in enumerate(zip(steps2, colors2)):
        sx = 0.1 + si * 0.195
        ax.add_patch(FancyBboxPatch((sx-0.075, 0.008), 0.14, 0.072,
                                    boxstyle="round,pad=0.005",
                                    facecolor=rgb_hex(*col)+"22",
                                    edgecolor=rgb_hex(*col), linewidth=1.0))
        ax.text(sx-0.005, 0.044, f"{si+1}", ha="center", va="center",
                fontsize=7, fontweight="bold", color=rgb_hex(*col))
        ax.text(sx+0.025, 0.044, step, ha="center", va="center",
                fontsize=5.5, color="#2C3E50", multialignment="center")
        if si < 4:
            ax.annotate("", xy=(sx+0.12, 0.044), xytext=(sx+0.07, 0.044),
                        arrowprops=dict(arrowstyle="->", color="#95A5A6", lw=1.2))

    fig.tight_layout(pad=0)
    path = os.path.join(TMP, "wf3_triage_mode.png")
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path

# ===========================================================================
# PDF GENERATION using fpdf2
# ===========================================================================

class ShiptivitasPDF(FPDF):
    MARGIN = 18
    COL_W  = 174  # 210 - 2*18

    def __init__(self):
        super().__init__("P", "mm", "A4")
        self.set_margins(self.MARGIN, self.MARGIN, self.MARGIN)
        self.set_auto_page_break(auto=True, margin=22)
        self._page_num = 0
        self._section_color = NAVY

    # ── Header / Footer ─────────────────────────────────────────────────────
    def header(self):
        if self.page_no() == 1:
            return
        self.set_fill_color(*NAVY)
        self.rect(0, 0, 210, 10, "F")
        self.set_font("Helvetica", "B", 7)
        self.set_text_color(*WHITE)
        self.set_y(2.5)
        self.cell(0, 5, "Shiptivitas -- Feature Recommendations  |  Arteja Grier", align="L")
        self.cell(0, 5, f"Task 3 -- {TODAY}", align="R")
        self.set_text_color(0, 0, 0)
        self.ln(10)

    def footer(self):
        self.set_y(-14)
        self.set_draw_color(*LGREY)
        self.set_line_width(0.3)
        self.line(self.MARGIN, self.get_y(), 210-self.MARGIN, self.get_y())
        self.set_font("Helvetica", "", 7)
        self.set_text_color(*MGREY)
        self.cell(0, 8, "Start Up Y -- Software Engineering Virtual Job Simulation  |  Forage / Y Combinator",
                  align="L")
        self.set_text_color(*MGREY)
        self.cell(0, 8, f"Page {self.page_no()}", align="R")

    # ── Helpers ─────────────────────────────────────────────────────────────
    def h1(self, txt):
        self.set_font("Helvetica", "B", 20)
        self.set_text_color(*NAVY)
        self.cell(0, 10, txt, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(2)

    def h2(self, txt, color=None):
        col = color or ORANGE
        self.set_fill_color(*col)
        self.rect(self.MARGIN, self.get_y(), 4, 7, "F")
        self.set_x(self.MARGIN + 7)
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(*NAVY)
        self.cell(self.COL_W - 7, 7, txt, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(3)

    def h3(self, txt, color=None):
        col = color or DGREY
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(*col)
        self.cell(0, 6, txt, new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    def body(self, txt, indent=0):
        self.set_font("Helvetica", "", 9.5)
        self.set_text_color(30, 30, 30)
        self.set_x(self.MARGIN + indent)
        self.multi_cell(self.COL_W - indent, 5.2, txt)
        self.ln(1)

    def bullet(self, txt, indent=4):
        self.set_font("Helvetica", "", 9.5)
        self.set_text_color(30, 30, 30)
        self.set_x(self.MARGIN + indent)
        self.cell(5, 5.2, "-")
        self.set_x(self.MARGIN + indent + 5)
        self.multi_cell(self.COL_W - indent - 5, 5.2, txt)

    def rule(self, color=LGREY):
        self.set_draw_color(*color)
        self.set_line_width(0.3)
        self.line(self.MARGIN, self.get_y(), 210-self.MARGIN, self.get_y())
        self.ln(4)

    def spacer(self, h=4):
        self.ln(h)

    def kpi_row(self, items):
        """items: list of (value, label, color)"""
        n   = len(items)
        bw  = (self.COL_W - (n-1)*4) / n
        bh  = 18
        bx0 = self.MARGIN
        by  = self.get_y()
        for i, (val, lbl, col) in enumerate(items):
            bx = bx0 + i*(bw+4)
            self.set_fill_color(*col)
            self.set_draw_color(*LGREY)
            self.set_line_width(0.3)
            self.rect(bx, by, bw, bh, "FD")
            self.set_font("Helvetica", "B", 14)
            self.set_text_color(*WHITE)
            self.set_xy(bx, by+2)
            self.cell(bw, 8, str(val), align="C")
            self.set_font("Helvetica", "", 7)
            self.set_text_color(*LGREY)
            self.set_xy(bx, by+10)
            self.cell(bw, 6, lbl, align="C")
        self.set_y(by + bh + 4)
        self.set_text_color(0, 0, 0)

    def label_cell(self, label, value, lw=42):
        """Key: Value row in a two-column layout."""
        self.set_font("Helvetica", "B", 8.5)
        self.set_text_color(*MGREY)
        self.set_x(self.MARGIN)
        self.cell(lw, 5.5, label.upper())
        self.set_font("Helvetica", "", 9.5)
        self.set_text_color(30, 30, 30)
        self.multi_cell(self.COL_W - lw, 5.5, value)
        self.ln(0.5)

    def section_banner(self, number, title, subtitle, color):
        """Full-width colored banner for each feature section."""
        bh = 24
        by = self.get_y()
        self.set_fill_color(*color)
        self.rect(0, by, 210, bh, "F")
        self.set_font("Helvetica", "B", 7)
        self.set_text_color(*WHITE)
        self.set_xy(self.MARGIN, by+3)
        self.cell(0, 5, f"FEATURE {number} OF 3")
        self.set_font("Helvetica", "B", 14)
        self.set_xy(self.MARGIN, by+9)
        self.cell(0, 7, title)
        self.set_font("Helvetica", "", 8.5)
        self.set_xy(self.MARGIN, by+17)
        self.cell(0, 5, subtitle)
        self.set_y(by + bh + 5)
        self.set_text_color(0, 0, 0)

    def insert_image_centered(self, path, max_w=160):
        """Insert PNG centered on page, scaled to max_w mm."""
        with Image.open(path) as im:
            wpx, hpx = im.size
        ratio = min(max_w / wpx * 3.7795, 80 / hpx * 3.7795)  # 1px ≈ 0.2646mm
        wm = wpx * ratio / 3.7795
        hm = hpx * ratio / 3.7795
        x  = (210 - wm) / 2
        self.image(path, x=x, y=self.get_y(), w=wm)
        self.set_y(self.get_y() + hm + 3)

    def priority_table(self):
        headers = ["Dimension", "Stall Alerts #1", "Daily Digest #2", "Triage Mode #3"]
        rows = [
            ("Evidence strength",        "High",          "Medium",          "High"),
            ("Expected DAU impact",       "Medium",        "High",            "Low-Medium"),
            ("Engineering complexity",    "Medium",        "Medium",          "Low"),
            ("Schema changes required",   "Minimal",       "Moderate",        "Minimal"),
            ("Measurement feasibility",   "High",          "High",            "High"),
            ("Overall priority",          "1st *",         "2nd",             "3rd"),
        ]
        col_w = [60, 38, 38, 38]
        # Header row
        self.set_fill_color(*NAVY)
        self.set_font("Helvetica", "B", 8)
        self.set_text_color(*WHITE)
        self.set_x(self.MARGIN)
        for txt, cw in zip(headers, col_w):
            self.cell(cw, 7, txt, border=0, fill=True, align="C")
        self.ln()
        # Data rows
        priority_colors = {
            "1st *": GREEN, "2nd": AMBER, "3rd": (127,140,141)
        }
        for ri, row in enumerate(rows):
            is_last = ri == len(rows)-1
            self.set_fill_color(*(LGREY if ri%2==0 else WHITE))
            self.set_x(self.MARGIN)
            for ci, (txt, cw) in enumerate(zip(row, col_w)):
                bg = LGREY if ri%2==0 else WHITE
                if is_last and ci > 0:
                    bg = priority_colors.get(txt, bg)
                    self.set_text_color(*WHITE)
                    self.set_font("Helvetica", "B", 8.5)
                else:
                    self.set_text_color(30, 30, 30)
                    self.set_font("Helvetica", "B" if ci==0 else "", 8.5)
                self.set_fill_color(*bg)
                self.cell(cw, 6.5, txt, border="B", fill=True,
                          align="L" if ci==0 else "C")
            self.ln()
        self.set_text_color(0, 0, 0)
        self.spacer(5)


# ─────────────────────────────────────────────────────────────────────────────
def build_pdf(wf_paths):
    pdf = ShiptivitasPDF()

    # == COVER PAGE ==========================================================
    pdf.add_page()
    # Full-height navy header
    pdf.set_fill_color(*NAVY)
    pdf.rect(0, 0, 210, 90, "F")
    # Orange accent stripe
    pdf.set_fill_color(*ORANGE)
    pdf.rect(0, 90, 210, 4, "F")

    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(*ORANGE)
    pdf.set_xy(18, 22)
    pdf.cell(0, 7, "START UP Y  --  SOFTWARE ENGINEERING VIRTUAL JOB SIMULATION")
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(*(180,180,200))
    pdf.set_xy(18, 30)
    pdf.cell(0, 6, "Task 3: Data & Product Analytics  |  Forage / Y Combinator")

    pdf.set_font("Helvetica", "B", 26)
    pdf.set_text_color(*WHITE)
    pdf.set_xy(18, 44)
    pdf.cell(0, 12, "Three Actionable")
    pdf.set_xy(18, 57)
    pdf.cell(0, 12, "Product Recommendations")

    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(*ORANGE)
    pdf.set_xy(18, 73)
    pdf.cell(0, 6, "Shiptivitas Kanban Feature -- Post-Release Analytics")

    # Author block
    pdf.set_text_color(30, 30, 30)
    pdf.set_xy(18, 102)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, "Arteja Grier")
    pdf.set_font("Helvetica", "", 9)
    pdf.set_xy(18, 110)
    pdf.cell(0, 6, f"Analysis date: {TODAY}  |  Feature release: {RELEASE}")
    pdf.set_xy(18, 117)
    pdf.cell(0, 6, "Branch: feature/product-analytics  |  artejagrier/-shiptivitas-3")

    # KPI summary
    pdf.set_y(132)
    pdf.h2("Key Findings at a Glance", color=ORANGE)
    pdf.kpi_row([
        ("+225%", "DAU increase\npost-release", NAVY),
        ("3.63->11.80", "Avg DAU/day\nbefore->after", DGREY),
        ("29%", "Cards stuck\nin-progress", RED),
        ("19%", "Backlog cards\nnever touched", AMBER),
        ("103", "Total task\ncompletions", GREEN),
    ])
    pdf.spacer(2)
    pdf.set_font("Helvetica", "I", 8.5)
    pdf.set_text_color(*MGREY)
    pdf.multi_cell(pdf.COL_W, 5,
        "Data source: shiptivity.db (SQLite 3)  |  Observation window: 2018-02-03 to 2019-02-01  |  "
        "100 registered users  |  200 cards  |  4,060 login events")
    pdf.spacer(4)

    # Executive summary
    pdf.set_text_color(30, 30, 30)
    pdf.h2("Executive Summary", color=ORANGE)
    pdf.body(
        "Following the release of the Kanban Board feature on 2018-06-02, Shiptivitas recorded a +225% "
        "increase in average daily active users -- from 3.63 DAU/day before release to 11.80 DAU/day "
        "after. While this represents a substantial engagement uplift, two workflow bottlenecks emerged "
        "in the post-release data: 29% of cards are stuck in the in-progress column, and 19% of cards "
        "have never been moved from the backlog. These patterns, together with a DAU plateau from "
        "Q3 2018 onward, motivate the three feature proposals below."
    )
    pdf.set_font("Helvetica", "I", 8.5)
    pdf.set_text_color(*RED)
    pdf.multi_cell(pdf.COL_W, 5,
        "Limitation: The original 15% completion hypothesis cannot be evaluated -- the card_change_history "
        "table begins on the release date itself, so no pre-release status change baseline exists.")
    pdf.set_text_color(30, 30, 30)

    # == CHARTS PAGE =========================================================
    pdf.add_page()
    pdf.h2("Supporting Charts")
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(*MGREY)
    pdf.cell(0, 5, "Generated from actual shiptivity.db data. No values fabricated.",
             new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.spacer(2)

    for chart_file, caption in [
        ("daily_active_users.png",
         "Figure 1 -- Daily Active Users before and after Kanban release (UTC)"),
        ("before_after_comparison.png",
         "Figure 2 -- Average DAU: Before vs After comparison"),
        ("card_status_changes.png",
         "Figure 3 -- Daily card status changes by transition type"),
    ]:
        path = os.path.join(CHARTS, chart_file)
        if os.path.exists(path):
            pdf.set_text_color(30, 30, 30)
            pdf.insert_image_centered(path, max_w=165)
            pdf.set_font("Helvetica", "I", 7.5)
            pdf.set_text_color(*MGREY)
            pdf.set_x(pdf.MARGIN)
            pdf.cell(pdf.COL_W, 5, caption, align="C",
                     new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            pdf.spacer(4)

    # == FEATURE 1 ===========================================================
    pdf.add_page()
    pdf.section_banner("1", "Smart Stall Alerts",
                       "Automatic Needs Attention banner for cards stuck in In Progress",
                       NAVY)
    pdf.label_cell("Feature Type:", "In-app notification + card highlighting")
    pdf.label_cell("Priority:", "1st (highest) of three recommendations")
    pdf.label_cell("Complexity:", "Medium -- no schema changes required")
    pdf.spacer(4)
    pdf.rule()

    pdf.h3("Hypothesis", color=NAVY)
    pdf.body(
        "If users receive an automatic alert when a card has remained in in-progress status beyond "
        "a configurable threshold (default: 7 days), then the percentage of in-progress cards that "
        "advance to complete within the next 14 days will increase. Users who act on stall alerts "
        "will also show higher return-visit rates, raising daily active users among the cohort of "
        "users who have cards in flight."
    )

    pdf.h3("What the Feature Is", color=NAVY)
    pdf.body("A configurable stall detection system built entirely on top of the existing Kanban board:")
    for item in [
        "Monitors how long each card has been in in-progress status using card_change_history",
        "Surfaces stalled cards in a \"Needs Attention\" banner at the top of the In Progress column",
        "Highlights stalled cards with a colored age badge (e.g. 12 days)",
        "Sends an optional email or push notification to the responsible user",
        "Allows users to set a custom deadline per card (optional extension)",
        "Does not force any action -- it surfaces information, users decide what to do",
    ]:
        pdf.bullet(item)
    pdf.spacer(2)

    pdf.h3("Supporting Evidence", color=NAVY)
    pdf.kpi_row([
        ("58",    "Cards stuck\nin-progress (29%)", RED),
        ("67",    "Days before\nfirst completion", AMBER),
        ("103",   "Total completions\npost-release", GREEN),
        ("37%",   "Current in-progress\n-> complete rate", NAVY),
    ])
    for item in [
        "58 of 200 cards (29%) are currently in in-progress -- a persistent stall that is not an edge case",
        "The first status change was recorded on 2018-06-28; the first completion was not until 2018-09-03 -- a 67-day gap before the product started producing completions",
        "Only 103 of the 167 cards moved to in-progress ever reached complete (62% completion rate from in-progress)",
        "5 cards were reopened from complete back to in-progress, indicating some freight tasks require ongoing management",
        "Day-of-week activity is nearly uniform (Saturday slightly lower) -- alerts sent any day of the week will reach active users",
    ]:
        pdf.bullet(item)
    pdf.spacer(2)

    pdf.h3("Expected Impact", color=NAVY)
    pdf.body(
        "Primary metric: Reduction in the number of cards stuck in in-progress for more than 7 days. "
        "A 30% resolution rate from alert-triggered actions would yield approximately 17 additional "
        "completions -- a material improvement in freight throughput."
    )
    pdf.body(
        "Secondary metric: Increase in DAU among users who have stalled cards. "
        "Alert-triggered return visits would appear in the login_history table and "
        "be measurable within 30 days of launch."
    )
    pdf.body(
        "Note: The original 15% completion hypothesis could not be verified due to the absence of "
        "pre-release status change data. This feature creates the conditions to measure a comparable "
        "hypothesis going forward with a proper before/after baseline."
    )

    pdf.h3("Success Metrics", color=NAVY)
    for item in [
        "Reduction in median time between in-progress entry and exit (complete or backlog)",
        "Increase in in-progress -> complete rate (baseline: 103/167 = 62% of cards started)",
        "DAU uplift attributable to alert-triggered sessions (login events within 1 hour of alert)",
        "Stall alert action rate: percentage of sent alerts that result in a card move within 48 hours",
    ]:
        pdf.bullet(item)
    pdf.spacer(2)

    pdf.h3("Wireframe", color=NAVY)
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(*MGREY)
    pdf.body("Low-fidelity concept. Cards with an orange badge have been in-progress for >7 days. "
             "The red banner appears at the top of the In Progress column before users begin their session.")
    pdf.set_text_color(30, 30, 30)
    pdf.insert_image_centered(wf_paths[0], max_w=170)

    # == FEATURE 2 ===========================================================
    pdf.add_page()
    pdf.section_banner("2", "Daily Digest",
                       "Personalised morning productivity summary with direct board link",
                       DGREY)
    pdf.label_cell("Feature Type:", "Email / in-app notification -- personalised summary")
    pdf.label_cell("Priority:", "2nd of three recommendations")
    pdf.label_cell("Complexity:", "Medium -- requires user->card ownership model (new schema field)")
    pdf.spacer(4)
    pdf.rule()

    pdf.h3("Hypothesis", color=DGREY)
    pdf.body(
        "If users receive a personalised daily summary showing their completed cards, current in-progress "
        "cards with elapsed time, and a suggested next backlog item, then daily return visits will "
        "increase -- raising average DAU by at least 10% within 60 days of launch. Users who see their "
        "own progress summarised are more likely to return to continue work, particularly during the "
        "DAU plateau observed from Q3 2018 onward."
    )

    pdf.h3("What the Feature Is", color=DGREY)
    pdf.body("A morning email or in-app notification delivered at 07:00 (user local time) containing:")
    for item in [
        "Completions this week -- celebratory display of cards the user marked complete",
        "In-progress cards -- listed with days elapsed, stalled cards highlighted",
        "Suggested next action -- top priority item from the user's backlog",
        "Optional: team activity -- how many cards the whole team completed today",
        "CTA button: \"Open My Board\" -- links directly back to the Kanban board",
    ]:
        pdf.bullet(item)
    pdf.body(
        "All content is generated from existing card_change_history and card data. "
        "No new data collection is required beyond a user->card ownership association."
    )
    pdf.spacer(2)

    pdf.h3("Supporting Evidence", color=DGREY)
    pdf.kpi_row([
        ("38",    "Backlog cards\nnever touched (19%)", AMBER),
        ("11.80", "Avg DAU after\nrelease (plateau)", NAVY),
        ("0.42",  "Completions\nper day avg", GREEN),
        ("7",     "Days/week of\nnear-uniform activity", DGREY),
    ])
    for item in [
        "DAU stabilised at 11-13 from July 2018 onward with no sustained upward trend -- indicating the platform needs a re-engagement driver",
        "38 cards (19%) were created and never moved from backlog -- a \"here's what's waiting\" prompt directly addresses this abandoned work",
        "103 completions over ~8 months = 0.42 completions per day -- below the potential for a 100-user platform",
        "Login activity is nearly uniform across all 7 days of the week -- a morning digest will reach users on any day, including weekends",
        "DAU trended slightly downward from Q4 2018 through January 2019, confirming the need for an active re-engagement mechanism",
    ]:
        pdf.bullet(item)
    pdf.spacer(2)

    pdf.h3("Expected Impact", color=DGREY)
    pdf.body(
        "Primary metric: Increase in average daily active users beyond the current plateau of 11-13 "
        "DAU/day. A 10% improvement would bring average DAU to approximately 13-14/day."
    )
    pdf.body(
        "Proposed A/B test: Send the digest to 50% of users randomly. Measure the 30-day average "
        "DAU and card-move rate difference between the digest cohort and the control cohort. "
        "This design cleanly separates the feature's effect from organic growth."
    )
    pdf.body(
        "Implementation prerequisite: The current schema has no user->card ownership mapping. "
        "A new owner_id column on the card table (or a card_assignment table) must be added "
        "before personalised digest content can be generated."
    )

    pdf.h3("Success Metrics", color=DGREY)
    for item in [
        "DAU: 30-day average in digest cohort vs control cohort",
        "WAU (Weekly Active Users): change before vs after digest launch",
        "Card completion rate: completions per active user per day",
        "Email open rate / in-app digest interaction rate (adoption indicator)",
        "Backlog engagement: change in never-touched backlog card count over 60 days",
    ]:
        pdf.bullet(item)
    pdf.spacer(2)

    pdf.h3("Wireframe", color=DGREY)
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(*MGREY)
    pdf.body("Left: in-app digest panel showing completions, in-progress cards, and suggested next action. "
             "Right: five-step user flow from nightly job to return visit counted as DAU.")
    pdf.set_text_color(30, 30, 30)
    pdf.insert_image_centered(wf_paths[1], max_w=170)

    # == FEATURE 3 ===========================================================
    pdf.add_page()
    pdf.section_banner("3", "Backlog Triage Mode",
                       "Inline priority scoring, sort controls, and quick-archive for stale cards",
                       (41,128,185))
    pdf.label_cell("Feature Type:", "UI enhancement -- Triage Mode toggle on backlog column")
    pdf.label_cell("Priority:", "3rd of three recommendations")
    pdf.label_cell("Complexity:", "Low -- minimal schema changes, reversible (soft-delete)")
    pdf.spacer(4)
    pdf.rule()

    pdf.h3("Hypothesis", color=(41,128,185))
    pdf.body(
        "If users can assign a priority score (High / Medium / Low) and quickly archive irrelevant "
        "backlog cards, then the signal-to-noise ratio of the backlog column will improve. This will "
        "reduce the number of never-touched backlog cards (currently 38 of 200 = 19%) and increase "
        "the backlog -> in-progress transition rate, as users spend less time parsing a cluttered "
        "list and more time acting on high-priority items."
    )

    pdf.h3("What the Feature Is", color=(41,128,185))
    pdf.body("A \"Triage Mode\" toggle in the board header that activates extended controls in the backlog column:")
    for item in [
        "Priority badge -- assign High / Medium / Low to each card via an inline dropdown",
        "Sort controls -- sort backlog by priority, due date, or age (toggled via toolbar buttons)",
        "Bulk-archive -- select multiple cards with checkboxes; click \"Archive Selected\"",
        "Soft-delete -- archived cards move to a hidden \"Archived\" state; restorable any time",
        "Visual hierarchy -- High priority cards show a red left-border; Medium shows amber; Low shows green",
        "Existing drag-and-drop reordering is preserved; Triage Mode adds to, not replaces, current UX",
    ]:
        pdf.bullet(item)
    pdf.spacer(2)

    pdf.h3("Supporting Evidence", color=(41,128,185))
    pdf.kpi_row([
        ("38",    "Cards never moved\nfrom backlog (19%)", AMBER),
        ("167",   "backlog->in-progress\ntransitions", NAVY),
        ("33",    "Cards created but\nnot yet started", DGREY),
        ("51.5%", "Overall card\ncompletion rate", GREEN),
    ])
    for item in [
        "38 of 200 cards (19%) have never been moved -- persistent dead-weight that creates visual clutter and may obscure high-priority items",
        "167 of 200 cards (83.5%) were picked up from backlog at least once -- the 16.5% gap represents cards that were created and abandoned",
        "200 cards created, only 103 completed (51.5%) -- triage can improve routing of the remaining 97 cards currently sitting unresolved",
        "DAU plateau partially attributable to low-signal backlog: users with a cluttered, low-value backlog have less reason to return",
        "The fix is low-risk: archived cards are soft-deleted (a boolean flag or new status value), not permanently removed",
    ]:
        pdf.bullet(item)
    pdf.spacer(2)

    pdf.h3("Expected Impact", color=(41,128,185))
    pdf.body(
        "Primary metric: Reduction in never-touched backlog cards within 30 days of feature launch. "
        "A 50% reduction would clear approximately 19 abandoned cards from the active view."
    )
    pdf.body(
        "Secondary metric: Increase in backlog -> in-progress transition rate. Users who see a "
        "clearly prioritised, signal-rich backlog are more likely to pick up the next card rather "
        "than close the app. This indirectly supports DAU by increasing the perceived value of "
        "each board visit."
    )

    pdf.h3("Success Metrics", color=(41,128,185))
    for item in [
        "Percentage of never-touched backlog cards reduced within 30 days of launch",
        "backlog -> in-progress transition rate: change before vs after launch",
        "Archive actions per active user per week (adoption indicator)",
        "Priority assignment rate: percentage of backlog cards that have a priority set within 14 days",
        "Overall card completion rate change over 60 days",
    ]:
        pdf.bullet(item)
    pdf.spacer(2)

    pdf.h3("Wireframe", color=(41,128,185))
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(*MGREY)
    pdf.body("Backlog column in Triage Mode (expanded, left). The In Progress and Complete columns "
             "remain unchanged. Priority dropdowns and archive buttons are inline on each card. "
             "The archived card is shown with reduced opacity and a Restore option.")
    pdf.set_text_color(30, 30, 30)
    pdf.insert_image_centered(wf_paths[2], max_w=170)

    # == PRIORITISATION & CONCLUSION =========================================
    pdf.add_page()
    pdf.h2("Feature Prioritisation Matrix", color=ORANGE)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(30, 30, 30)
    pdf.body(
        "All three features are supported by quantitative evidence from the actual shiptivity.db dataset. "
        "The matrix below rates each feature across five dimensions using qualitative assessment grounded "
        "in the available data. No customer feedback or support tickets were present in the repository."
    )
    pdf.spacer(3)
    pdf.priority_table()

    pdf.h3("Recommendation: Start with Smart Stall Alerts", color=NAVY)
    pdf.body(
        "Smart Stall Alerts is the highest-priority feature because: (1) the evidence is strongest -- "
        "58 stuck cards and a 67-day completion gap are directly observable in the data; "
        "(2) implementation requires no schema changes; (3) results are measurable within 30 days; "
        "and (4) it directly addresses the most visible failure mode in the product -- work entering "
        "the pipeline and never resolving."
    )
    pdf.body(
        "The Daily Digest should be designed in parallel with Stall Alerts and launched once the "
        "user->card ownership model is implemented. It carries the highest potential DAU impact of "
        "the three features but requires a schema prerequisite."
    )
    pdf.body(
        "Backlog Triage Mode is the simplest to build and directly removes friction. It is a strong "
        "candidate for the sprint immediately following Stall Alerts, requiring only a minimal schema "
        "change and a straightforward frontend addition."
    )
    pdf.spacer(4)
    pdf.rule(color=ORANGE)

    pdf.h2("Data & Methodology Notes", color=ORANGE)
    pdf.label_cell("Database:", "SQLite 3 -- shiptivity.db (read-only; unmodified)")
    pdf.label_cell("Observation window:", "2018-02-03 to 2019-02-01 (363 calendar days)")
    pdf.label_cell("Active user definition:",
                   "Distinct user_id per calendar day in login_history (UTC)")
    pdf.label_cell("Status change method:",
                   "Only card_change_history rows where oldStatus IS NOT NULL AND != '' "
                   "(200 creation events excluded)")
    pdf.label_cell("15% hypothesis:",
                   "CANNOT be verified -- card_change_history starts on release date; "
                   "no pre-release completion baseline exists")
    pdf.label_cell("Customer feedback:",
                   "No feedback, support tickets, or qualitative data in repository. "
                   "All recommendations based on quantitative behavioural signals only.")
    pdf.label_cell("Automated tests:",
                   "48/48 passing -- analytics/tests/test_analytics.py")
    pdf.label_cell("Reproducibility:",
                   "All results generated by executable SQL in analytics/queries/. "
                   "Re-run: sqlite3 -csv -header shiptivity.db < analytics/queries/<file>.sql")

    pdf.output(PDF_OUT)
    print(f"PDF saved: {PDF_OUT}  ({os.path.getsize(PDF_OUT)//1024} KB)")


# ===========================================================================
# DOCX GENERATION
# ===========================================================================

def set_cell_bg(cell, r, g, b):
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd  = OxmlElement("w:shd")
    shd.set(qn("w:fill"), f"{r:02x}{g:02x}{b:02x}")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:val"),   "clear")
    tcPr.append(shd)

def docx_heading(doc, text, level, rgb):
    p = doc.add_heading(text, level=level)
    for run in p.runs:
        run.font.color.rgb = RGBColor(*rgb)
    return p

def docx_add_image(doc, path, width_cm=15.0):
    if os.path.exists(path):
        doc.add_picture(path, width=Cm(width_cm))
        last = doc.paragraphs[-1]
        last.alignment = WD_ALIGN_PARAGRAPH.CENTER

def build_docx(wf_paths):
    doc = Document()

    # Page margins
    for section in doc.sections:
        section.top_margin    = Cm(2.0)
        section.bottom_margin = Cm(2.0)
        section.left_margin   = Cm(2.5)
        section.right_margin  = Cm(2.5)

    # ── Cover / Title ────────────────────────────────────────────────────────
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("START UP Y -- SOFTWARE ENGINEERING VIRTUAL JOB SIMULATION")
    run.font.size  = Pt(9)
    run.font.bold  = True
    run.font.color.rgb = RGBColor(*ORANGE)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("Task 3: Data & Product Analytics  |  Forage / Y Combinator")
    run.font.size  = Pt(9)
    run.font.color.rgb = RGBColor(*MGREY)

    doc.add_paragraph()
    h = doc.add_heading("Three Actionable Product Recommendations", 0)
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in h.runs:
        run.font.color.rgb = RGBColor(*NAVY)
        run.font.size = Pt(22)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("Shiptivitas -- Kanban Feature Post-Release Analytics")
    run.font.size = Pt(11)
    run.font.bold = True
    run.font.color.rgb = RGBColor(*ORANGE)

    doc.add_paragraph()
    t = doc.add_table(rows=2, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    for r, (k, v) in enumerate([("Author", "Arteja Grier"),
                                 ("Date",   TODAY)]):
        t.cell(r, 0).text = k
        t.cell(r, 1).text = v
        t.cell(r, 0).paragraphs[0].runs[0].font.bold = True
    doc.add_paragraph()

    # ── Executive Summary ────────────────────────────────────────────────────
    docx_heading(doc, "Executive Summary", 1, NAVY)
    doc.add_paragraph(
        "Following the release of the Kanban Board feature on 2018-06-02, Shiptivitas recorded a "
        "+225% increase in average daily active users -- from 3.63 DAU/day before release to "
        "11.80 DAU/day after. Two workflow bottlenecks emerged in the post-release data: 29% of "
        "cards are stuck in in-progress, and 19% of cards have never been moved from backlog. "
        "These patterns motivate the three feature proposals below."
    )
    p = doc.add_paragraph(
        "Limitation: The original 15% completion hypothesis cannot be evaluated -- card_change_history "
        "begins on the release date itself, so no pre-release status change baseline exists."
    )
    for run in p.runs:
        run.font.italic = True
        run.font.color.rgb = RGBColor(*RED)

    # ── Charts ───────────────────────────────────────────────────────────────
    docx_heading(doc, "Supporting Charts", 1, NAVY)
    for chart_file, caption in [
        ("daily_active_users.png",    "Figure 1 -- Daily Active Users before and after Kanban release"),
        ("before_after_comparison.png","Figure 2 -- Average DAU: Before vs After comparison"),
        ("card_status_changes.png",   "Figure 3 -- Daily card status changes by transition type"),
    ]:
        path = os.path.join(CHARTS, chart_file)
        docx_add_image(doc, path, width_cm=14.0)
        p = doc.add_paragraph(caption)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in p.runs:
            run.font.italic = True
            run.font.size   = Pt(8)
            run.font.color.rgb = RGBColor(*MGREY)
        doc.add_paragraph()

    # ── Helper for feature sections ──────────────────────────────────────────
    def feature_section(num, title, subtitle, color, items):
        doc.add_page_break()
        p = doc.add_paragraph()
        run = p.add_run(f"FEATURE {num} OF 3")
        run.font.size  = Pt(8)
        run.font.bold  = True
        run.font.color.rgb = RGBColor(*MGREY)

        docx_heading(doc, title, 1, color)
        p = doc.add_paragraph(subtitle)
        for run in p.runs:
            run.font.italic = True
            run.font.color.rgb = RGBColor(*MGREY)
        doc.add_paragraph()

        sections_data = [
            ("Hypothesis",        items["hypothesis"]),
            ("What the Feature Is", items["what"]),
            ("Supporting Evidence", items["evidence"]),
            ("Expected Impact",    items["impact"]),
            ("Success Metrics",    items["metrics"]),
        ]
        for heading_txt, content in sections_data:
            docx_heading(doc, heading_txt, 2, color)
            if isinstance(content, str):
                doc.add_paragraph(content)
            elif isinstance(content, list):
                for bullet in content:
                    p = doc.add_paragraph(bullet, style="List Bullet")
            doc.add_paragraph()

        docx_heading(doc, "Wireframe", 2, color)
        p = doc.add_paragraph(items["wf_caption"])
        for run in p.runs:
            run.font.italic = True
            run.font.size   = Pt(8)
            run.font.color.rgb = RGBColor(*MGREY)
        docx_add_image(doc, items["wf_path"], width_cm=14.0)

    # ── Feature 1 ────────────────────────────────────────────────────────────
    feature_section(1, "Smart Stall Alerts",
        "Automatic Needs Attention banner for cards stuck in In Progress",
        NAVY,
        {
            "hypothesis": (
                "If users receive an automatic alert when a card has remained in in-progress "
                "status beyond a configurable threshold (default: 7 days), then the percentage "
                "of in-progress cards that advance to complete within the next 14 days will increase. "
                "Users who act on stall alerts will also show higher return-visit rates, raising "
                "daily active users among the cohort of users who have cards in flight."
            ),
            "what": [
                "Monitors how long each card has been in in-progress status using card_change_history",
                "Surfaces stalled cards in a \"Needs Attention\" banner at the top of the In Progress column",
                "Highlights stalled cards with a colored age badge (e.g. \"12 days\")",
                "Sends optional email or push notification to the responsible user",
                "Allows configurable threshold per user (default: 7 days)",
                "Does not force action -- it surfaces information only",
            ],
            "evidence": [
                "58 of 200 cards (29%) are currently stuck in in-progress -- not an edge case",
                "First status change: 2018-06-28. First completion: 2018-09-03 -- a 67-day gap",
                "Only 103 of the 167 cards moved to in-progress ever reached complete (62%)",
                "5 cards were reopened from complete back to in-progress",
                "Day-of-week activity is nearly uniform -- alerts actionable any day",
            ],
            "impact": (
                "Primary: Reduce stuck in-progress cards (58, 29%). A 30% resolution rate = ~17 "
                "additional completions. Secondary: Increase return-visit DAU among users with "
                "stalled cards. Measurable within 30 days of launch."
            ),
            "metrics": [
                "Reduction in median time between in-progress entry and exit",
                "Increase in in-progress -> complete rate (baseline: 62% from in-progress)",
                "DAU uplift from alert-triggered login sessions",
                "Alert action rate: % of alerts resulting in a card move within 48 hours",
            ],
            "wf_caption": "Kanban board in stall-alert state: red banner + age badges on stalled cards. User flow: card ages -> banner appears -> user acts -> banner clears.",
            "wf_path": wf_paths[0],
        }
    )

    # ── Feature 2 ────────────────────────────────────────────────────────────
    feature_section(2, "Daily Digest",
        'Personalised morning productivity summary with direct board link',
        DGREY,
        {
            "hypothesis": (
                "If users receive a personalised daily summary showing their completed cards, "
                "current in-progress cards with elapsed time, and a suggested next backlog item, "
                "then daily return visits will increase -- raising average DAU by at least 10% "
                "within 60 days of launch."
            ),
            "what": [
                "Morning email or in-app notification delivered at 07:00 user local time",
                "Completions this week -- celebratory display of cards marked complete",
                "In-progress cards -- listed with days elapsed; stalled cards highlighted",
                "Suggested next action -- top priority item from the user's backlog",
                "Team activity (optional) -- how many cards the team completed today",
                "CTA button: \"Open My Board\" -- links directly to the Kanban board",
            ],
            "evidence": [
                "DAU stabilised at 11-13 from July 2018 onward -- no sustained upward trend",
                "38 cards (19%) created and never moved from backlog -- abandoned work awaiting re-engagement",
                "103 completions over ~8 months = 0.42 completions per day -- below platform potential",
                "Login activity is nearly uniform across 7 days per week -- digest reachable any day",
                "DAU trended slightly downward from Q4 2018, confirming need for active re-engagement",
            ],
            "impact": (
                "Primary: Increase average DAU beyond the current plateau of 11-13/day. "
                "A 10% improvement brings average DAU to ~13-14/day. "
                "Proposed A/B test: 50% of users receive digest; measure 30-day DAU and card-move "
                "rate difference. Prerequisite: user->card ownership model (new schema field)."
            ),
            "metrics": [
                "DAU: 30-day average -- digest cohort vs control cohort",
                "WAU (Weekly Active Users) change before vs after launch",
                "Card completion rate: completions per active user per day",
                "Email open rate / in-app digest interaction rate",
                "Change in never-touched backlog card count over 60 days",
            ],
            "wf_caption": "Left: in-app digest panel (completions, in-progress, suggested next). Right: five-step user flow from nightly job to return visit counted as DAU.",
            "wf_path": wf_paths[1],
        }
    )

    # ── Feature 3 ────────────────────────────────────────────────────────────
    feature_section(3, "Backlog Triage Mode",
        'Inline priority scoring, sort controls, and quick-archive for stale cards',
        (41, 128, 185),
        {
            "hypothesis": (
                "If users can assign a priority score (High / Medium / Low) and quickly archive "
                "irrelevant backlog cards, then the signal-to-noise ratio of the backlog column "
                "will improve, reducing never-touched backlog cards (currently 19%) and increasing "
                "the backlog -> in-progress transition rate within 30 days of launch."
            ),
            "what": [
                "\"Triage Mode\" toggle in the board header activates extended backlog controls",
                "Priority badge: assign High / Medium / Low via inline dropdown per card",
                "Sort controls: sort backlog by priority, due date, or age",
                "Bulk-archive: select cards with checkboxes; click \"Archive Selected\"",
                "Soft-delete: archived cards move to hidden state, restorable any time",
                "Existing drag-and-drop reordering is fully preserved",
            ],
            "evidence": [
                "38 of 200 cards (19%) have never been moved -- persistent dead-weight in the backlog",
                "167 of 200 cards (83.5%) picked up from backlog -- the 16.5% gap represents abandoned work",
                "200 cards created, 103 completed (51.5%) -- triage improves routing of remaining 97",
                "Users with cluttered, low-signal backlogs have less reason to return daily",
                "Fix is low-risk: archived cards are soft-deleted, not permanently removed",
            ],
            "impact": (
                "Primary: Reduce never-touched backlog cards from 38/200 (19%) within 30 days. "
                "A 50% reduction clears ~19 abandoned cards. "
                "Secondary: Increase backlog -> in-progress transition rate. Lowest complexity "
                "of the three features -- minimal schema changes required."
            ),
            "metrics": [
                "% of never-touched backlog cards reduced within 30 days of launch",
                "backlog -> in-progress transition rate change before vs after",
                "Archive actions per active user per week (adoption indicator)",
                "Priority assignment rate: % of backlog cards with priority set within 14 days",
            ],
            "wf_caption": "Backlog column in Triage Mode (left, expanded). Priority dropdowns and archive buttons are inline. Archived card shown with reduced opacity and Restore option.",
            "wf_path": wf_paths[2],
        }
    )

    # ── Prioritisation ───────────────────────────────────────────────────────
    doc.add_page_break()
    docx_heading(doc, "Feature Prioritisation Matrix", 1, NAVY)
    headers = ["Dimension", "Stall Alerts #1", "Daily Digest #2", "Triage Mode #3"]
    rows_data = [
        ("Evidence strength",      "High",     "Medium",  "High"),
        ("Expected DAU impact",    "Medium",   "High",    "Low-Medium"),
        ("Engineering complexity", "Medium",   "Medium",  "Low"),
        ("Schema changes",         "Minimal",  "Moderate","Minimal"),
        ("Measurement feasibility","High",     "High",    "High"),
        ("Overall priority",       "1st *",    "2nd",     "3rd"),
    ]
    t = doc.add_table(rows=1+len(rows_data), cols=4)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for ci, h_txt in enumerate(headers):
        cell = t.cell(0, ci)
        cell.text = h_txt
        set_cell_bg(cell, *NAVY)
        cell.paragraphs[0].runs[0].font.color.rgb = RGBColor(255,255,255)
        cell.paragraphs[0].runs[0].font.bold = True
        cell.paragraphs[0].runs[0].font.size = Pt(9)
    priority_bgs = {"1st *": GREEN, "2nd": AMBER, "3rd": MGREY}
    for ri, row in enumerate(rows_data):
        is_last = ri == len(rows_data)-1
        for ci, val in enumerate(row):
            cell = t.cell(ri+1, ci)
            cell.text = val
            if is_last and ci > 0:
                col = priority_bgs.get(val, LGREY)
                set_cell_bg(cell, *col)
                cell.paragraphs[0].runs[0].font.color.rgb = RGBColor(255,255,255)
                cell.paragraphs[0].runs[0].font.bold = True
            elif ri % 2 == 0:
                set_cell_bg(cell, *LGREY)
            cell.paragraphs[0].runs[0].font.size = Pt(9)
    doc.add_paragraph()

    docx_heading(doc, "Recommendation: Start with Smart Stall Alerts", 2, NAVY)
    doc.add_paragraph(
        "Smart Stall Alerts ranks first because the evidence is strongest, it requires no schema "
        "changes, and results are measurable within 30 days. Build the Daily Digest in parallel "
        "(launches after the ownership model is in place). Ship Backlog Triage immediately after "
        "Stall Alerts -- it is the simplest to build and directly removes friction."
    )
    doc.add_paragraph()

    docx_heading(doc, "Methodology & Limitations", 1, NAVY)
    for label, value in [
        ("Database", "SQLite 3 -- shiptivity.db (read-only, unmodified)"),
        ("Observation window", "2018-02-03 to 2019-02-01 (363 calendar days)"),
        ("Active user definition", "COUNT(DISTINCT user_id) per calendar date (UTC) from login_history"),
        ("Status changes", "Only rows where oldStatus IS NOT NULL AND != '' (200 creation events excluded)"),
        ("15% hypothesis", "CANNOT be verified -- no pre-release status change baseline exists"),
        ("Customer feedback", "No feedback or support tickets in repository -- recommendations based on quantitative data only"),
        ("Automated tests", "48/48 passing -- analytics/tests/test_analytics.py"),
    ]:
        p = doc.add_paragraph()
        run = p.add_run(f"{label}: ")
        run.bold = True
        run.font.size = Pt(9.5)
        run2 = p.add_run(value)
        run2.font.size = Pt(9.5)

    doc.save(DOCX_OUT)
    print(f"DOCX saved: {DOCX_OUT}  ({os.path.getsize(DOCX_OUT)//1024} KB)")


# ===========================================================================
if __name__ == "__main__":
    print("Rendering wireframe images...")
    wf1 = wireframe_stall_alerts()
    wf2 = wireframe_daily_digest()
    wf3 = wireframe_triage_mode()
    print(f"  Wireframes: {wf1}, {wf2}, {wf3}")

    print("Building PDF...")
    build_pdf([wf1, wf2, wf3])

    print("Building DOCX...")
    build_docx([wf1, wf2, wf3])

    print("\nDone.")
    print(f"  PDF:  {PDF_OUT}")
    print(f"  DOCX: {DOCX_OUT}")
