"""Messi's goals and goals-per-90 after 17 La Liga games (2011/2012 season).

Reads the match-level stats file and looks at Messi's first 17 matches
in chronological order, summing his goals and minutes, then computing
goals per 90 over that subset.
"""
import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / 'data'

# Load match-level stats for the 2011/12 season (3-row header)
df = pd.read_csv(DATA / 'LaLiga_player_match_stats_2011_2012.csv', header=[0, 1, 2])

# Collapse MultiIndex columns to single-level names (last non-Unnamed label wins)
df.columns = [
    next(str(label) for label in reversed(column) if not str(label).startswith('Unnamed'))
    for column in df.columns
]

# Filter for Messi only
messi = df[df['player'] == 'Lionel Messi'].copy()

# Ensure numeric goals/minutes
messi['Gls'] = pd.to_numeric(messi['Gls'], errors='coerce')
messi['min'] = pd.to_numeric(messi['min'], errors='coerce')
messi = messi.dropna(subset=['Gls', 'min'])

# Sort chronologically by match date (game column starts with YYYY-MM-DD)
messi = messi.sort_values('game').reset_index(drop=True)

# First 17 matches
first_17 = messi.head(17)

goals_17 = int(first_17['Gls'].sum())
minutes_17 = int(first_17['min'].sum())
games_17 = len(first_17)
gp90 = goals_17 / minutes_17 * 90 if minutes_17 > 0 else 0.0

print(f"Messi — first {games_17} La Liga matches of 2011/12:")
print(f"Goals: {goals_17}")
print(f"Minutes: {minutes_17}")
print(f"Goals per 90: {gp90:.3f}")

# Show the matches for verification
print()
print("Match-by-match breakdown:")
for _, row in first_17.iterrows():
    print(f"{row['game']} — {int(row['Gls'])} gls, {int(row['min'])} min")

# Remaining games after the first 17
remaining = messi.iloc[17:].copy()
games_remaining = len(remaining)
goals_remaining = int(remaining['Gls'].sum())
minutes_remaining = int(remaining['min'].sum())
gp90_remaining = goals_remaining / minutes_remaining * 90 if minutes_remaining > 0 else 0.0

print()
print(f"Messi — remaining {games_remaining} La Liga matches of 2011/12 (after first 17):")
print(f"Goals: {goals_remaining}")
print(f"Minutes: {minutes_remaining}")
print(f"Goals per 90: {gp90_remaining:.3f}")

print()
print("Match-by-match breakdown:")
for _, row in remaining.iterrows():
    print(f"{row['game']} — {int(row['Gls'])} gls, {int(row['min'])} min")
