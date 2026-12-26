"""Phase 3 & 4: Football analysis and publication-quality charts for Raphinha vs Messi 2011/12 comparison."""
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

# ---------------------------------------------------------------- DATA LOADING ----------------------------------------------------------------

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


BASE = Path(__file__).resolve().parent.parent
DATA = BASE / 'data'
CHARTS = BASE / 'charts'

messi = load_player_stats(DATA / 'LaLiga_Messi_stats_2011_2012.csv', 'Lionel Messi')
raphinha = load_player_stats(DATA / 'LaLiga_Raphinha_stats_2022_2027.csv', 'Raphinha')
combined = pd.concat([messi, raphinha], ignore_index=True)

# Derived metrics
combined['Non_Penalty_Goals_Per_90'] = combined['Performance_G-PK'] / combined['Playing Time_Min'] * 90
combined['Calculated_Gls_Per_90'] = combined['Performance_Gls'] / combined['Playing Time_Min'] * 90
combined['Minutes_Per_Goal'] = combined['Playing Time_Min'] / combined['Performance_Gls']
combined['Start_Percentage'] = combined['Playing Time_Starts'] / combined['Playing Time_MP'] * 100
combined['Non_Penalty_Goal_Share'] = combined['Performance_G-PK'] / combined['Performance_Gls']

combined['season'] = combined['season'].apply(format_season)

messi_row = combined[combined['player'] == 'Lionel Messi'].iloc[0]
raph_2627 = combined[(combined['player'] == 'Raphinha') & (combined['season'] == '2026/2027')].iloc[0]

print('Messi 2011/12: Gls={}, NP/90={:.3f}, C/90={:.3f}'.format(
    int(messi_row['Performance_Gls']),
    messi_row['Non_Penalty_Goals_Per_90'],
    messi_row['Calculated_Gls_Per_90']))
print('Raphinha 26/27: Gls={}, NP/90={:.3f}, C/90={:.3f}'.format(
    int(raph_2627['Performance_Gls']),
    raph_2627['Non_Penalty_Goals_Per_90'],
    raph_2627['Calculated_Gls_Per_90']))

# ---------------------------------------------------------------- STYLING ----------------------------------------------------------------

plt.rcParams.update({
    'font.family': 'serif',
    'font.size': 11,
    'axes.titlesize': 14,
    'axes.labelsize': 11,
    'figure.facecolor': 'white',
    'axes.facecolor': 'white',
    'savefig.dpi': 300,
})

RAPH_COLOR = '#A50044'   # Barcelona claret
MESSI_COLOR = '#004D98'  # Barça blue / Messi accent
GRID_COLOR = '#E8E8E8'

# ---------------------------------------------------------------- CHART 1: GP90 trend Raphinha seasons vs Messi ----------------------------------------------------------------

raphina_only = combined[(combined['player'] == 'Raphinha')].copy()
raphina_only['season_label'] = raphina_only['season']

fig, ax = plt.subplots(figsize=(8, 5))

ax.plot(raphina_only['season_label'], raphina_only['Calculated_Gls_Per_90'],
        marker='o', color=RAPH_COLOR, linewidth=2.5, markersize=8,
        label='Raphinha (total GP90)')
ax.plot(raphina_only['season_label'], raphina_only['Non_Penalty_Goals_Per_90'],
        marker='s', color='#E88B4C', linewidth=2.2, markersize=8,
        label='Raphinha (non-penalty GP90)')

ax.axhline(y=messi_row['Calculated_Gls_Per_90'], color=MESSI_COLOR,
           linestyle='--', linewidth=2, label="Messi 2011/12 total GP90 (1.38)")
ax.axhline(y=messi_row['Non_Penalty_Goals_Per_90'], color=MESSI_COLOR,
           linestyle=':', linewidth=2, label="Messi 2011/12 non-penalty GP90 (1.10)")

ax.set_ylabel('Goals per 90 minutes')
ax.set_title("Raphinha's goal-per-90 trajectory vs Messi's 2011/12 benchmark (La Liga)")
ax.legend(loc='upper left', fontsize=9, frameon=False)
ax.grid(axis='y', color=GRID_COLOR, linewidth=0.8)
ax.set_ylim(0, max(raphina_only['Calculated_Gls_Per_90'].max(), messi_row['Calculated_Gls_Per_90']) * 1.15)

plt.tight_layout()
plt.savefig(CHARTS / 'chart_1_gp90_trend.png', bbox_inches='tight')
plt.close()

# ---------------------------------------------------------------- CHART 2: Season-by-season goal tallies (grouped bar) ----------------------------------------------------------------

raph_df = raphina_only.copy()
seasons = list(raph_df['season_label'])
goals_total = list(raph_df['Performance_Gls'])
goals_np = list(raph_df['Performance_G-PK'])

x = np.arange(len(seasons))
width = 0.38

fig, ax = plt.subplots(figsize=(8, 5))

