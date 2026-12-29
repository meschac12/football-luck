"""
Unluckiest player in football: stress test
-------------------------------------------
Reads players.csv (one row per player, three raw factor values),
builds the main ranking, then reruns it 11 different ways to check
that the result does not depend on any one choice in the method.

Run it with:   python stress_test.py
Needs:         pip install -r requirements.txt
Saves:         results/ranking.csv and results/stress_test_ranks.csv
"""

import os
import pandas as pd
from scipy.stats import spearmanr

FACTORS = ["injury_rate", "runners_up_rate", "bad_timing_per_exit"]
ESTIMATED_INJURY_PLAYER = "Gaizka Mendieta"   # his injury figure came from press reports


# ---------- Step 1: load the data ----------
df = pd.read_csv("players.csv")

# A blank bad-timing value means the player never left his club (Totti, Maldini...).
df["one_club"] = df["bad_timing_per_exit"].isna()


# ---------- Step 2: helper functions ----------
def percentile(series):
    """Turn raw values into 0-1 percentiles. Ties share the average rank.
    Blanks stay blank (missing data is never treated as zero)."""
    ranks = series.rank(method="average")          # 1 = lowest value
    return (ranks - 1) / (series.count() - 1)


def unluckiness(data, weights=(1, 1, 1), one_club_value=0.5, injury=None):
    """Score every player: a weighted average of the three factor percentiles."""
    pct = pd.DataFrame({
        "inj": percentile(injury if injury is not None else data["injury_rate"]),
        "ru":  percentile(data["runners_up_rate"]),
        "bt":  percentile(data["bad_timing_per_exit"]),
    })
    # One-club players get a set value for bad timing (neutral 50% in the main method).
    if one_club_value is not None:
        pct.loc[data["one_club"], "bt"] = one_club_value

    w = pd.Series(weights, index=["inj", "ru", "bt"])
    used = pct.notna() * w                          # weight only where data exists
    return (pct.fillna(0) * w).sum(axis=1) / used.sum(axis=1)


def zscore_version(data):
    """Alternative method: z-scores of the raw values instead of percentiles."""
    z = (data[FACTORS] - data[FACTORS].mean()) / data[FACTORS].std(ddof=0)
    z.loc[data["one_club"], "bad_timing_per_exit"] = 0   # neutral = average
    return z.mean(axis=1, skipna=True)


def rank_of(score):
    """1 = unluckiest."""
    return score.rank(ascending=False, method="min").astype(int)


# ---------- Step 3: the main ranking ----------
df["score"] = unluckiness(df)
df["rank"] = rank_of(df["score"])
top10 = df.sort_values("rank").head(10)

print("MAIN RANKING (top 10)")
for _, r in top10.iterrows():
    print(f"{r['rank']:>3}. {r['player']:<22} {r['score']*100:5.1f}")


# ---------- Step 4: the 11 stress tests ----------
injury_without_estimate = df["injury_rate"].where(df["player"] != ESTIMATED_INJURY_PLAYER)

tests = {
    "One-club players ranked on two factors": unluckiness(df, one_club_value=None),
    "One-club players given 0 for bad timing": unluckiness(df, one_club_value=0.0),
    "One-club players given 100 for bad timing": unluckiness(df, one_club_value=1.0),
    "Injuries removed":            unluckiness(df, weights=(0, 1, 1)),
    "Runners-up removed":          unluckiness(df, weights=(1, 0, 1)),
    "Bad timing removed":          unluckiness(df, weights=(1, 1, 0)),
    "Injuries counted double":     unluckiness(df, weights=(2, 1, 1)),
    "Runners-up counted double":   unluckiness(df, weights=(1, 2, 1)),
    "Bad timing counted double":   unluckiness(df, weights=(1, 1, 2)),
    "Estimated injury figure removed": unluckiness(df, injury=injury_without_estimate),
    "Raw values instead of rankings":  zscore_version(df),
}

# ---------- Step 5: report ----------
results = pd.DataFrame({name: rank_of(s) for name, s in tests.items()})
results.index = df["player"]

print("\nRANK OF THE MAIN TOP 10 IN EACH TEST")
print(results.loc[top10["player"]].T.to_string())

print("\nHOW SIMILAR EACH TEST IS TO THE MAIN RANKING (Spearman, 1.0 = identical)")
for name, s in tests.items():
    rho = spearmanr(df["score"], s).correlation
    print(f"  {name:<45} {rho:.3f}")

leader = top10.iloc[0]["player"]
in_top3 = (results.loc[leader] <= 3).sum()
print(f"\n{leader} finished in the top 3 in {in_top3} of {len(tests)} tests.")


# ---------- Step 6: save the results ----------
os.makedirs("results", exist_ok=True)
out = df[["rank", "player", "score"] + FACTORS].copy()
out["score"] = (out["score"] * 100).round(1)
out.sort_values(["rank", "player"]).to_csv("results/ranking.csv", index=False)
results.to_csv("results/stress_test_ranks.csv")
print("\nSaved results/ranking.csv and results/stress_test_ranks.csv")
