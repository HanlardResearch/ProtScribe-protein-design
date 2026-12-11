#!/usr/bin/env python3
"""Draw the two ProtScribe training routes as an English flow diagram (matplotlib).

Route 1 (text only, 4 released checkpoints):
    CPT (~60B tokens) -> SFT 388M rows -> Best@10 SFT -> RL stage 1 (74k) -> RL stage 2 (161k)
Route 2 (wiki + DPLM2 structure codes, 3 released checkpoints):
    CPT 80B tokens -> SFT 42M rows -> RL 161k

Self-checks: no label overflows its box, no two boxes overlap, every glyph exists in the font.
"""
from __future__ import annotations

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.ft2font import FT2Font
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

plt.rcParams["font.family"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "protscribe_two_routes_flow.png")

C1, E1 = "#e8f2e8", "#2f6b2f"     # route 1
C2, E2 = "#fdf0e0", "#96590f"     # route 2
CS, ES = "#e9eff8", "#3f5f95"     # shared
CR, ER = "#f6e9f6", "#6f3d6f"     # legend

fig = plt.figure(figsize=(14.6, 11.0))
ax = fig.add_axes([0, 0, 1, 1])       # data coords == figure fraction
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.axis("off")

LX, RX, BW, BH = 0.255, 0.760, 0.415, 0.112
PAIRS: list[tuple[object, tuple[float, float, float, float]]] = []


def box(x, y, w, h, text, fc, ec, fs=9.2, bold=False, ls="-"):
    ax.add_patch(
        FancyBboxPatch(
            (x - w / 2, y - h / 2), w, h,
            boxstyle="round,pad=0.006,rounding_size=0.010",
            linewidth=1.4, facecolor=fc, edgecolor=ec, linestyle=ls, zorder=2,
        )
    )
    art = ax.text(x, y, text, ha="center", va="center", fontsize=fs, zorder=3,
                  fontweight="bold" if bold else "normal", linespacing=1.55)
    PAIRS.append((art, (x - w / 2, y - h / 2, w, h)))


