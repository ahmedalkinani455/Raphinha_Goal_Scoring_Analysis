from pathlib import Path
from sklearn.linear_model import LinearRegression
import pandas as pd
import numpy as np

DATA = Path(__file__).resolve().parent.parent / 'data'

df = pd.read_csv(DATA / "LaLiga_Raphinha_match_stats_2022_2027.csv")
np.random.seed(42)

print(df.head())
print(df.columns.tolist())

season_summary = df.groupby("season").agg(
  total_goals=("Performance-Gls", "sum"),
  total_minutes=("min", "sum"),
  appearances=("game_id", "nunique")
).reset_index()

season_summary["goals_per_90"] = (
  season_summary["total_goals"] / season_summary["total_minutes"]
) * 90

print(season_summary.to_string(index=False))

current_goals = int(season_summary.iloc[-1]["total_goals"])
current_minutes_per_appearance = float(
  season_summary.iloc[-1]["avg_minutes_per_appearance"]
  if "avg_minutes_per_appearance" in season_summary
  else season_summary.iloc[-1]["total_minutes"] / season_summary.iloc[-1]["appearances"]
)
current_appearances = int(season_summary.iloc[-1]["appearances"])
target_goals = 51
remaining_matches = 20


# Backtest: predict each season from the pooled scoring rate of all prior seasons.
backtest_results = []
for i in range(1, len(season_summary)):
  historical_data = season_summary.iloc[:i]
  target_season = season_summary.iloc[i]

  predicted_rate = (historical_data["total_goals"].sum() / historical_data["total_minutes"].sum()) * 90
  actual_rate = target_season["goals_per_90"]

  errors = predicted_rate - actual_rate
  backtest_results.append({
    "season": target_season["season"],
    "predicted_goals_per_90": predicted_rate,
    "actual_goals_per_90": actual_rate,
    "abs_error": abs(errors)
})

backtest_df = pd.DataFrame(backtest_results)
print("Backtest Results: ")
print(backtest_df.round(3).to_string(index=False))
mae_backtest = backtest_df["abs_error"].mean()
print(f"Mean Absolute Error (MAE) for backtesting: {mae_backtest:.3f}")

# Backtest: predict each season using only the immediately preceding season's rate.
recent_results = []

for i in range(1, len(season_summary)):
  target_season = season_summary.iloc[i]
  predicted_rate = season_summary.iloc[i - 1]["goals_per_90"]
  actual_rate = target_season["goals_per_90"]

  recent_results.append({
    "season": target_season["season"],
    "predicted": predicted_rate,
    "actual": actual_rate,
    "abs_error": abs(predicted_rate - actual_rate)
  })

recent_df = pd.DataFrame(recent_results)
print("Recent Results: ")
print(recent_df.round(3).to_string(index=False))
mae_recent = recent_df["abs_error"].mean()
print(f"Mean Absolute Error (MAE) for recent seasons: {mae_recent:.3f}")


# Backtest: give more recent historical seasons greater weight.
weighted_results = []

for i in range(1, len(season_summary)):
  historical_data = season_summary.iloc[:i]
  target_season = season_summary.iloc[i]

  weights = range(1, i + 1)
  weighted_goals = sum(historical_data["total_goals"] * list(weights))
  weighted_minutes = sum(historical_data["total_minutes"] * list(weights))
  predicted_rate = (weighted_goals / weighted_minutes) * 90
  actual_rate = target_season["goals_per_90"]

  weighted_results.append({
    "season": target_season["season"],
    "predicted": predicted_rate,
    "actual": actual_rate,
    "abs_error": abs(predicted_rate - actual_rate)
  })

weighted_df = pd.DataFrame(weighted_results)
print("Weighted Results: ")
print(weighted_df.round(3).to_string(index=False))
mae_weighted = weighted_df["abs_error"].mean()
print(f"Mean Absolute Error (MAE) for weighted approach: {mae_weighted:.3f}")

# Backtest: extrapolate a linear trend in historical goals-per-90 rates.
trend_results = []

