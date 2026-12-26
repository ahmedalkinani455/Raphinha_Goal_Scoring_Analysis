import pandas as pd
import soccerdata as sd
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / 'data'

seasons = ['2022/2023', '2023/2024', '2024/2025', '2025/2026', '2026/2027']
player_stats = sd.FBref(leagues='ESP-La Liga', seasons=seasons)
df = player_stats.read_player_season_stats()
raphinha_stats = df.xs('Raphinha', level='player', drop_level=False).sort_index()

csv_path = DATA / 'LaLiga_Raphinha_stats_2022_2027.csv'
raphinha_stats.to_csv(csv_path)
print(f'Saved {len(raphinha_stats)} rows to {csv_path}')


messi_season = ['2011/2012']
messi_season_stats = sd.FBref(leagues='ESP-La Liga', seasons=messi_season)
messi_stats = messi_season_stats.read_player_season_stats()
messi_stats = messi_stats.xs('Lionel Messi', level='player', drop_level=False).sort_index()
csv_path_messi = DATA / 'LaLiga_Messi_stats_2011_2012.csv'
messi_stats.to_csv(csv_path_messi)
print(f'Saved {len(messi_stats)} rows to {csv_path_messi}')

combined_stats = pd.concat([messi_stats, raphinha_stats]).sort_index(level='season')
combined_csv_path = DATA / 'LaLiga_Messi_Raphinha_stats.csv'
combined_stats.to_csv(combined_csv_path)
print(f'Saved {len(combined_stats)} rows to {combined_csv_path}')
