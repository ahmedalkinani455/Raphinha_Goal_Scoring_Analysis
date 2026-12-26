"""Goal-scoring distributions for Messi (2011/12) and Raphinha (2022-2027), separately.

Computes and plots how goals are distributed across matches.

Raphinha: match-level stats are available, so two panels show the
goals-per-match frequency separately for 2022/23-2025/26 and 2026/27.

Messi: match-level stats for 2011/12 are now available in
LaLiga_player_match_stats_2011_2012.csv, so a true goals-per-match
distribution is plotted for the third panel.
"""
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / 'data'
CHARTS = BASE / 'charts'

RAPH_COLOR = '#A50044'   # Barcelona claret
MESSI_COLOR = '#004D98'  # Barça blue / Messi accent
GRID_COLOR = '#E8E8E8'


def load_player_stats(path, player_name):
    raw = pd.read_csv(path, header=None)
    group_headers = raw.iloc[0]
    metric_headers = raw.iloc[1]
    identifier_headers = raw.iloc[2]

    columns = []
    for i in range(raw.shape[1]):
        if i < 4:
            column_name = identifier_headers.iloc[i]
        elif pd.notna(metric_headers.iloc[i]):
            group = group_headers.iloc[i]
            metric = metric_headers.iloc[i]
            column_name = group + '_' + metric if pd.notna(group) else metric
        else:
            column_name = group_headers.iloc[i]
        columns.append(str(column_name).strip())

    df = raw.iloc[3:].copy()
    df.columns = columns
    df = df.dropna(how='all')
    df['player'] = player_name

    numeric_cols = [c for c in df.columns if c != 'player']
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce')

    return df.reset_index(drop=True)


def format_season(season):
    season = str(season).zfill(4)
    return f'20{season[:2]}/20{season[2:]}'


# ------------------------------------------------------------------ LOAD ------------------------------------------------------------------

# Messi match-level stats (2011/12)
messi_match = pd.read_csv(
    DATA / 'LaLiga_player_match_stats_2011_2012.csv',
    header=[0, 1, 2],
)
messi_match.columns = [
    next(
        str(label)
        for label in reversed(column)
        if not str(label).startswith('Unnamed')
    )
    for column in messi_match.columns
]
messi_match = messi_match[messi_match['player'] == 'Lionel Messi'].copy()
messi_match['Gls'] = pd.to_numeric(messi_match['Gls'], errors='coerce')
messi_match = messi_match.dropna(subset=['Gls'])
messi_goals = int(messi_match['Gls'].sum())
messi_matches = len(messi_match)
messi_minutes = int(messi_match['min'].sum())

messi_dist = messi_match['Gls'].value_counts().sort_index()
messi_x = messi_dist.index.astype(int)
messi_y = messi_dist.values

match_stats = pd.read_csv(DATA / 'LaLiga_Raphinha_match_stats_2022_2027.csv')
match_stats = match_stats.dropna(subset=['Performance-Gls'])
match_stats['Performance-Gls'] = pd.to_numeric(match_stats['Performance-Gls'], errors='coerce')
match_stats['season'] = match_stats['season'].apply(format_season)

raphina = match_stats.copy()

# Split Raphinha into two season ranges
raph_hist = raphina[raphina['season'].isin(['2022/2023', '2023/2024', '2024/2025', '2025/2026'])].copy()
raph_2627 = raphina[raphina['season'] == '2026/2027'].copy()

def goal_distribution(df):
    counts = df['Performance-Gls'].value_counts().sort_index()
    return counts.index.astype(int), counts.values

hist_x, hist_y = goal_distribution(raph_hist)
hist_total = len(raph_hist)
hist_goals = int(raph_hist['Performance-Gls'].sum())

curr_x, curr_y = goal_distribution(raph_2627)
curr_total = len(raph_2627)
curr_goals = int(raph_2627['Performance-Gls'].sum())

print('=== Raphinha goals-per-match: 2022/23 - 2025/26 ===')
for g, c in zip(hist_x, hist_y):
    print(f'{g} goal(s): {c} match(es)  ({c / hist_total * 100:.1f}%)')
print(f'Total matches: {hist_total}  Total goals: {hist_goals}')

print()
print('=== Raphinha goals-per-match: 2026/27 ===')
for g, c in zip(curr_x, curr_y):
    print(f'{g} goal(s): {c} match(es)  ({c / curr_total * 100:.1f}%)')
print(f'Total matches: {curr_total}  Total goals: {curr_goals}')

print()
print('=== Lionel Messi goals-per-match: 2011/12 ===')
for g, c in zip(messi_x, messi_y):
    print(f'{g} goal(s): {c} match(es)  ({c / messi_matches * 100:.1f}%)')
print(f'Total matches: {messi_matches}  Total goals: {messi_goals}')
print(f'Goals per match (season average): {messi_goals / messi_matches:.2f}')
print(f'Goals per 90: {messi_goals / messi_minutes * 90:.3f}')

# ------------------------------------------------------------------ PLOT ------------------------------------------------------------------

fig, axes = plt.subplots(1, 3, figsize=(13, 4))

# Panel 1: Raphinha 2022/23-2025/26
ax = axes[0]
ax.bar(hist_x, hist_y, color=RAPH_COLOR, width=0.6, zorder=3)
ax.set_xlabel('Goals scored in a match')
ax.set_ylabel('Number of matches')
ax.set_title("Raphinha: 2022/23 - 2025/26")
ax.set_xticks(hist_x)
ax.grid(axis='y', color=GRID_COLOR, linewidth=0.8, zorder=0)
for x, v in zip(hist_x, hist_y):
    ax.annotate(str(v), (x, v), ha='center', va='bottom', fontsize=8)

# Panel 2: Raphinha 2026/27
ax = axes[1]
ax.bar(curr_x, curr_y, color='#E88B4C', width=0.6, zorder=3)
ax.set_xlabel('Goals scored in a match')
ax.set_ylabel('Number of matches')
ax.set_title("Raphinha: 2026/27")
ax.set_xticks(curr_x)
ax.grid(axis='y', color=GRID_COLOR, linewidth=0.8, zorder=0)
for x, v in zip(curr_x, curr_y):
    ax.annotate(str(v), (x, v), ha='center', va='bottom', fontsize=8)

# Panel 3: Messi 2011/12 goals-per-match distribution
ax = axes[2]
ax.bar(messi_x, messi_y, color=MESSI_COLOR, width=0.6, zorder=3)
ax.set_xlabel('Goals scored in a match')
ax.set_ylabel('Number of matches')
ax.set_title("Lionel Messi: 2011/12")
ax.set_xticks(messi_x)
ax.grid(axis='y', color=GRID_COLOR, linewidth=0.8, zorder=0)
for x, v in zip(messi_x, messi_y):
    ax.annotate(str(v), (x, v), ha='center', va='bottom', fontsize=8)

fig.suptitle('Goal-scoring distributions: Raphinha vs Messi (La Liga)', fontsize=13, y=1.02)
plt.tight_layout()
plt.savefig(CHARTS / 'chart_7_goal_distributions.png', bbox_inches='tight')
plt.close()

print()
print(f'Saved {CHARTS / "chart_7_goal_distributions.png"}')