for i in range(1, len(season_summary)):
  historical_data = season_summary.iloc[:i]
  target_season = season_summary.iloc[i]

  X = list(range(i))
  Y = historical_data["goals_per_90"].to_numpy(dtype=float)

  X = [[value] for value in X]

  model = LinearRegression()
  model.fit(X, Y)

  predicted_rate = model.predict(np.array([[i]]))[0]

  actual_rate = target_season["goals_per_90"]

  trend_results.append({
    "season": target_season["season"],
    "predicted": predicted_rate,
    "actual": actual_rate,
    "abs_error": abs(predicted_rate - actual_rate)
  })

trend_df = pd.DataFrame(trend_results)

print("Linear Trend Results:")
print(trend_df.round(3).to_string(index=False))

mae_trend = trend_df["abs_error"].mean()
print(f"Mean Absolute Error (MAE) for Linear Model Approach: {mae_trend:.3f}")

prediction_comparison = trend_df[["season", "predicted", "actual"]].rename(
  columns={"predicted": "trend_prediction", "actual": "actual_rate"}
).merge(
  recent_df[["season", "predicted"]].rename(
    columns={"predicted": "recent_prediction"}
  ),
  on="season",
  validate="one_to_one"
)

# Compare blends of the linear-trend and previous-season predictions.
alpha_values = [0, 0.25, 0.5, 0.75, 1]
alpha_results = []

for alpha in alpha_values:
  blended_results = prediction_comparison.copy()
  blended_results["alpha"] = alpha
  blended_results["predicted"] = (
    alpha * blended_results["trend_prediction"]
    + (1 - alpha) * blended_results["recent_prediction"]
  )
  blended_results["abs_error"] = (
    blended_results["predicted"] - blended_results["actual_rate"]
  ).abs()
  alpha_results.append(blended_results)

alpha_df = pd.concat(alpha_results, ignore_index=True)
print("Hybrid Results by alpha:")
print(
  alpha_df[["alpha", "season", "predicted", "actual_rate", "abs_error"]]
  .round(3)
  .to_string(index=False)
)

alpha_mae_df = (
  alpha_df.groupby("alpha", as_index=False)
  .agg(mae=("abs_error", "mean"))
)
print("MAE by alpha:")
print(alpha_mae_df.round(3).to_string(index=False))


season_summary["avg_minutes_per_appearance"] = (
    season_summary["total_minutes"]
    / season_summary["appearances"]
)

print(
    season_summary[
        ["season", "appearances", "total_minutes",
         "avg_minutes_per_appearance"]
    ].to_string(index=False)
)


# Backtest playing time using pooled, most-recent, and linear-trend estimates.
minutes_result = []

for i in range(1, len(season_summary)):
  historical_data = season_summary.iloc[:i]
  target_season = season_summary.iloc[i]

  actual_minutes = target_season["avg_minutes_per_appearance"]

  pooled_prediction = (historical_data["total_minutes"].sum() / historical_data["appearances"].sum())

  recent_prediction = historical_data.iloc[-1]["avg_minutes_per_appearance"]

  X = [[j] for j in range(i)]
  y = historical_data["avg_minutes_per_appearance"].values

  model = LinearRegression()
  model.fit(X, y)

  trend_prediction = model.predict([[i]])[0]

  minutes_result.append({
    "season":target_season["season"],
    "actual": actual_minutes,
    "pooled": pooled_prediction,
    "recent": recent_prediction,
    "trend": trend_prediction
  })

minutes_df = pd.DataFrame(minutes_result)

for model_name in ["pooled", "recent", "trend"]:
  mae = abs(minutes_df[model_name] - minutes_df["actual"]).mean()

  print(f"{model_name} MAE: {mae:.3f} minutes")

print("Minutes Backtest: ")
print(minutes_df.round(3).to_string(index=False))


historical_minutes_per_appearance = (
    season_summary.iloc[:-1]["total_minutes"].sum()
    / season_summary.iloc[:-1]["appearances"].sum()
)

current_minutes_per_appearance = (
    season_summary.iloc[-1]["avg_minutes_per_appearance"]
)

remaining_matches = 20

expected_remaining_minutes = (
    remaining_matches * historical_minutes_per_appearance
)

print(
    f"Historical average: "
    f"{historical_minutes_per_appearance:.2f}"
)

