#!/usr/bin/env python3
"""Generate crisp Light Editorial Matplotlib charts for data_card segments."""

from __future__ import annotations

from pathlib import Path
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def render_data_chart(
    headline: str,
    points: list[str],
    out_png: Path,
    chapter: str = "REAL MATH",
) -> Path | None:
    """Parse numeric pairs from bullet points and render a light-editorial Matplotlib bar chart."""
    labels: list[str] = []
    values: list[float] = []

    for pt in points[:5]:
        m = re.search(r"([0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?)", pt)
        if not m:
            continue
        num = float(m.group(1).replace(",", ""))
        # Skip pure years like 2012, 2023, 2026 if they are the only number
        if 1900 <= num <= 2035 and ":" not in pt and "|" not in pt:
            continue
        clean_lbl = re.sub(r"\s+", " ", pt).strip()[:38]
        labels.append(clean_lbl)
        values.append(num)

    if len(labels) < 2:
        return None

    fig, ax = plt.subplots(figsize=(10.5, 5.2), dpi=150)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#F8F7F3")

    colors = ["#DC2626" if i == 0 else "#334155" for i in range(len(labels))]
    y_pos = list(range(len(labels)))[::-1]
    bars = ax.barh(y_pos, values, color=colors, height=0.55, edgecolor="#111827", linewidth=0.8)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=12, fontweight="bold", color="#111827")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#CBD5E1")
    ax.spines["bottom"].set_color("#CBD5E1")
    ax.tick_params(axis="x", colors="#475569", labelsize=11)
    ax.grid(axis="x", linestyle="--", alpha=0.45, color="#CBD5E1")

    max_v = max(values) if values else 1.0
    ax.set_xlim(0, max_v * 1.22)
    for bar, val in zip(bars, values):
        txt = f"{val:,.2f}" if val % 1 else f"{int(val):,}"
        ax.text(
            bar.get_width() + max_v * 0.02,
            bar.get_y() + bar.get_height() / 2,
            txt,
            va="center",
            fontsize=12,
            fontweight="bold",
            color="#111827",
        )

    ax.set_title(f"{chapter.upper()}  •  {headline}", loc="left", fontsize=14, fontweight="bold", color="#DC2626", pad=14)
    plt.tight_layout()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, facecolor=fig.get_facecolor())
    plt.close(fig)
    return out_png
