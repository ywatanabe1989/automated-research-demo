#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Timestamp: 2026-01-20 11:56:00
# File: scripts/02_statistical_analysis.py

"""
Statistical analysis for sleep-cognition study.

Performs:
1. Descriptive statistics
2. Two-way ANOVA (Age Group × Sleep Quality) for each cognitive measure
3. Post-hoc comparisons with Bonferroni correction
4. Effect sizes (Cohen's d, partial η²)
5. Correlation analyses
"""

import scitex as stx
import numpy as np
import pandas as pd
from scipy import stats
import warnings

warnings.filterwarnings("ignore")


def cohens_d(group1, group2):
    """Calculate Cohen's d effect size."""
    n1, n2 = len(group1), len(group2)
    var1, var2 = np.var(group1, ddof=1), np.var(group2, ddof=1)
    pooled_std = np.sqrt(((n1 - 1) * var1 + (n2 - 1) * var2) / (n1 + n2 - 2))
    return (np.mean(group1) - np.mean(group2)) / pooled_std


def partial_eta_squared(ss_effect, ss_error):
    """Calculate partial eta squared."""
    return ss_effect / (ss_effect + ss_error)


def two_way_anova_manual(df, dv, factor1, factor2):
    """
    Perform two-way ANOVA manually.
    Returns F-statistics, p-values, and effect sizes.
    """
    grand_mean = df[dv].mean()
    n = len(df)

    # Get unique levels
    levels1 = df[factor1].unique()
    levels2 = df[factor2].unique()

    # Calculate means
    means1 = df.groupby(factor1)[dv].mean()
    means2 = df.groupby(factor2)[dv].mean()
    cell_means = df.groupby([factor1, factor2])[dv].mean()
    cell_ns = df.groupby([factor1, factor2])[dv].count()

    # SS for factor 1 (Age Group)
    ss_factor1 = sum(
        df[df[factor1] == level].shape[0] * (means1[level] - grand_mean) ** 2
        for level in levels1
    )

    # SS for factor 2 (Sleep Quality)
    ss_factor2 = sum(
        df[df[factor2] == level].shape[0] * (means2[level] - grand_mean) ** 2
        for level in levels2
    )

    # SS interaction
    ss_interaction = 0
    for l1 in levels1:
        for l2 in levels2:
            cell_n = cell_ns.get((l1, l2), 0)
            if cell_n > 0:
                cell_mean = cell_means.get((l1, l2), 0)
                expected = means1[l1] + means2[l2] - grand_mean
                ss_interaction += cell_n * (cell_mean - expected) ** 2

    # SS total and error
    ss_total = sum((df[dv] - grand_mean) ** 2)
    ss_error = ss_total - ss_factor1 - ss_factor2 - ss_interaction

    # Degrees of freedom
    df1 = len(levels1) - 1
    df2 = len(levels2) - 1
    df_interaction = df1 * df2
    df_error = n - len(levels1) * len(levels2)

    # Mean squares
    ms_factor1 = ss_factor1 / df1
    ms_factor2 = ss_factor2 / df2
    ms_interaction = ss_interaction / df_interaction
    ms_error = ss_error / df_error

    # F statistics
    f_factor1 = ms_factor1 / ms_error
    f_factor2 = ms_factor2 / ms_error
    f_interaction = ms_interaction / ms_error

    # P-values
    p_factor1 = 1 - stats.f.cdf(f_factor1, df1, df_error)
    p_factor2 = 1 - stats.f.cdf(f_factor2, df2, df_error)
    p_interaction = 1 - stats.f.cdf(f_interaction, df_interaction, df_error)

    # Effect sizes (partial eta squared)
    eta_sq_factor1 = partial_eta_squared(ss_factor1, ss_error)
    eta_sq_factor2 = partial_eta_squared(ss_factor2, ss_error)
    eta_sq_interaction = partial_eta_squared(ss_interaction, ss_error)

    return {
        "factor1": {
            "F": f_factor1,
            "df": (df1, df_error),
            "p": p_factor1,
            "partial_eta_sq": eta_sq_factor1,
        },
        "factor2": {
            "F": f_factor2,
            "df": (df2, df_error),
            "p": p_factor2,
            "partial_eta_sq": eta_sq_factor2,
        },
        "interaction": {
            "F": f_interaction,
            "df": (df_interaction, df_error),
            "p": p_interaction,
            "partial_eta_sq": eta_sq_interaction,
        },
    }