print(
    f"Current average: "
    f"{current_minutes_per_appearance:.2f}"
)

print(
    f"Expected remaining minutes: "
    f"{expected_remaining_minutes:.2f}"
)


# Project final goals using alternative scoring-rate estimates and expected minutes.
current_goals = int(season_summary.iloc[-1]["total_goals"])

remaining_minutes = (
    remaining_matches * current_minutes_per_appearance
)

scoring_rates = {
    "Historical trend": float(trend_df.iloc[-1]["predicted"]),
    "Current scoring rate": float(season_summary.iloc[-1]["goals_per_90"]),
    "Historical average": float(backtest_df.iloc[-1]["predicted_goals_per_90"]),
}

for name, rate in scoring_rates.items():

    projected_goals = (
        current_goals
        + rate * remaining_minutes / 90
    )

    print(
        f"{name}: {projected_goals:.2f} goals"
    )


# Project final goals for several possible numbers of remaining appearances.
remaining_appearances = [12, 14, 16, 18, 20]

minutes_per_appearance = (
    season_summary.iloc[-1]["avg_minutes_per_appearance"]
)
# Calculate the scoring rate per 90 needed to reach the target goal total.
current_goals = int(season_summary.iloc[-1]["total_goals"])

scoring_rate = float(season_summary.iloc[-1]["goals_per_90"])

for appearances in remaining_appearances:

    remaining_minutes = (
        appearances * minutes_per_appearance
    )

    projected_goals = (
        current_goals
        + scoring_rate * remaining_minutes / 90
    )

    print(
        f"{appearances} appearances: "
        f"{projected_goals:.2f} goals"
    )


current_goals = int(season_summary.iloc[-1]["total_goals"])
target_goals = 51

minutes_per_appearance = (
    season_summary.iloc[-1]["avg_minutes_per_appearance"]
)

remaining_appearances = [12, 14, 16, 18, 20]

for appearances in remaining_appearances:

    remaining_minutes = (
        appearances * minutes_per_appearance
    )

    required_goals_per_90 = (
        (target_goals - current_goals)
        / remaining_minutes
        * 90
    )

    print(
        f"{appearances} appearances: "
        f"{required_goals_per_90:.2f} goals/90 required"
    )


# Summarize observed per-match goals and minutes for descriptive comparisons.
match_summary = df.groupby("game_id").agg(
    goals=("Performance-Gls", "sum"),
    minutes=("min", "sum")
).reset_index()

print(match_summary["goals"].describe())

print("\nGoals per appearance:")
print(match_summary["goals"].value_counts().sort_index())

print("\nMatches without scoring:")
print((match_summary["goals"] == 0).sum())


# Build season-specific appearances for the current-season analyses below.
match_summary = df.groupby(
    ["season", "game_id"]
).agg(
    goals=("Performance-Gls", "sum"),
    minutes=("min", "sum")
).reset_index()

current_season = match_summary[
    match_summary["season"] == season_summary.iloc[-1]["season"]
]

# Bootstrap paired goals and minutes to illustrate a sampled scoring rate.
paired_appearances = current_season[
    ["goals", "minutes"]
].to_numpy()
print("PAIRED APPEARANCES: ", paired_appearances[:5])
sample = paired_appearances[
    np.random.choice(
        len(paired_appearances),
        size=current_appearances,
        replace=True
    )
]

print(sample)
sample_goals = sample[:, 0].sum()
sample_minutes = sample[:, 1].sum()

scoring_rate = (
    sample_goals / sample_minutes * 90
)

print("Sample goals:", sample_goals)
print("Sample minutes:", sample_minutes)
print("Scoring rate:", scoring_rate)

# Describe the current season's observed scoring distribution and scoring rates.
print("Current-season scoring distribution:")
print(
    current_season["goals"]
    .value_counts()
    .sort_index()
)

print("\nCurrent-season summary:")
print(current_season["goals"].describe())

print("\nScoreless appearances:")
print((current_season["goals"] == 0).sum())


historical_scoring_matches = match_summary[
    match_summary["season"] != season_summary.iloc[-1]["season"]
]

