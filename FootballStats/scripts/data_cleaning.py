from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

DATA = Path(__file__).resolve().parent.parent / 'data'

messi_stats = pd.read_csv(DATA / 'LaLiga_Messi_stats_2011_2012.csv', header=None)

print(messi_stats.head())
print("================================================================")
raphinha_stats = pd.read_csv(DATA / 'LaLiga_Raphinha_stats_2022_2027.csv', header=None)
print(raphinha_stats.head())

def clean_data(raw_data, player_name: str):
  group_headers = raw_data.iloc[0]
  metric_headers = raw_data.iloc[1]
  identifier_headers = raw_data.iloc[2]

  columns = []
  for i in range(raw_data.shape[1]):
    if i < 4:
      column_name = identifier_headers.iloc[i]
    elif pd.notna(metric_headers.iloc[i]):
      group = group_headers.iloc[i]
      metric = metric_headers.iloc[i]

      if pd.notna(group):
        column_name = f"{group}_{metric}"
      else:
        column_name = metric
    else:
      column_name = group_headers.iloc[i]
    columns.append(str(column_name).strip())

  df = raw_data.iloc[3:].copy()
  df.columns = columns
  df = df.dropna(how='all')
  df['player'] = player_name
  return df.reset_index(drop=True)

messi = clean_data(messi_stats, 'Lionel Messi')
raphinha = clean_data(raphinha_stats, 'Raphinha')

combined = pd.concat([messi, raphinha], ignore_index=True)

print(f"Columns: {combined.columns.tolist()}")
print(f"Combined DataSet: {combined}")

analysis_df = combined.copy()
print("================================================================")
def format_season(season):
  season = str(season).zfill(4)
  return f"20{season[:2]}/20{season[2:]}"

analysis_df['season'] = analysis_df['season'].apply(format_season)

numeric_columns = [
    "age",
    "born",
    "Playing Time_MP",
    "Playing Time_Starts",
    "Playing Time_Min",
    "Playing Time_90s",
    "Performance_Gls",
    "Performance_Ast",
    "Performance_G+A",
    "Performance_G-PK",
    "Performance_PK",
    "Performance_PKatt",
    "Performance_CrdY",
    "Performance_CrdR",
    "Per 90 Minutes_Gls",
    "Per 90 Minutes_Ast",
    "Per 90 Minutes_G+A",
    "Per 90 Minutes_G-PK",
    "Per 90 Minutes_G+A-PK"
]

for column in numeric_columns:
  analysis_df[column] = pd.to_numeric(
    analysis_df[column], errors='coerce'
  )

print(analysis_df[[
    "player",
    "season",
    "Playing Time_MP",
    "Playing Time_Starts",
    "Playing Time_Min",
    "Performance_Gls",
    "Performance_G-PK",
    "Performance_PK",
    "Per 90 Minutes_Gls"
]].to_string(index=False))
print("Dataset shape:", analysis_df.shape)

print("\nMissing values:")
print(analysis_df.isnull().sum())

print("\nData types:")
print(analysis_df.dtypes)

print("\nDuplicate rows:")
print(analysis_df.duplicated().sum())

# Metrics for analysis

analysis_df["Goals_Per_Appearance"] = analysis_df["Performance_Gls"] / analysis_df["Playing Time_MP"]
analysis_df["Minutes_Per_Goal"] = analysis_df["Playing Time_Min"] / analysis_df["Performance_Gls"]
analysis_df["Start_Percentage"] = analysis_df["Playing Time_Starts"] / analysis_df["Playing Time_MP"] * 100
analysis_df["Non_Penalty_Goal_Share"] = (
    analysis_df["Performance_G-PK"] /
    analysis_df["Performance_Gls"]
)

analysis_df["Penalty_Goal_Share"] = (
    analysis_df["Performance_PK"] /
    analysis_df["Performance_Gls"]
)
analysis_df["Calculated_Gls_Per_90"] = (
    analysis_df["Performance_Gls"] /
    analysis_df["Playing Time_Min"] * 90
)
print("Observations with missing age:")
print(
    analysis_df.loc[
        analysis_df["age"].isna(),
        ["player", "season", "age"]
    ].to_string(index=False)
)

analysis_df["Non_Penalty_Goals_Per_90"] = analysis_df["Performance_G-PK"] / analysis_df["Playing Time_Min"] * 90
analysis_df["Non_Penalty_Gls_Per_90"] = (
    analysis_df["Performance_G-PK"]
    / analysis_df["Playing Time_Min"]
    * 90
)

print(
    analysis_df[
        ["player", "season", "Performance_Gls",
         "Performance_PK", "Non_Penalty_Gls_Per_90"]
    ].to_string(index=False)
)
# Select relevant variables for our analysis

eda_columns = [
    "player",
    "season",
    "Playing Time_MP",
    "Playing Time_Min",
    "Performance_Gls",
    "Performance_G-PK",
    "Performance_PK",
    "Goals_Per_Appearance",
    "Minutes_Per_Goal",
    "Calculated_Gls_Per_90",
    "Non_Penalty_Goal_Share",
    "Non_Penalty_Goals_Per_90",
    "Start_Percentage"
]

eda_df = analysis_df[eda_columns].copy()

# Round calculated values
eda_df = eda_df.round(3)

