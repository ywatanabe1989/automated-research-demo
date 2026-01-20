#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Timestamp: 2026-01-20
# Author: AI Research Agent
# File: 01_generate_data.py

"""
Generate synthetic dataset for sleep duration and cognitive performance study.

This script creates a realistic dataset simulating the relationship between
sleep duration and various cognitive metrics, including:
- Reaction time (ms)
- Working memory score
- Attention score

The dataset follows known relationships from sleep science literature:
- Optimal sleep duration around 7-8 hours
- Inverted U-shaped relationship with cognition
- Individual variation and age effects
"""

import scitex as stx
import numpy as np
import pandas as pd

@stx.session
def main(
    n_participants: int = 200,
    random_seed: int = 42,
    CONFIG=stx.INJECTED,
    plt=stx.INJECTED,
    logger=stx.INJECTED,
):
    """Generate synthetic sleep-cognition dataset."""

    np.random.seed(random_seed)
    logger.info(f"Generating data for {n_participants} participants")

    # Demographics
    ages = np.random.normal(35, 12, n_participants).clip(18, 65).astype(int)
    genders = np.random.choice(['M', 'F'], n_participants)

    # Sleep duration (hours) - normally distributed around 7h with variation
    sleep_duration = np.random.normal(7.0, 1.5, n_participants).clip(3, 12)

    # Cognitive performance as function of sleep
    # Optimal sleep around 7.5 hours (inverted U-shape)
    optimal_sleep = 7.5
    sleep_deviation = np.abs(sleep_duration - optimal_sleep)

    # Reaction time (ms) - lower is better, increases with sleep deviation
    base_rt = 250
    rt_noise = np.random.normal(0, 20, n_participants)
    age_effect_rt = (ages - 35) * 0.5  # Older = slower
    reaction_time = base_rt + sleep_deviation * 15 + age_effect_rt + rt_noise
    reaction_time = reaction_time.clip(180, 500)

    # Working memory score (0-100) - higher is better
    base_wm = 75
    wm_noise = np.random.normal(0, 8, n_participants)
    age_effect_wm = -(ages - 35) * 0.3
    working_memory = base_wm - sleep_deviation * 5 + age_effect_wm + wm_noise
    working_memory = working_memory.clip(30, 100)

    # Attention score (0-100) - higher is better
    base_att = 80
    att_noise = np.random.normal(0, 7, n_participants)
    age_effect_att = -(ages - 35) * 0.2
    attention_score = base_att - sleep_deviation * 6 + age_effect_att + att_noise
    attention_score = attention_score.clip(35, 100)

    # Create groups based on sleep duration
    sleep_groups = pd.cut(
        sleep_duration,
        bins=[0, 6, 7, 8, 9, 12],
        labels=['<6h', '6-7h', '7-8h', '8-9h', '>9h']
    )

    # Create DataFrame
    df = pd.DataFrame({
        'participant_id': [f'P{i:03d}' for i in range(1, n_participants + 1)],
        'age': ages,
        'gender': genders,
        'sleep_duration': np.round(sleep_duration, 1),
        'sleep_group': sleep_groups,
        'reaction_time_ms': np.round(reaction_time, 1),
        'working_memory': np.round(working_memory, 1),
        'attention_score': np.round(attention_score, 1),
    })

    # Save dataset
    stx.io.save(df, 'sleep_cognition_data.csv')
    logger.info(f"Dataset saved with {len(df)} participants")

    # Summary statistics
    summary = df.groupby('sleep_group').agg({
        'reaction_time_ms': ['mean', 'std'],
        'working_memory': ['mean', 'std'],
        'attention_score': ['mean', 'std'],
        'participant_id': 'count'
    }).round(2)

    stx.io.save(summary, 'summary_by_group.csv')
    logger.info("Summary statistics saved")

    return 0

if __name__ == '__main__':
    main()