historical_scoring_matches = historical_scoring_matches[
    historical_scoring_matches["goals"] > 0
]

current_scoring_matches = current_season[
    current_season["goals"] > 0
]

print(
    "Historical goals per scoring appearance:",
    historical_scoring_matches["goals"].mean()
)

print(
    "Current goals per scoring appearance:",
    current_scoring_matches["goals"].mean()
)


print(
    current_season[
        ["goals", "minutes"]
    ].sort_values(
        by="goals",
        ascending=False
    ).to_string(index=False)
)


scoring_efficiency = current_season.groupby("goals").agg(
    appearances=("goals", "count"),
    total_goals=("goals", "sum"),
    total_minutes=("minutes", "sum")
).reset_index()

scoring_efficiency["goals_per_90"] = (
    scoring_efficiency["total_goals"]
    / scoring_efficiency["total_minutes"]
    * 90
)

print(scoring_efficiency.to_string(index=False))


goal_probabilities = (
    current_season["goals"]
    .value_counts(normalize=True)
    .sort_index()
)

print("Goal probabilities:")
print(goal_probabilities)

print("\nExpected goals per appearance:")
print(current_season["goals"].mean())


# Simulation: sample future goals directly from the observed goal-count distribution.

simulations = 100000
remaining_appearances = 20
np.random.seed(42)

simulated_goals = np.random.choice(
    goal_probabilities.index,
    size=(simulations, remaining_appearances),
    p=goal_probabilities.values
)

total_future_goals = simulated_goals.sum(axis=1)

final_goals = current_goals + total_future_goals

print("Mean projected goals:", final_goals.mean())
print("Median projected goals:", np.median(final_goals))

print("Probability of reaching 50:",
      (final_goals >= 50).mean() * 100)

print("Probability of surpassing 50:",
      (final_goals >= 51).mean() * 100)

print("5th percentile:", np.percentile(final_goals, 5))
print("95th percentile:", np.percentile(final_goals, 95))



# Simulation: compare Poisson goal projections at historical versus current minutes.
np.random.seed(42)

simulations = 100000
remaining_appearances = 20
current_goals = int(season_summary.iloc[-1]["total_goals"])
scoring_rate = float(season_summary.iloc[-1]["goals_per_90"])

minutes_scenarios = {
    "Historical minutes": float(historical_minutes_per_appearance),
    "Current minutes": float(current_minutes_per_appearance),
}

for name, minutes in minutes_scenarios.items():

    expected_goals_per_appearance = (
        scoring_rate * minutes / 90
    )

    simulated_goals = np.random.poisson(
        lam=expected_goals_per_appearance,
        size=(simulations, remaining_appearances)
    )

    final_goals = current_goals + simulated_goals.sum(axis=1)

    print(f"\n{name}")
    print("Mean:", final_goals.mean())
    print("Median:", np.median(final_goals))
    print("Probability of 50+:", (final_goals >= 50).mean() * 100)
    print("Probability of 51+:", (final_goals >= 51).mean() * 100)
    print("5th percentile:", np.percentile(final_goals, 5))
    print("95th percentile:", np.percentile(final_goals, 95))



# Simulation: bootstrap scoring rates while holding future minutes at their average.
np.random.seed(42)

simulations = 100000
remaining_appearances = 20
current_goals = int(season_summary.iloc[-1]["total_goals"])

current_minutes_per_appearance = float(
    season_summary.iloc[-1]["avg_minutes_per_appearance"]
)

bootstrap_rates = []
final_goals = []

for i in range(simulations):

    # Resample the observed current-season appearances
    sample = current_season.sample(
        n=current_appearances,
        replace=True
    )

    # Recalculate the scoring rate
    scoring_rate = (
        sample["goals"].sum()
        / sample["minutes"].sum()
        * 90
    )

    bootstrap_rates.append(scoring_rate)

    # Simulate future goals using this resampled rate
    expected_goals = (
        scoring_rate
        * current_minutes_per_appearance
        / 90
    )

    future_goals = np.random.poisson(
        lam=expected_goals,
        size=remaining_appearances
    ).sum()

    final_goals.append(
        current_goals + future_goals
    )

final_goals = np.array(final_goals)
bootstrap_rates = np.array(bootstrap_rates)