print("\nEDA Summary:")
print(eda_df.to_string(index=False))


'''rapha_df = analysis_df[analysis_df["player"] == "Raphinha"].copy()

plt.figure(figsize=(10, 6))

plt.plot(
  rapha_df["season"],
  rapha_df["Calculated_Gls_Per_90"],
  marker='o',
  label='Raphinha'
)

plt.axhline(
  y=1.38,
  linestyle='--',
  label='Messi 2011/2012 Goals per 90 Minutes',
)

plt.title("Raphinha's Goals per 90 Minutes At His Time At Barcelona Compared to Messi's 2011/2012 Season")
plt.xlabel("Season")
plt.ylabel("Goals per 90 Minutes")
plt.legend()
plt.grid(alpha=0.5)
plt.tight_layout()

plt.show()
'''

messi_rate = analysis_df.loc[
    analysis_df["player"] == "Lionel Messi",
    "Non_Penalty_Gls_Per_90"
].iloc[0]

raphinha_rate = analysis_df.loc[
    (analysis_df["player"] == "Raphinha") & (analysis_df["season"] == "2026/2027"),
    "Non_Penalty_Gls_Per_90"
].iloc[0]

percentage_diff = ((raphinha_rate - messi_rate) / messi_rate) * 100
print(f"Messi non-penalty goals/90: {messi_rate:.3f}")
print(f"Raphinha non-penalty goals/90: {raphinha_rate:.3f}")
print(f"Difference: {percentage_diff:.1f}%")


def projected_goal_tally(
    games_remaining: int,
    current_goals: int,
    current_minutes: int,
    goals_per_90: float,
    avg_minutes_per_game
):
    expected_remaining_minutes = (
        games_remaining * avg_minutes_per_game
    )

    projected_goals = current_goals + (
        goals_per_90 * expected_remaining_minutes / 90
    )

    return projected_goals

analysis_df["avg_minutes_per_game"] = analysis_df["Playing Time_Min"] / analysis_df["Playing Time_MP"]

raphinha = analysis_df.loc[
    (analysis_df["player"] == "Raphinha") &
    (analysis_df["season"] == "2026/2027")
].iloc[0]

raphinha_projected_tally = projected_goal_tally(
    games_remaining=20,
    current_goals=int(raphinha["Performance_Gls"]),
    current_minutes=int(raphinha["Playing Time_Min"]),
    goals_per_90=raphinha["Calculated_Gls_Per_90"],
    avg_minutes_per_game=raphinha["avg_minutes_per_game"]
)

print(
    f"Raphinha's projected goal tally: "
    f"{raphinha_projected_tally:.1f} goals"
)




raphinha_history = analysis_df[
  (analysis_df["player"] == "Raphinha") &
  (analysis_df["season"] != "2026/2027")
]

historical_goals = raphinha_history["Performance_Gls"].sum()
historical_minutes = raphinha_history["Playing Time_Min"].sum()

historical_goals_per_90 = (historical_goals / historical_minutes) * 90

print(f"Raphinha's Historical goals/90: {historical_goals_per_90:.3f}")


"""
3 SCENARIOS FOR RAPHINHA'S PROJECTED GOAL TALLY
1. Optimisitc -- raphinha maintains his current goals/90 rate (plays 90 minutes every remaining la liga game)
2. Conservative -- raphinha plays his avg minutes per game for the remaining la liga games
3. Pessimistic -- raphinha drops off and plays at his historical goals/90 rate for the remaining la liga games
"""
scenarios = {
    "optimistic": {
        "goals_per_90": raphinha["Calculated_Gls_Per_90"],
        "minutes_per_game": 90
    },
    "middle": {
        "goals_per_90": (
            historical_goals_per_90 +
            raphinha["Calculated_Gls_Per_90"]
        ) / 2,
        "minutes_per_game": raphinha["avg_minutes_per_game"]
    },
    "conservative": {
        "goals_per_90": historical_goals_per_90,
        "minutes_per_game": raphinha["avg_minutes_per_game"]
    }
}
output = {}
for scenario, assumptions in scenarios.items():
  raphinha_projection = round(float(projected_goal_tally(games_remaining=20,
                                             current_goals=int(raphinha["Performance_Gls"]),
                                             current_minutes=int(raphinha["Playing Time_Min"]),
                                             goals_per_90=assumptions["goals_per_90"],
                                             avg_minutes_per_game=assumptions["minutes_per_game"])), 3)
  output[scenario] = raphinha_projection
print(f"Raphinha's projected goal tally under different scenarios: {output}")

# Adjusted
r_current = raphinha["Calculated_Gls_Per_90"]
r_historical = historical_goals_per_90
minutes_current = raphinha["Playing Time_Min"]
minutes_historical = historical_minutes

w = minutes_current / (minutes_current + minutes_historical)

r_adjusted = round(float((w * r_current) + ((1 - w) * r_historical)), 3)
print(r_adjusted)

weighted_projection = round(float(projected_goal_tally(games_remaining=20,
                                                      current_goals=int(raphinha["Performance_Gls"]),
                                                      current_minutes=int(raphinha["Playing Time_Min"]),
                                                      goals_per_90=r_adjusted,
                                                      avg_minutes_per_game=raphinha["avg_minutes_per_game"])), 3)
print(weighted_projection)