def arrow(x0, y0, x1, y1, color="#666666", lw=1.5, rad=0.0):
    ax.add_patch(FancyArrowPatch(
        (x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=13, linewidth=lw,
        color=color, connectionstyle=f"arc3,rad={rad}", zorder=1))


ax.text(0.5, 0.977, "ProtScribe: two training routes", ha="center", va="center",
        fontsize=20, fontweight="bold")
ax.text(0.5, 0.942,
        "Route 1 (text only, 4 released): CPT ~60B → SFT 388M rows → Best@10 SFT → RL 74k → RL 161k      "
        "Route 2 (+ structure, 3 released): CPT 80B → SFT 42M rows → RL 161k",
        ha="center", va="center", fontsize=9.6, color="#555555")

box(0.5, 0.874, 0.88, 0.086,
    "TrEMBL 149M → QC → 141M → MMseqs2 (90% id / 90% cov) → 92.71M representatives\n"
    "both routes share this pool; they differ only in whether the rendered corpus carries DPLM2 structure codes",
    CS, ES, fs=10.2)

ax.text(LX, 0.803, "ROUTE 1 · text only", ha="center", va="center",
        fontsize=13, fontweight="bold", color=E1)
ax.text(RX, 0.803, "ROUTE 2 · + structure (wiki + DPLM2 codes)", ha="center", va="center",
        fontsize=13, fontweight="bold", color=E2)
arrow(0.40, 0.831, LX + 0.09, 0.784, color=E1, rad=0.08)
arrow(0.60, 0.831, RX - 0.09, 0.784, color=E2, rad=-0.08)

# ---------------- route 1 ----------------
r1 = [
    (0.722, "1  CPT · continued pretraining (~60B tokens, text)\n"
            "→ π_CPT         ★ ProtScribe-CPT", False),
    (0.594, "2  SFT · 388M rows (description <-> sequence)\n"
            "lr 5e-5 · bs 64 · pack 16k", False),
    (0.466, "3  Best@10 SFT (sample 10, keep the best ProTrek)\n"
            "→ π_SFT         ★ ProtScribe-SFT (top1sft · step 950)", False),
    (0.314, "4  RL stage 1 · 74k samples (retrieval prompts)\n"
            "weakest 30% knowledge points · ProTrek reward · Best@N\n"
            "→ π_RL1         ★ ProtScribe-RL-Stage1 (70k · step 1450)", False),
    (0.172, "5  RL stage 2 · 161k samples (compositional prompts)\n"
            "failure points recombined into new prompts → π_RL2\n"
            "★ ProtScribe-RL-Stage2 (step 3300) · ProTrek 29.18", True),
]
for y, text, bold in r1:
    box(LX, y, BW, BH, text, C1, E1, bold=bold)
for (y0, *_), (y1, *_) in zip(r1, r1[1:]):
    arrow(LX, y0 - BH / 2, LX, y1 + BH / 2, color=E1)

# ---------------- route 2 ----------------
r2 = [
    (0.722, "1  CPT · 80B tokens (wiki: function + sequence + DPLM2 codes)\n"
            "→ π_CPT-SoT     ★ ProtScribe-SoT-CPT (v2.3WikiDplm-1ep)", False),
    (0.594, "2  SFT · 42M rows (structure trace as chain of thought)\n"
            "<protein_structure>(c_t,a_t)…</protein_structure>\n"
            "then <protein>a_1…a_L</protein> → π_SFT-SoT\n"
            "★ ProtScribe-SoT-SFT (SFT-30kStep)", False),
    (0.314, "3  RL · 161k samples (same two-stage recipe)\n"
            "→ π_RL2-SoT     ★ ProtScribe-SoT-RL (step 850)\n"
            "SR 90.61 · pLDDT 74.16 · IPR 75.31 · novelty 39.74 (T=0.2)", False),
]
for y, text, bold in r2:
    box(RX, y, BW, BH, text, C2, E2, bold=bold)
for (y0, *_), (y1, *_) in zip(r2, r2[1:]):
    arrow(RX, y0 - BH / 2, RX, y1 + BH / 2, color=E2)

# dashed stage pairing
for y, lab in [(0.722, "CPT"), (0.594, "SFT"), (0.314, "RL")]:
    ax.plot([LX + BW / 2, RX - BW / 2], [y, y], linestyle=(0, (2, 4)),
            color="#b5b5b5", lw=1.0, zorder=0)
    ax.text(0.5075, y + 0.008, lab, ha="center", va="bottom", fontsize=8.2, color="#9a9a9a")

# legends
box(LX, 0.066, 0.44, 0.062,
    "★ released: ProtScribe-CPT · SFT · RL-Stage1 · RL-Stage2\n(+ PDFBench chain-of-thought variant: ProtScribe-CoT)",
    CR, ER, fs=8.4, ls="--")
arrow(LX, 0.1185, LX, 0.097, color=ER, lw=1.1)
box(RX, 0.066, 0.44, 0.062,
    "★ released: ProtScribe-SoT-CPT · SoT-SFT · SoT-RL\n(huggingface.co/collections/Hanlard/protscribe-9b-protein-design)",
    CR, ER, fs=8.4, ls="--")
arrow(RX, 0.2585, RX, 0.097, color=ER, lw=1.1)

ax.text(0.5, 0.008,
        "74k / 161k are prompts (samples) = optimiser steps 1,450 / 3,300 · route-2 metrics decoded at T=0.2 · "
        "42M rows is about 1/9 of the 388M text rows",
        ha="center", va="bottom", fontsize=7.8, color="#777777")

fig.canvas.draw()
renderer = fig.canvas.get_renderer()
inv = ax.transData.inverted()

bad = 0
for art, (bx, by, bw, bh) in PAIRS:
    tb = art.get_window_extent(renderer=renderer).transformed(inv)
    if tb.width > bw - 0.004 or tb.height > bh - 0.004:
        bad += 1
        print(f"[overflow] w={tb.width:.3f}/{bw:.3f} h={tb.height:.3f}/{bh:.3f} :: "
              f"{art.get_text().splitlines()[0][:60]}")

rects = [r[1] for r in PAIRS]
def _ov(a, b):
    x0, x1 = max(a[0], b[0]), min(a[0] + a[2], b[0] + b[2])
    y0, y1 = max(a[1], b[1]), min(a[1] + a[3], b[1] + b[3])
    return max(0, x1 - x0) * max(0, y1 - y0)
overlaps = sum(1 for i in range(len(rects)) for j in range(i + 1, len(rects)) if _ov(rects[i], rects[j]) > 1e-6)
print(f"checked {len(PAIRS)} boxes: {bad} overflowing, {overlaps} overlapping")

# glyph coverage
font_path = font_manager.findfont(font_manager.FontProperties(family="DejaVu Sans"))
cmap = FT2Font(font_path).get_charmap()
texts = "".join(a.get_text() for a, _ in PAIRS) + "".join(t.get_text() for t in ax.texts)
missing = sorted({c for c in texts if ord(c) > 127 and ord(c) not in cmap})
print("missing glyphs:", missing or "none")

fig.savefig(OUT, dpi=175, bbox_inches="tight", facecolor="white")
print("wrote", OUT)