b1 = ax.bar(x - width/2, goals_total, width, color=RAPH_COLOR, label='Total goals')
b2 = ax.bar(x + width/2, goals_np, width, color='#E88B4C', label='Non-penalty goals')

ax.axhline(y=int(messi_row['Performance_Gls']), color=MESSI_COLOR, linestyle='--',
           linewidth=2, label="Messi 2011/12 total (50)")

ax.set_xticks(x)
ax.set_xticklabels(seasons)
ax.set_ylabel('Goals')
ax.set_title("Raphinha's season-by-season goal tallies at Barcelona (La Liga)")
ax.legend(loc='upper left', fontsize=9, frameon=False)
ax.grid(axis='y', color=GRID_COLOR, linewidth=0.8)
ax.set_ylim(0, max(max(goals_total), int(messi_row['Performance_Gls'])) * 1.25)

# value labels on bars
for b in b1:
    ax.annotate(f'{int(b.get_height())}', (b.get_x() + b.get_width()/2, b.get_height()),
                ha='center', va='bottom', fontsize=9)
for b in b2:
    ax.annotate(f'{int(b.get_height())}', (b.get_x() + b.get_width()/2, b.get_height()),
                ha='center', va='bottom', fontsize=9)

plt.tight_layout()
plt.savefig(CHARTS / 'chart_2_season_goals.png', bbox_inches='tight')
plt.close()

# ---------------------------------------------------------------- CHART 3: Messi vs Raphinha non-penalty GP90 comparison ----------------------------------------------------------------

fig, ax = plt.subplots(figsize=(6, 5))

names = ['Messi\n2011/12', 'Raphinha\n2026/27']
values = [messi_row['Non_Penalty_Goals_Per_90'], raph_2627['Non_Penalty_Goals_Per_90']]
colors = [MESSI_COLOR, RAPH_COLOR]

bars = ax.bar(names, values, color=colors, width=0.5, zorder=3)
ax.set_ylabel('Non-penalty goals per 90')
ax.set_title("Non-penalty GP90: Raphinha vs Messi's 2011/12 benchmark")
ax.grid(axis='y', color=GRID_COLOR, linewidth=0.8, zorder=0)
ax.set_ylim(0, max(values) * 1.3)

for b, v in zip(bars, values):
    ax.annotate(f'{v:.3f}', (b.get_x() + b.get_width()/2, v),
                ha='center', va='bottom', fontsize=11, fontweight='bold')

diff_pct = (values[1] - values[0]) / values[0] * 100
ax.annotate(f'{diff_pct:+.1f}% vs Messi', (0.5, min(values) - 0.1),
            ha='center', va='top', fontsize=10, color='#555555')

plt.tight_layout()
plt.savefig(CHARTS / 'chart_3_np_gp90_comparison.png', bbox_inches='tight')
plt.close()

# ---------------------------------------------------------------- CHART 4: Shot volume and shot conversion (from match-level stats) ----------------------------------------------------------------

match_stats = pd.read_csv(DATA / 'LaLiga_Raphinha_match_stats_2022_2027.csv')
match_stats = match_stats.dropna(subset=['Performance-Sh'])
match_stats['Performance-Sh'] = pd.to_numeric(match_stats['Performance-Sh'], errors='coerce')
match_stats['Performance-SoT'] = pd.to_numeric(match_stats['Performance-SoT'], errors='coerce')
match_stats['Performance-Gls'] = pd.to_numeric(match_stats['Performance-Gls'], errors='coerce')

match_stats['season'] = match_stats['season'].apply(lambda s: format_season(s))

season_agg = match_stats.groupby('season').agg(
    shots=('Performance-Sh', 'sum'),
    sot=('Performance-SoT', 'sum'),
    goals=('Performance-Gls', 'sum'),
    matches=('game_id', 'count'),
).reset_index()

season_agg['conversion'] = season_agg['goals'] / season_agg['shots'] * 100
season_agg['shots_per_match'] = season_agg['shots'] / season_agg['matches']
season_agg['sot_share'] = season_agg['sot'] / season_agg['shots'] * 100

fig, axes = plt.subplots(1, 2, figsize=(10, 4))

# Left: shots per match by season
ax = axes[0]
ax.bar(season_agg['season'], season_agg['shots_per_match'], color=RAPH_COLOR, width=0.6)
ax.set_ylabel('Shots per match')
ax.set_title('Shot volume per match by season')
ax.grid(axis='y', color=GRID_COLOR, linewidth=0.8)
for i, v in enumerate(season_agg['shots_per_match']):
    ax.annotate(f'{v:.1f}', (i, v), ha='center', va='bottom', fontsize=9)

# Right: shot conversion rate by season
ax = axes[1]
ax.bar(season_agg['season'], season_agg['conversion'], color='#E88B4C', width=0.6)
ax.set_ylabel('Goals / shots (%)')
ax.set_title('Shot conversion rate by season')
ax.grid(axis='y', color=GRID_COLOR, linewidth=0.8)
for i, v in enumerate(season_agg['conversion']):
    ax.annotate(f'{v:.1f}%', (i, v), ha='center', va='bottom', fontsize=9)

