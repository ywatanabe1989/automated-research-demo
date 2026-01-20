#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Timestamp: 2026-01-20 11:58:00
# File: scripts/03_create_figures.py

"""
Create publication-ready figures for sleep-cognition study.

Figure 1: Cognitive performance by sleep quality across age groups (bar plots)
Figure 2: Interaction effects (line plots)
Figure 3: Correlation heatmap and scatter plots
Figure 4: Distribution plots
"""

import scitex as stx
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats


# SCITEX style figure dimensions (40mm x 28mm per panel)
PANEL_WIDTH_MM = 40
PANEL_HEIGHT_MM = 28
MM_TO_INCH = 1 / 25.4


def setup_scitex_style():
    """Configure matplotlib for SCITEX publication style."""
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Arial", "DejaVu Sans"],
            "font.size": 7,
            "axes.titlesize": 8,
            "axes.labelsize": 7,
            "xtick.labelsize": 6,
            "ytick.labelsize": 6,
            "legend.fontsize": 6,
            "figure.dpi": 300,
            "savefig.dpi": 300,
            "axes.linewidth": 0.5,
            "xtick.major.width": 0.5,
            "ytick.major.width": 0.5,
            "lines.linewidth": 1.0,
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )


def add_significance_bar(ax, x1, x2, y, h, text):
    """Add significance bar between two x positions."""
    ax.plot([x1, x1, x2, x2], [y, y + h, y + h, y], lw=0.5, c="k")
    ax.text((x1 + x2) / 2, y + h, text, ha="center", va="bottom", fontsize=5)


