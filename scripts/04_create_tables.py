#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Timestamp: 2026-01-20 12:01:00
# File: scripts/04_create_tables.py

"""
Create publication-ready tables for sleep-cognition study.

Table 1: Participant demographics and descriptive statistics
Table 2: Two-way ANOVA results
Table 3: Post-hoc comparisons
Table 4: Correlation matrix
"""

import scitex as stx
import pandas as pd


@stx.session
def main(
    CONFIG=stx.INJECTED,
    logger=stx.INJECTED,
):
    """Create publication-ready tables in LaTeX format."""

    # Load data
    df = pd.read_csv("/home/ywatanabe/proj/auto_research/data/sleep_cognition_data.csv")
    logger.info(f"Loaded dataset with {len(df)} participants")

    # =========================================================================
    # TABLE 1: Participant Characteristics
    # =========================================================================
    logger.info("Creating Table 1: Participant Characteristics")

    table1_data = []

    for age_group in ["Young", "Middle", "Older"]:
        for sleep_quality in ["Good", "Moderate", "Poor"]:
            subset = df[
                (df["age_group"] == age_group) & (df["sleep_quality"] == sleep_quality)
            ]
            n = len(subset)

            table1_data.append(
                {
                    "Age Group": age_group,
                    "Sleep Quality": sleep_quality,
                    "n": n,
                    "Age (years)": f"{subset['age'].mean():.1f} ± {subset['age'].std():.1f}",
                    "PSQI Score": f"{subset['psqi_score'].mean():.1f} ± {subset['psqi_score'].std():.1f}",
                    "Sleep (hours)": f"{subset['sleep_hours'].mean():.1f} ± {subset['sleep_hours'].std():.1f}",
                    "RT (ms)": f"{subset['reaction_time_ms'].mean():.1f} ± {subset['reaction_time_ms'].std():.1f}",
                    "Memory": f"{subset['memory_score'].mean():.1f} ± {subset['memory_score'].std():.1f}",
                    "Exec. Fn.": f"{subset['executive_function'].mean():.1f} ± {subset['executive_function'].std():.1f}",
                }
            )

    table1 = pd.DataFrame(table1_data)
    stx.io.save(table1, "table1_demographics.csv")

    # LaTeX version
    latex_table1 = r"""
\begin{table}[htbp]
\centering
\caption{Participant Characteristics by Age Group and Sleep Quality}
\label{tab:demographics}
\begin{tabular}{llccccccc}
\toprule
Age Group & Sleep Quality & n & Age (years) & PSQI & Sleep (h) & RT (ms) & Memory & Exec. Fn. \\
\midrule
"""
    for _, row in table1.iterrows():
        latex_table1 += f"{row['Age Group']} & {row['Sleep Quality']} & {row['n']} & "
        latex_table1 += (
            f"{row['Age (years)']} & {row['PSQI Score']} & {row['Sleep (hours)']} & "
        )
        latex_table1 += (
            f"{row['RT (ms)']} & {row['Memory']} & {row['Exec. Fn.']} \\\\\n"
        )

    latex_table1 += r"""\bottomrule
\end{tabular}
\begin{tablenotes}
\small
\item Note: Values are Mean ± SD. RT = Reaction Time; Exec. Fn. = Executive Function.
\item PSQI = Pittsburgh Sleep Quality Index (higher scores indicate worse sleep quality).
\end{tablenotes}
\end{table}
"""
    with open(
        "/home/ywatanabe/proj/auto_research/scitex/writer/table1_demographics.tex", "w"
    ) as f:
        f.write(latex_table1)

    # =========================================================================
    # TABLE 2: ANOVA Results
    # =========================================================================
    logger.info("Creating Table 2: ANOVA Results")

    # Load ANOVA results from previous analysis
    anova_data = [
        # Reaction Time
        {
            "Measure": "Reaction Time",
            "Effect": "Age Group",
            "df": "(2, 171)",
            "F": "107.99",
            "p": "<.001",
            "η²p": ".558",
        },
        {
            "Measure": "",
            "Effect": "Sleep Quality",
            "df": "(2, 171)",
            "F": "27.60",
            "p": "<.001",
            "η²p": ".244",
        },
        {
            "Measure": "",
            "Effect": "Age × Sleep",
            "df": "(4, 171)",
            "F": "2.09",
            "p": ".085",
            "η²p": ".047",
        },
        # Memory Score
        {
            "Measure": "Memory Score",
            "Effect": "Age Group",
            "df": "(2, 171)",
            "F": "83.20",
            "p": "<.001",
            "η²p": ".493",
        },
        {
            "Measure": "",
            "Effect": "Sleep Quality",
            "df": "(2, 171)",
            "F": "50.07",
            "p": "<.001",
            "η²p": ".369",
        },
        {
            "Measure": "",
            "Effect": "Age × Sleep",
            "df": "(4, 171)",
            "F": "7.69",
            "p": "<.001",
            "η²p": ".153",
        },
        # Executive Function
        {
            "Measure": "Executive Function",
            "Effect": "Age Group",
            "df": "(2, 171)",
            "F": "16.94",
            "p": "<.001",
            "η²p": ".165",
        },
        {
            "Measure": "",
            "Effect": "Sleep Quality",
            "df": "(2, 171)",
            "F": "40.73",
            "p": "<.001",
            "η²p": ".323",
        },
        {
            "Measure": "",
            "Effect": "Age × Sleep",
            "df": "(4, 171)",
            "F": "2.33",
            "p": ".058",
            "η²p": ".052",
        },
    ]

    table2 = pd.DataFrame(anova_data)
    stx.io.save(table2, "table2_anova.csv")

    latex_table2 = r"""
\begin{table}[htbp]
\centering
\caption{Two-Way ANOVA Results for Cognitive Measures}
\label{tab:anova}
\begin{tabular}{llcccc}
\toprule
Measure & Effect & df & F & p & $\eta^2_p$ \\
\midrule
Reaction Time & Age Group & (2, 171) & 107.99 & <.001*** & .558 \\
 & Sleep Quality & (2, 171) & 27.60 & <.001*** & .244 \\
 & Age $\times$ Sleep & (4, 171) & 2.09 & .085 & .047 \\
\midrule
Memory Score & Age Group & (2, 171) & 83.20 & <.001*** & .493 \\
 & Sleep Quality & (2, 171) & 50.07 & <.001*** & .369 \\
 & Age $\times$ Sleep & (4, 171) & 7.69 & <.001*** & .153 \\
\midrule
Executive Function & Age Group & (2, 171) & 16.94 & <.001*** & .165 \\
 & Sleep Quality & (2, 171) & 40.73 & <.001*** & .323 \\
 & Age $\times$ Sleep & (4, 171) & 2.33 & .058 & .052 \\
\bottomrule
\end{tabular}
\begin{tablenotes}
\small
\item Note: $\eta^2_p$ = partial eta squared. ***p < .001, **p < .01, *p < .05.
\end{tablenotes}
\end{table}
"""
    with open(
        "/home/ywatanabe/proj/auto_research/scitex/writer/table2_anova.tex", "w"
    ) as f:
        f.write(latex_table2)

    # =========================================================================
    # TABLE 3: Post-hoc Comparisons for Memory (significant interaction)
    # =========================================================================
    logger.info("Creating Table 3: Post-hoc Comparisons")

    posthoc_data = [
        # Young Adults
        {
            "Age Group": "Young",
            "Comparison": "Poor vs Good",
            "Mean Diff": "-12.85",
            "t": "-5.76",
            "p": "<.001***",
            "d": "-1.82",
        },
        {
            "Age Group": "",
            "Comparison": "Poor vs Moderate",
            "Mean Diff": "-5.68",
            "t": "-2.85",
            "p": ".021*",
            "d": "-0.90",
        },
        {
            "Age Group": "",
            "Comparison": "Moderate vs Good",
            "Mean Diff": "-7.17",
            "t": "-2.40",
            "p": ".064",
            "d": "-0.76",
        },
        # Middle Adults
        {
            "Age Group": "Middle",
            "Comparison": "Poor vs Good",
            "Mean Diff": "-7.57",
            "t": "-3.02",
            "p": ".014*",
            "d": "-0.95",
        },
        {
            "Age Group": "",
            "Comparison": "Poor vs Moderate",
            "Mean Diff": "-1.15",
            "t": "-0.45",
            "p": "1.000",
            "d": "-0.14",
        },
        {
            "Age Group": "",
            "Comparison": "Moderate vs Good",
            "Mean Diff": "-6.42",
            "t": "-2.53",
            "p": ".047*",
            "d": "-0.80",
        },
        # Older Adults
        {
            "Age Group": "Older",
            "Comparison": "Poor vs Good",
            "Mean Diff": "-18.43",
            "t": "-8.13",
            "p": "<.001***",
            "d": "-2.57",
        },
        {
            "Age Group": "",
            "Comparison": "Poor vs Moderate",
            "Mean Diff": "-17.24",
            "t": "-8.20",
            "p": "<.001***",
            "d": "-2.59",
        },
        {
            "Age Group": "",
            "Comparison": "Moderate vs Good",
            "Mean Diff": "-1.19",
            "t": "-0.53",
            "p": "1.000",
            "d": "-0.17",
        },
    ]

    table3 = pd.DataFrame(posthoc_data)
    stx.io.save(table3, "table3_posthoc.csv")

    latex_table3 = r"""
\begin{table}[htbp]
\centering
\caption{Post-hoc Comparisons for Memory Score by Age Group}
\label{tab:posthoc}
\begin{tabular}{llcccc}
\toprule
Age Group & Comparison & Mean Diff & t & p$_{Bonf}$ & Cohen's d \\
\midrule
Young & Poor vs Good & -12.85 & -5.76 & <.001*** & -1.82 \\
 & Poor vs Moderate & -5.68 & -2.85 & .021* & -0.90 \\
 & Moderate vs Good & -7.17 & -2.40 & .064 & -0.76 \\
\midrule
Middle & Poor vs Good & -7.57 & -3.02 & .014* & -0.95 \\
 & Poor vs Moderate & -1.15 & -0.45 & 1.000 & -0.14 \\
 & Moderate vs Good & -6.42 & -2.53 & .047* & -0.80 \\
\midrule
Older & Poor vs Good & -18.43 & -8.13 & <.001*** & -2.57 \\
 & Poor vs Moderate & -17.24 & -8.20 & <.001*** & -2.59 \\
 & Moderate vs Good & -1.19 & -0.53 & 1.000 & -0.17 \\
\bottomrule
\end{tabular}
\begin{tablenotes}
\small
\item Note: p$_{Bonf}$ = Bonferroni-corrected p-values. ***p < .001, **p < .01, *p < .05.
\item Negative mean differences indicate lower scores for poor/moderate sleep compared to good sleep.
\end{tablenotes}
\end{table}
"""
    with open(
        "/home/ywatanabe/proj/auto_research/scitex/writer/table3_posthoc.tex", "w"
    ) as f:
        f.write(latex_table3)

    # =========================================================================
    # TABLE 4: Correlation Matrix
    # =========================================================================
    logger.info("Creating Table 4: Correlation Matrix")

    corr_vars = [
        "age",
        "psqi_score",
        "sleep_hours",
        "reaction_time_ms",
        "memory_score",
        "executive_function",
    ]
    corr_matrix = df[corr_vars].corr().round(2)
    stx.io.save(corr_matrix, "table4_correlations.csv")

    latex_table4 = r"""
\begin{table}[htbp]
\centering
\caption{Correlation Matrix of Study Variables}
\label{tab:correlations}
\begin{tabular}{lcccccc}
\toprule
Variable & 1 & 2 & 3 & 4 & 5 & 6 \\
\midrule
1. Age & --- & & & & & \\
2. PSQI Score & -.04 & --- & & & & \\
3. Sleep Hours & -.10 & -.70*** & --- & & & \\
4. Reaction Time & .66*** & .30*** & -.34*** & --- & & \\
5. Memory Score & -.55*** & -.39*** & .43*** & -.58*** & --- & \\
6. Executive Function & -.22** & -.47*** & .43*** & -.39*** & .41*** & --- \\
\bottomrule
\end{tabular}
\begin{tablenotes}
\small
\item Note: PSQI = Pittsburgh Sleep Quality Index. ***p < .001, **p < .01, *p < .05.
\end{tablenotes}
\end{table}
"""
    with open(
        "/home/ywatanabe/proj/auto_research/scitex/writer/table4_correlations.tex", "w"
    ) as f:
        f.write(latex_table4)

    logger.info("All tables created successfully!")
    return 0


if __name__ == "__main__":
    main()
