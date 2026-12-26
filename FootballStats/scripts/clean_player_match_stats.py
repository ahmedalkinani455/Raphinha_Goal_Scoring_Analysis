import pandas as pd
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

df = pd.read_csv(
    DATA / "LaLiga_player_match_stats_2022_2027.csv",
    header=[0, 1, 2],
    low_memory=False,
)

player_name = "Raphinha"
player_column = next(column for column in df.columns if column[-1] == "player")
player_df = df.loc[df[player_column] == player_name]
player_df.columns = [
    "-".join(
        str(level)
        for level in column
        if not str(level).startswith("Unnamed")
    )
    for column in player_df.columns
]

print(player_df.head())

csv_path = DATA / "LaLiga_Raphinha_match_stats_2022_2027.csv"
player_df.to_csv(csv_path, index=False)
print(f"Saved {len(player_df)} rows to {csv_path}")
print("================================================================")
print(player_df.head())

print(player_df.shape)
print(player_df.describe())

print(player_df.columns.tolist())
print(player_df.head().to_string(index=False))




player_df['min'] = pd.to_numeric(player_df["min"], errors='coerce')
player_df["Performance-Gls"] = pd.to_numeric(
    player_df["Performance-Gls"], errors="coerce"
)

season_summary = player_df.groupby("season").agg(
  appearances=("game_id", "nunique"),
  total_minutes=("min", "sum"),
  total_goals=("Performance-Gls", "sum")
).reset_index()
print(season_summary.to_string(index=False))

season_2223 = season_summary.loc[season_summary["season"] == 2223]

gp90_2223 = (
    season_2223["total_goals"].iloc[0]
    / season_2223["total_minutes"].iloc[0]
    * 90
)
print(f"Goals per 90 minutes in 2022/2023: {gp90_2223:.3f}")

season_2324 = season_summary.loc[season_summary["season"] == 2324]
gp90_2324 = (season_2324["total_goals"].iloc[0] / season_2324["total_minutes"].iloc[0]) * 90
print(f"Goals per 90 minutes in 2023/2024: {gp90_2324:.3f}")

season_2425 = season_summary.loc[season_summary["season"] == 2425]
gp90_2425 = (season_2425["total_goals"].iloc[0] / season_2425["total_minutes"].iloc[0]) * 90
print(f"Goals per 90 minutes in 2024/2025: {gp90_2425:.3f}")

season_2526 = season_summary.loc[season_summary["season"] == 2526]
gp90_2526 = (season_2526["total_goals"].iloc[0] / season_2526["total_minutes"].iloc[0]) * 90
print(f"Goals per 90 minutes in 2025/2026: {gp90_2526:.3f}")

season_2627 = season_summary.loc[season_summary["season"] == 2627]
gp90_2627 = (season_2627["total_goals"].iloc[0] / season_2627["total_minutes"].iloc[0]) * 90
print(f"Goals per 90 minutes in 2026/2027: {gp90_2627:.3f}")