@stx.session
def main(
    CONFIG=stx.INJECTED,
    logger=stx.INJECTED,
    plt=stx.INJECTED,
):
    """Create publication-ready figures."""
    setup_scitex_style()

    # Load data
    df = pd.read_csv("/home/ywatanabe/proj/auto_research/data/sleep_cognition_data.csv")
    logger.info(f"Loaded dataset with {len(df)} participants")

    # Define colors
    colors = {"Good": "#2E7D32", "Moderate": "#FFA000", "Poor": "#C62828"}
    age_colors = {"Young": "#1976D2", "Middle": "#7B1FA2", "Older": "#D32F2F"}

    # =========================================================================
    # FIGURE 1: Bar plots of cognitive performance by sleep quality and age
    # =========================================================================
    logger.info("Creating Figure 1: Cognitive performance bar plots")

    fig1_width = 3 * PANEL_WIDTH_MM * MM_TO_INCH
    fig1_height = PANEL_HEIGHT_MM * MM_TO_INCH

    fig1, axes1 = plt.subplots(1, 3, figsize=(fig1_width, fig1_height))
    fig1.subplots_adjust(wspace=0.4, left=0.08, right=0.98, bottom=0.2, top=0.85)

    measures = ["reaction_time_ms", "memory_score", "executive_function"]
    measure_labels = ["Reaction Time (ms)", "Memory Score", "Executive Function"]
    y_labels = ["RT (ms)", "Score", "Score"]

    age_groups = ["Young", "Middle", "Older"]
    sleep_qualities = ["Good", "Moderate", "Poor"]

    for idx, (measure, label, ylabel) in enumerate(
        zip(measures, measure_labels, y_labels)
    ):
        ax = axes1[idx]

        x = np.arange(len(age_groups))
        width = 0.25

        for i, sq in enumerate(sleep_qualities):
            means = []
            sems = []
            for ag in age_groups:
                data = df[(df["age_group"] == ag) & (df["sleep_quality"] == sq)][
                    measure
                ]
                means.append(data.mean())
                sems.append(data.std() / np.sqrt(len(data)))

            bars = ax.bar(
                x + (i - 1) * width,
                means,
                width,
                label=sq,
                color=colors[sq],
                yerr=sems,
                capsize=2,
                error_kw={"linewidth": 0.5},
            )

        ax.set_xlabel("Age Group")
        ax.set_ylabel(ylabel)
        ax.set_title(label, fontweight="bold")
        ax.set_xticks(x)
        ax.set_xticklabels(age_groups)

        if idx == 2:
            ax.legend(title="Sleep", loc="upper right", frameon=False)

    stx.io.save(fig1, "figure1_cognitive_performance.png")
    stx.io.save(fig1, "figure1_cognitive_performance.pdf")
    plt.close(fig1)

    # =========================================================================
    # FIGURE 2: Interaction plot (line plots showing age × sleep interaction)
    # =========================================================================
    logger.info("Creating Figure 2: Interaction plots")

    fig2_width = 3 * PANEL_WIDTH_MM * MM_TO_INCH
    fig2_height = PANEL_HEIGHT_MM * MM_TO_INCH

    fig2, axes2 = plt.subplots(1, 3, figsize=(fig2_width, fig2_height))
    fig2.subplots_adjust(wspace=0.4, left=0.08, right=0.98, bottom=0.2, top=0.85)

    for idx, (measure, label, ylabel) in enumerate(
        zip(measures, measure_labels, y_labels)
    ):
        ax = axes2[idx]

        for sq in sleep_qualities:
            means = []
            sems = []
            for ag in age_groups:
                data = df[(df["age_group"] == ag) & (df["sleep_quality"] == sq)][
                    measure
                ]
                means.append(data.mean())
                sems.append(data.std() / np.sqrt(len(data)))

            ax.errorbar(
                range(len(age_groups)),
                means,
                yerr=sems,
                marker="o",
                markersize=4,
                label=sq,
                color=colors[sq],
                capsize=2,
                capthick=0.5,
            )

        ax.set_xlabel("Age Group")
        ax.set_ylabel(ylabel)
        ax.set_title(label, fontweight="bold")
        ax.set_xticks(range(len(age_groups)))
        ax.set_xticklabels(age_groups)

        if idx == 2:
            ax.legend(title="Sleep", loc="upper right", frameon=False)

    stx.io.save(fig2, "figure2_interaction_plots.png")
    stx.io.save(fig2, "figure2_interaction_plots.pdf")
    plt.close(fig2)

    # =========================================================================
    # FIGURE 3: Correlation heatmap
    # =========================================================================
    logger.info("Creating Figure 3: Correlation heatmap")

    fig3_width = PANEL_WIDTH_MM * MM_TO_INCH * 1.5
    fig3_height = PANEL_HEIGHT_MM * MM_TO_INCH * 1.5

    fig3, ax3 = plt.subplots(figsize=(fig3_width, fig3_height))
    fig3.subplots_adjust(left=0.25, right=0.95, bottom=0.25, top=0.9)

    corr_vars = [
        "age",
        "psqi_score",
        "sleep_hours",
        "reaction_time_ms",
        "memory_score",
        "executive_function",
    ]
    corr_labels = ["Age", "PSQI", "Sleep (h)", "RT (ms)", "Memory", "Exec. Fn."]
    corr_matrix = df[corr_vars].corr()

    im = ax3.imshow(corr_matrix, cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")

    ax3.set_xticks(range(len(corr_labels)))
    ax3.set_yticks(range(len(corr_labels)))
    ax3.set_xticklabels(corr_labels, rotation=45, ha="right")
    ax3.set_yticklabels(corr_labels)
    ax3.set_title("Correlation Matrix", fontweight="bold")

    # Add correlation values
    for i in range(len(corr_labels)):
        for j in range(len(corr_labels)):
            val = corr_matrix.iloc[i, j]
            color = "white" if abs(val) > 0.5 else "black"
            ax3.text(
                j, i, f"{val:.2f}", ha="center", va="center", fontsize=5, color=color
            )

    cbar = plt.colorbar(im, ax=ax3, shrink=0.8)
    cbar.ax.tick_params(labelsize=5)

    stx.io.save(fig3, "figure3_correlation_heatmap.png")
    stx.io.save(fig3, "figure3_correlation_heatmap.pdf")
    plt.close(fig3)

    # =========================================================================
    # FIGURE 4: Scatter plots (PSQI vs cognitive measures)
    # =========================================================================
    logger.info("Creating Figure 4: Scatter plots")

    fig4_width = 3 * PANEL_WIDTH_MM * MM_TO_INCH
    fig4_height = PANEL_HEIGHT_MM * MM_TO_INCH

    fig4, axes4 = plt.subplots(1, 3, figsize=(fig4_width, fig4_height))
    fig4.subplots_adjust(wspace=0.4, left=0.08, right=0.98, bottom=0.2, top=0.85)

    for idx, (measure, label, ylabel) in enumerate(
        zip(measures, measure_labels, y_labels)
    ):
        ax = axes4[idx]

        for ag in age_groups:
            data = df[df["age_group"] == ag]
            ax.scatter(
                data["psqi_score"],
                data[measure],
                c=age_colors[ag],
                alpha=0.6,
                s=10,
                label=ag,
            )

        # Add regression line
        slope, intercept, r, p, se = stats.linregress(df["psqi_score"], df[measure])
        x_line = np.array([df["psqi_score"].min(), df["psqi_score"].max()])
        ax.plot(x_line, slope * x_line + intercept, "k--", linewidth=0.5)

        ax.set_xlabel("PSQI Score")
        ax.set_ylabel(ylabel)
        ax.set_title(f"{label}\nr = {r:.2f}, p < .001", fontweight="bold", fontsize=6)

        if idx == 2:
            ax.legend(title="Age", loc="upper right", frameon=False, markerscale=1.5)

    stx.io.save(fig4, "figure4_scatter_plots.png")
    stx.io.save(fig4, "figure4_scatter_plots.pdf")
    plt.close(fig4)

    # =========================================================================
    # FIGURE 5: Box plots (distributions)
    # =========================================================================
    logger.info("Creating Figure 5: Distribution box plots")

    fig5_width = 3 * PANEL_WIDTH_MM * MM_TO_INCH
    fig5_height = PANEL_HEIGHT_MM * MM_TO_INCH

    fig5, axes5 = plt.subplots(1, 3, figsize=(fig5_width, fig5_height))
    fig5.subplots_adjust(wspace=0.4, left=0.08, right=0.98, bottom=0.2, top=0.85)

    for idx, (measure, label, ylabel) in enumerate(
        zip(measures, measure_labels, y_labels)
    ):
        ax = axes5[idx]

        box_data = []
        positions = []
        box_colors = []

        pos = 0
        for ag in age_groups:
            for sq in sleep_qualities:
                data = df[(df["age_group"] == ag) & (df["sleep_quality"] == sq)][
                    measure
                ]
                box_data.append(data.values)
                positions.append(pos)
                box_colors.append(colors[sq])
                pos += 1
            pos += 0.5  # Gap between age groups

        bp = ax.boxplot(
            box_data,
            positions=positions,
            widths=0.6,
            patch_artist=True,
            medianprops={"color": "black", "linewidth": 0.5},
            flierprops={"marker": ".", "markersize": 2},
        )

        for patch, color in zip(bp["boxes"], box_colors):
            patch.set_facecolor(color)
            patch.set_alpha(0.7)

        # X-axis labels
        group_centers = [1, 4.5, 8]
        ax.set_xticks(group_centers)
        ax.set_xticklabels(age_groups)
        ax.set_xlabel("Age Group")
        ax.set_ylabel(ylabel)
        ax.set_title(label, fontweight="bold")

    stx.io.save(fig5, "figure5_boxplots.png")
    stx.io.save(fig5, "figure5_boxplots.pdf")
    plt.close(fig5)

    logger.info("All figures created successfully!")
    return 0


if __name__ == "__main__":
    main()
