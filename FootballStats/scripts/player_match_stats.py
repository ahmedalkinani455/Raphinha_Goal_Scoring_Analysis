import soccerdata as sd
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

'''fbref = sd.FBref(leagues="ESP-La Liga", seasons=["2022/2023", "2023/2024", "2024/2025", "2025/2026", "2026/2027"])

df = fbref.read_player_match_stats()

csv_path = DATA / "LaLiga_player_match_stats_2022_2027.csv"
df.to_csv(csv_path)
print(f"Saved {len(df)} rows to {csv_path}")'''


fbref_20112012 = sd.FBref(leagues="ESP-La Liga", seasons="2011/2012")
df_20112012 = fbref_20112012.read_player_match_stats()

csv_path_20112012 = DATA / "LaLiga_player_match_stats_2011_2012.csv"

df_20112012.to_csv(csv_path_20112012)
print(f"Saved {len(df_20112012)} rows to {csv_path_20112012}")