@stx.session
def main(
    CONFIG=stx.INJECTED,
    logger=stx.INJECTED,
):
    """Perform comprehensive statistical analysis."""

    # Load data
    df = pd.read_csv("/home/ywatanabe/proj/auto_research/data/sleep_cognition_data.csv")
    logger.info(f"Loaded dataset with {len(df)} participants")

    # =====================================================================
    # 1. DESCRIPTIVE STATISTICS
    # =====================================================================
    logger.info("\n" + "=" * 60)
    logger.info("1. DESCRIPTIVE STATISTICS")
    logger.info("=" * 60)

    # Overall descriptives
    descriptives = df.describe()
    logger.info(f"\nOverall descriptive statistics:\n{descriptives}")

    # By group
    group_stats = (
        df.groupby(["age_group", "sleep_quality"])[
            ["reaction_time_ms", "memory_score", "executive_function"]
        ]
        .agg(["mean", "std", "count"])
        .round(2)
    )
    logger.info(f"\nGroup statistics:\n{group_stats}")

    # Save descriptive statistics
    desc_by_group = (
        df.groupby(["age_group", "sleep_quality"])
        .agg(
            {
                "age": ["mean", "std"],
                "psqi_score": ["mean", "std"],
                "sleep_hours": ["mean", "std"],
                "reaction_time_ms": ["mean", "std"],
                "memory_score": ["mean", "std"],
                "executive_function": ["mean", "std"],
            }
        )
        .round(2)
    )
    stx.io.save(desc_by_group, "descriptive_statistics.csv")

    # =====================================================================
    # 2. TWO-WAY ANOVA FOR EACH COGNITIVE MEASURE
    # =====================================================================
    logger.info("\n" + "=" * 60)
    logger.info("2. TWO-WAY ANOVA (Age Group × Sleep Quality)")
    logger.info("=" * 60)

    cognitive_measures = ["reaction_time_ms", "memory_score", "executive_function"]
    anova_results = {}

    for measure in cognitive_measures:
        logger.info(f"\n--- {measure.upper()} ---")
        result = two_way_anova_manual(df, measure, "age_group", "sleep_quality")
        anova_results[measure] = result

        # Age Group effect
        age_effect = result["factor1"]
        logger.info(
            f"Age Group: F({age_effect['df'][0]},{age_effect['df'][1]}) = {age_effect['F']:.2f}, "
            f"p = {age_effect['p']:.4f}, partial η² = {age_effect['partial_eta_sq']:.3f}"
        )

        # Sleep Quality effect
        sleep_effect = result["factor2"]
        logger.info(
            f"Sleep Quality: F({sleep_effect['df'][0]},{sleep_effect['df'][1]}) = {sleep_effect['F']:.2f}, "
            f"p = {sleep_effect['p']:.4f}, partial η² = {sleep_effect['partial_eta_sq']:.3f}"
        )

        # Interaction
        interaction = result["interaction"]
        logger.info(
            f"Interaction: F({interaction['df'][0]},{interaction['df'][1]}) = {interaction['F']:.2f}, "
            f"p = {interaction['p']:.4f}, partial η² = {interaction['partial_eta_sq']:.3f}"
        )

    # Save ANOVA results to CSV
    anova_df = []
    for measure, result in anova_results.items():
        for effect_name, effect_data in result.items():
            anova_df.append(
                {
                    "Measure": measure,
                    "Effect": effect_name,
                    "F": round(effect_data["F"], 2),
                    "df1": effect_data["df"][0],
                    "df2": effect_data["df"][1],
                    "p": round(effect_data["p"], 4),
                    "partial_eta_sq": round(effect_data["partial_eta_sq"], 3),
                    "significance": (
                        "***"
                        if effect_data["p"] < 0.001
                        else (
                            "**"
                            if effect_data["p"] < 0.01
                            else ("*" if effect_data["p"] < 0.05 else "ns")
                        )
                    ),
                }
            )
    anova_df = pd.DataFrame(anova_df)
    stx.io.save(anova_df, "anova_results.csv")

    # =====================================================================
    # 3. POST-HOC COMPARISONS
    # =====================================================================
    logger.info("\n" + "=" * 60)
    logger.info("3. POST-HOC COMPARISONS (Bonferroni)")
    logger.info("=" * 60)

    posthoc_results = []

    # Compare sleep quality levels within each age group
    for measure in cognitive_measures:
        logger.info(f"\n--- {measure.upper()} ---")

        for age in ["Young", "Middle", "Older"]:
            logger.info(f"\n{age} Adults:")
            age_data = df[df["age_group"] == age]

            sleep_groups = ["Poor", "Moderate", "Good"]
            comparisons = [
                ("Poor", "Moderate"),
                ("Poor", "Good"),
                ("Moderate", "Good"),
            ]

            for g1, g2 in comparisons:
                data1 = age_data[age_data["sleep_quality"] == g1][measure]
                data2 = age_data[age_data["sleep_quality"] == g2][measure]

                t_stat, p_val = stats.ttest_ind(data1, data2)
                p_bonferroni = min(
                    p_val * 3, 1.0
                )  # Bonferroni correction for 3 comparisons
                d = cohens_d(data1.values, data2.values)

                sig = (
                    "***"
                    if p_bonferroni < 0.001
                    else (
                        "**"
                        if p_bonferroni < 0.01
                        else ("*" if p_bonferroni < 0.05 else "ns")
                    )
                )
                logger.info(
                    f"  {g1} vs {g2}: t={t_stat:.2f}, p={p_bonferroni:.4f} {sig}, d={d:.2f}"
                )

                posthoc_results.append(
                    {
                        "Measure": measure,
                        "Age_Group": age,
                        "Comparison": f"{g1} vs {g2}",
                        "t": round(t_stat, 2),
                        "p_uncorrected": round(p_val, 4),
                        "p_bonferroni": round(p_bonferroni, 4),
                        "Cohens_d": round(d, 2),
                        "significance": sig,
                    }
                )

    posthoc_df = pd.DataFrame(posthoc_results)
    stx.io.save(posthoc_df, "posthoc_comparisons.csv")

    # =====================================================================
    # 4. CORRELATION ANALYSES
    # =====================================================================
    logger.info("\n" + "=" * 60)
    logger.info("4. CORRELATION ANALYSES")
    logger.info("=" * 60)

    correlation_vars = [
        "age",
        "psqi_score",
        "sleep_hours",
        "reaction_time_ms",
        "memory_score",
        "executive_function",
    ]
    correlations = df[correlation_vars].corr()
    logger.info(f"\nCorrelation matrix:\n{correlations.round(2)}")

    # Key correlations with cognitive measures
    logger.info("\nKey correlations:")
    for measure in cognitive_measures:
        r_psqi, p_psqi = stats.pearsonr(df["psqi_score"], df[measure])
        r_sleep, p_sleep = stats.pearsonr(df["sleep_hours"], df[measure])
        r_age, p_age = stats.pearsonr(df["age"], df[measure])

        logger.info(f"\n{measure}:")
        logger.info(f"  PSQI score: r = {r_psqi:.3f}, p = {p_psqi:.4f}")
        logger.info(f"  Sleep hours: r = {r_sleep:.3f}, p = {p_sleep:.4f}")
        logger.info(f"  Age: r = {r_age:.3f}, p = {p_age:.4f}")

    stx.io.save(correlations, "correlation_matrix.csv")

    # =====================================================================
    # 5. SUMMARY FOR MANUSCRIPT
    # =====================================================================
    logger.info("\n" + "=" * 60)
    logger.info("5. KEY FINDINGS SUMMARY")
    logger.info("=" * 60)

    # Create summary statistics for manuscript tables
    summary_stats = (
        df.groupby(["age_group", "sleep_quality"])
        .agg(
            n=("participant_id", "count"),
            age_mean=("age", "mean"),
            age_sd=("age", "std"),
            rt_mean=("reaction_time_ms", "mean"),
            rt_sd=("reaction_time_ms", "std"),
            memory_mean=("memory_score", "mean"),
            memory_sd=("memory_score", "std"),
            ef_mean=("executive_function", "mean"),
            ef_sd=("executive_function", "std"),
        )
        .round(2)
    )
    stx.io.save(summary_stats.reset_index(), "summary_statistics.csv")

    # Calculate overall means by age group and sleep quality
    age_means = df.groupby("age_group")[cognitive_measures].mean().round(2)
    sleep_means = df.groupby("sleep_quality")[cognitive_measures].mean().round(2)

    logger.info(f"\nMeans by Age Group:\n{age_means}")
    logger.info(f"\nMeans by Sleep Quality:\n{sleep_means}")

    # Hypothesis testing summary
    logger.info("\n" + "-" * 40)
    logger.info("HYPOTHESIS TESTING SUMMARY")
    logger.info("-" * 40)

    # H1: Sleep quality affects cognition
    h1_supported = any(
        anova_results[m]["factor2"]["p"] < 0.05 for m in cognitive_measures
    )
    logger.info(
        f"\nH1 (Sleep quality affects cognition): {'SUPPORTED' if h1_supported else 'NOT SUPPORTED'}"
    )

    # H2: Age × Sleep interaction
    h2_supported = any(
        anova_results[m]["interaction"]["p"] < 0.05 for m in cognitive_measures
    )
    logger.info(
        f"H2 (Age × Sleep interaction): {'SUPPORTED' if h2_supported else 'NOT SUPPORTED'}"
    )

    # H3: Domain-specific effects
    effect_sizes = {
        m: anova_results[m]["factor2"]["partial_eta_sq"] for m in cognitive_measures
    }
    h3_supported = max(effect_sizes.values()) - min(effect_sizes.values()) > 0.05
    logger.info(
        f"H3 (Domain-specific effects): {'SUPPORTED' if h3_supported else 'NOT SUPPORTED'}"
    )

    logger.info("\n" + "=" * 60)
    logger.info("ANALYSIS COMPLETE")
    logger.info("=" * 60)

    return 0


if __name__ == "__main__":
    main()
