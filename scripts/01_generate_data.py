#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Timestamp: 2026-01-20 11:51:00
# File: scripts/01_generate_data.py

"""
Generate synthetic dataset for sleep-cognition study.

Research Question: How does sleep quality affect cognitive performance across different age groups?

Variables:
- Age group: Young (18-35), Middle (36-55), Older (56-75)
- Sleep quality: Poor, Moderate, Good (based on Pittsburgh Sleep Quality Index simulation)
- Cognitive measures: Reaction time (ms), Memory score (0-100), Executive function (0-100)
"""

import scitex as stx
import numpy as np
import pandas as pd


@stx.session
def main(
    n_participants=180,  # 60 per age group
    seed=42,
    CONFIG=stx.INJECTED,
    logger=stx.INJECTED,
):
    """Generate synthetic sleep-cognition dataset."""
    np.random.seed(seed)

    # Define age groups
    age_groups = ["Young", "Middle", "Older"]
    sleep_qualities = ["Poor", "Moderate", "Good"]

    # Participants per cell (balanced design)
    n_per_cell = n_participants // (len(age_groups) * len(sleep_qualities))

    data = []
    participant_id = 1

    for age_group in age_groups:
        # Base parameters by age group
        if age_group == "Young":
            age_range = (18, 35)
            base_rt = 280  # faster baseline
            base_memory = 75
            base_exec = 72
        elif age_group == "Middle":
            age_range = (36, 55)
            base_rt = 320
            base_memory = 70
            base_exec = 70
        else:  # Older
            age_range = (56, 75)
            base_rt = 380  # slower baseline
            base_memory = 62
            base_exec = 65

        for sleep_quality in sleep_qualities:
            # Sleep quality effects (main effect)
            if sleep_quality == "Poor":
                rt_modifier = 45  # slower
                memory_modifier = -12
                exec_modifier = -10
                psqi_range = (10, 18)  # Poor sleep PSQI
            elif sleep_quality == "Moderate":
                rt_modifier = 15
                memory_modifier = -4
                exec_modifier = -3
                psqi_range = (6, 10)
            else:  # Good
                rt_modifier = 0
                memory_modifier = 0
                exec_modifier = 0
                psqi_range = (1, 5)

            # Interaction: older adults more affected by poor sleep
            if age_group == "Older" and sleep_quality == "Poor":
                rt_modifier += 25
                memory_modifier -= 8
                exec_modifier -= 7

            for _ in range(n_per_cell):
                age = np.random.randint(*age_range)
                psqi = np.random.uniform(*psqi_range)

                # Generate cognitive scores with noise
                reaction_time = max(
                    150, base_rt + rt_modifier + np.random.normal(0, 35)
                )
                memory_score = np.clip(
                    base_memory + memory_modifier + np.random.normal(0, 8), 0, 100
                )
                executive_function = np.clip(
                    base_exec + exec_modifier + np.random.normal(0, 9), 0, 100
                )

                # Sleep duration (correlated with quality)
                if sleep_quality == "Good":
                    sleep_hours = np.random.normal(7.5, 0.5)
                elif sleep_quality == "Moderate":
                    sleep_hours = np.random.normal(6.5, 0.7)
                else:
                    sleep_hours = np.random.normal(5.5, 0.8)
                sleep_hours = np.clip(sleep_hours, 3, 10)

                data.append(
                    {
                        "participant_id": participant_id,
                        "age": age,
                        "age_group": age_group,
                        "sleep_quality": sleep_quality,
                        "psqi_score": round(psqi, 1),
                        "sleep_hours": round(sleep_hours, 1),
                        "reaction_time_ms": round(reaction_time, 1),
                        "memory_score": round(memory_score, 1),
                        "executive_function": round(executive_function, 1),
                    }
                )
                participant_id += 1

    df = pd.DataFrame(data)

    # Log summary statistics
    logger.info(f"Generated dataset with {len(df)} participants")
    logger.info(f"\nAge group distribution:\n{df['age_group'].value_counts()}")
    logger.info(f"\nSleep quality distribution:\n{df['sleep_quality'].value_counts()}")
    logger.info(f"\nDescriptive statistics:\n{df.describe()}")

    # Save dataset
    stx.io.save(df, "sleep_cognition_data.csv")
    stx.io.save(df, "sleep_cognition_data.pkl")

    # Also save to project data directory
    df.to_csv(
        "/home/ywatanabe/proj/auto_research/data/sleep_cognition_data.csv", index=False
    )

    return 0


if __name__ == "__main__":
    main()