fig.suptitle("Raphinha's underlying shot profile (La Liga match stats)", fontsize=13, y=1.02)
plt.tight_layout()
plt.savefig(CHARTS / 'chart_4_shots_conversion.png', bbox_inches='tight')
plt.close()

# ---------------------------------------------------------------- CHART 5: Non-penalty vs penalty goal breakdown ----------------------------------------------------------------

fig, ax = plt.subplots(figsize=(8, 5))

seasons_raph = list(raphina_only['season_label'])
np_goals = list(raphina_only['Performance_G-PK'])
pen_goals = list(raphina_only['Performance_PK'])

x = np.arange(len(seasons_raph))
width = 0.4

ax.bar(x, np_goals, width, color='#1D7A34', label='Non-penalty goals', zorder=3)
ax.bar(x, pen_goals, width, bottom=np_goals, color='#E88B4C', label='Penalty goals', zorder=3)

# Messi line reference
ax.axhline(y=int(messi_row['Performance_G-PK']), color=MESSI_COLOR, linestyle='--',
           linewidth=2, label="Messi 2011/12 non-penalty (40)", zorder=2)

ax.set_xticks(x)
ax.set_xticklabels(seasons_raph)
ax.set_ylabel('Goals')
ax.set_title("Raphinha's goal composition: non-penalty vs penalty (La Liga)")
ax.legend(loc='upper left', fontsize=9, frameon=False)
ax.grid(axis='y', color=GRID_COLOR, linewidth=0.8, zorder=0)
ax.set_ylim(0, (raphina_only['Performance_Gls'].max() + int(messi_row['Performance_G-PK'])) * 1.1)

for i, (np_v, p_v) in enumerate(zip(np_goals, pen_goals)):
    ax.annotate(f'{int(np_v)}', (i, np_v + 0.3), ha='center', fontsize=9)
    if p_v > 0:
        ax.annotate(f'+{int(p_v)}', (i, np_v + p_v + 0.3), ha='center', fontsize=9, color='#E88B4C')

plt.tight_layout()
plt.savefig(CHARTS / 'chart_5_nonpenalty_breakdown.png', bbox_inches='tight')
plt.close()

# ---------------------------------------------------------------- CHART 6: Projected vs actual tallies ----------------------------------------------------------------

games_remaining = 20
current_goals = int(raph_2627['Performance_Gls'])
current_gp90 = raph_2627['Calculated_Gls_Per_90']
current_np_gp90 = raph_2627['Non_Penalty_Goals_Per_90']

# Historical (non-26/27) GP90
raph_hist = combined[(combined['player'] == 'Raphinha') & (combined['season'] != '2026/2027')]
hist_gp90 = raph_hist['Performance_Gls'].sum() / raph_hist['Playing Time_Min'].sum() * 90
avg_min_per_game = raph_hist['Playing Time_Min'].sum() / raph_hist['Playing Time_MP'].sum()

# Scenarios
scenarios = {}
scenarios['Conservative'] = hist_gp90 * avg_min_per_game * games_remaining / 90
scenarios['Middle'] = ((hist_gp90 + current_gp90) / 2) * avg_min_per_game * games_remaining / 90
scenarios['Optimistic'] = current_gp90 * games_remaining  # full 90 min/game

labels = list(scenarios.keys())
proj_vals = [current_goals + v for v in scenarios.values()]

fig, ax = plt.subplots(figsize=(8, 5))

colors_scen = ['#555555', '#1D7A34', '#E88B4C']
bars = ax.bar(labels, proj_vals, color=colors_scen, width=0.5, zorder=3)

ax.axhline(y=50, color=MESSI_COLOR, linestyle='--', linewidth=2.5,
           label="Messi 2011/12 total: 50 goals", zorder=4)

ax.set_ylabel('Projected final goal tally (2026/27)')
ax.set_title('Raphinha projected 2026/27 goal tally vs Messi\'s 50-goal benchmark')
ax.legend(loc='upper left', fontsize=9, frameon=False)
ax.grid(axis='y', color=GRID_COLOR, linewidth=0.8, zorder=0)
ax.set_ylim(0, max(proj_vals + [50]) * 1.25)

for b, v in zip(bars, proj_vals):
    ax.annotate(f'{v:.0f}', (b.get_x() + b.get_width()/2, v),
                ha='center', va='bottom', fontsize=11, fontweight='bold')

ax.annotate('Messi benchmark\n(50)', (0.5, 50), ha='center', va='bottom',
            fontsize=10, color=MESSI_COLOR, style='italic')

plt.tight_layout()
plt.savefig(CHARTS / 'chart_6_projection.png', bbox_inches='tight')
plt.close()

print()
print('=== Scenario projections ===')
for s, v in scenarios.items():
    print(f'{s}: +{v:.1f} remaining → {current_goals + v:.0f} projected total')

print()
print('=== All six charts saved ===')