print("Scoring rate uncertainty:")
print("Mean:", bootstrap_rates.mean())
print("5th percentile:", np.percentile(bootstrap_rates, 5))
print("95th percentile:", np.percentile(bootstrap_rates, 95))

print("\nFinal goal projections:")
print("Mean:", final_goals.mean())
print("Median:", np.median(final_goals))
print("Probability of 50+:", (final_goals >= 50).mean() * 100)
print("Probability of 51+:", (final_goals >= 51).mean() * 100)
print("5th percentile:", np.percentile(final_goals, 5))
print("95th percentile:", np.percentile(final_goals, 95))



import numpy as np

# Simulation: bootstrap scoring rates and vary future minutes using observed matches.
np.random.seed(42)

simulations = 100000
remaining_appearances = 20
current_goals = int(season_summary.iloc[-1]["total_goals"])

final_goals_variable = []

for i in range(simulations):

    # Bootstrap the scoring rate
    sample = current_season.sample(
        n=current_appearances,
        replace=True
    )

    scoring_rate = (
        sample["goals"].sum()
        / sample["minutes"].sum()
        * 90
    )

    # Simulate minutes in future appearances
    future_minutes = np.random.choice(
        current_season["minutes"].values,
        size=remaining_appearances,
        replace=True
    )

    # Simulate goals based on minutes played
    expected_goals = (
        scoring_rate * future_minutes / 90
    )

    future_goals = np.random.poisson(
        lam=expected_goals
    ).sum()

    final_goals_variable.append(
        current_goals + future_goals
    )

final_goals_variable = np.array(final_goals_variable)

print("Variable playing-time model:")
print("Mean:", final_goals_variable.mean())
print("Median:", np.median(final_goals_variable))
print("Probability of 50+:",
      (final_goals_variable >= 50).mean() * 100)
print("Probability of 51+:",
      (final_goals_variable >= 51).mean() * 100)
print("5th percentile:",
      np.percentile(final_goals_variable, 5))
print("95th percentile:",
      np.percentile(final_goals_variable, 95))




# Simulation: include historical availability when projecting future appearances.
np.random.seed(42)

simulations = 100000
remaining_matches = 20
current_goals = int(season_summary.iloc[-1]["total_goals"])

# Historical appearance rate from completed seasons
historical_appearances = int(
    season_summary.iloc[:-1]["appearances"].sum()
)
completed_season_count = len(season_summary.iloc[:-1])
historical_matches = completed_season_count * 38

appearance_probability = (
    historical_appearances / historical_matches
)

final_goals_availability = []

for i in range(simulations):

    # 1. Estimate scoring rate using bootstrap
    sample = current_season.sample(
        n=current_appearances,
        replace=True
    )

    scoring_rate = (
        sample["goals"].sum()
        / sample["minutes"].sum()
        * 90
    )

    # 2. Simulate how many fixtures he appears in
    future_appearances = np.random.binomial(
        n=remaining_matches,
        p=appearance_probability
    )

    # 3. Simulate minutes in those appearances
    future_minutes = np.random.choice(
        current_season["minutes"].values,
        size=future_appearances,
        replace=True
    )

    # 4. Simulate future goals
    expected_goals = (
        scoring_rate * future_minutes / 90
    )

    future_goals = np.random.poisson(
        lam=expected_goals
    ).sum()

    final_goals_availability.append(
        current_goals + future_goals
    )

final_goals_availability = np.array(
    final_goals_availability
)

print("Historical appearance probability:",
      appearance_probability * 100)

print("Expected future appearances:",
      remaining_matches * appearance_probability)

print("Mean final goals:",
      final_goals_availability.mean())

print("Median final goals:",
      np.median(final_goals_availability))

print("Probability of 50+:",
      (final_goals_availability >= 50).mean() * 100)

print("Probability of 51+:",
      (final_goals_availability >= 51).mean() * 100)

print("5th percentile:",
      np.percentile(final_goals_availability, 5))

print("95th percentile:",
      np.percentile(final_goals_availability, 95))








# Sensitivity test: bootstrap scoring rates under several assumed availability levels.
import numpy as np

np.random.seed(42)

simulations = 100000
remaining_matches = 20
current_goals = int(season_summary.iloc[-1]["total_goals"])

availability_scenarios = [0.70, 0.80, 0.90, 1.00]

for availability in availability_scenarios:

    final_goals = []

    for i in range(simulations):

        sample = current_season.sample(
            n=current_appearances,
            replace=True
        )

        scoring_rate = (
            sample["goals"].sum()
            / sample["minutes"].sum()
            * 90
        )

        future_appearances = np.random.binomial(
            n=remaining_matches,
            p=availability
        )

        future_minutes = np.random.choice(
            current_season["minutes"].values,
            size=future_appearances,
            replace=True
        )

        expected_goals = (
            scoring_rate * future_minutes / 90
        )

        future_goals = np.random.poisson(
            lam=expected_goals
        ).sum()

        final_goals.append(
            current_goals + future_goals
        )

    final_goals = np.array(final_goals)

    print(f"\nAvailability: {availability:.0%}")
    print("Expected appearances:",
          remaining_matches * availability)
    print("Mean goals:", final_goals.mean())
    print("Probability of 51+:",
          (final_goals >= 51).mean() * 100)



print("======================================================================")

# Simulation: bootstrap paired goal-minute records and Poisson-model future goals.
np.random.seed(42)

simulations = 100000
remaining_matches = 20
current_goals = int(season_summary.iloc[-1]["total_goals"])

availability_scenarios = [0.70, 0.80, 0.90, 1.00]

for availability in availability_scenarios:

    final_goals = []

    for i in range(simulations):

        # Bootstrap the observed paired appearances
        sample_indices = np.random.choice(
            len(paired_appearances),
            size=current_appearances,
            replace=True
        )

        sample = paired_appearances[sample_indices]

        # Estimate scoring rate
        sample_goals = sample[:, 0].sum()
        sample_minutes = sample[:, 1].sum()

        scoring_rate = (
            sample_goals / sample_minutes * 90
        )

        # Simulate availability
        future_appearances = np.random.binomial(
            n=remaining_matches,
            p=availability
        )

        # Sample complete future appearance records
        future_indices = np.random.choice(
            len(paired_appearances),
            size=future_appearances,
            replace=True
        )

        future_sample = paired_appearances[future_indices]

        if i == 0:
                  print("Bootstrap sample:")
                  print(sample)

                  print("Future sample:")
                  print(future_sample)

        # Preserve sampled playing time
        future_minutes = future_sample[:, 1]

        # Simulate goals
        expected_goals = (
            scoring_rate * future_minutes / 90
        )

        future_goals = np.random.poisson(
            lam=expected_goals
        ).sum()

        final_goals.append(
            current_goals + future_goals
        )

    final_goals = np.array(final_goals)

    print(f"\nAvailability: {availability:.0%}")
    print("Expected appearances:",
          remaining_matches * availability)
    print("Mean goals:", final_goals.mean())
    print("Probability of 51+:",
          (final_goals >= 51).mean() * 100)


# Simulation: resample observed match goal totals directly under availability scenarios.
np.random.seed(42)

simulations = 100000
remaining_matches = 20
current_goals = int(season_summary.iloc[-1]["total_goals"])

availability_scenarios = [0.70, 0.80, 0.90, 1.00]

for availability in availability_scenarios:

    final_goals = []

    for i in range(simulations):

        future_appearances = np.random.binomial(
            n=remaining_matches,
            p=availability
        )

        future_indices = np.random.choice(
            len(paired_appearances),
            size=future_appearances,
            replace=True
        )

        future_sample = paired_appearances[future_indices]

        future_goals = future_sample[:, 0].sum()

        final_goals.append(
            current_goals + future_goals
        )

    final_goals = np.array(final_goals)

    print(f"\nAvailability: {availability:.0%}")
    print("Expected appearances:",
          remaining_matches * availability)
    print("Mean goals:", final_goals.mean())
    print("Probability of 51+:",
          (final_goals >= 51).mean() * 100)
    print("5th percentile:",
          np.percentile(final_goals, 5))
    print("95th percentile:",
          np.percentile(final_goals, 95))
