# analyze.py
# SUMMARY: km since last service matters most (broken cars: ~11,700 km vs ~7,300 healthy), then hard driving (daily km, load factor).
# Total mileage and age do NOT matter: broken and healthy cars have the same averages (53,400 km, 5.9 years).
#
# Steps: 1) compare broken vs healthy cars per column, 2) keep only columns that separate them,
# 3) score each car 0-100 from those columns, 4) print the 10 riskiest cars.

import pandas as pd

MIN_SEPARATION = 0.10   # a column must beat a coin flip (AUC 0.5) by at least this much to count


def separation(values: pd.Series, broke: pd.Series) -> float:
    """Chance that a random broken car has a higher value than a random healthy one (0.5 = none)."""
    a, b = values[broke], values[~broke]
    wins = sum((b < x).sum() + 0.5 * (b == x).sum() for x in a)
    return wins / (len(a) * len(b))


def compare_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Step 1: compare the broken and healthy groups, column by column."""
    broke = df["broke_down"] == 1
    columns = [c for c in df.columns if c not in ("car_id", "broke_down")]
    rows = []
    for c in columns:
        rows.append({
            "column": c,
            "broken_mean": df.loc[broke, c].mean(),
            "healthy_mean": df.loc[~broke, c].mean(),
            "separation": separation(df[c], broke),
        })
    report = pd.DataFrame(rows).set_index("column")
    report["strength"] = (report["separation"] - 0.5).abs()
    report["separates"] = report["strength"] >= MIN_SEPARATION
    return report


def score_cars(df: pd.DataFrame, report: pd.DataFrame):
    """Step 2: score every car 0-100 from the separating columns only.

    Returns (df with a "risk" column, the column weights).
    """
    used = report[report["separates"]]
    weights = used["strength"] / used["strength"].sum()
    # Percentile rank (0-1) makes the columns comparable and ignores outliers; +1 sign = higher is riskier.
    sign = (used["separation"] > 0.5).map({True: 1, False: -1})
    ranks = pd.DataFrame({c: df[c].rank(pct=True) if sign[c] > 0 else 1 - df[c].rank(pct=True) for c in used.index})
    scored = df.copy()
    scored["risk"] = (ranks * weights).sum(axis=1) * 100
    return scored, weights


def analyze(path: str = "fleet_history.csv"):
    """Run the whole analysis. Returns (scored cars, column report, weights)."""
    df = pd.read_csv(path)
    report = compare_columns(df)
    scored, weights = score_cars(df, report)
    return scored, report, weights


def main() -> None:
    df, report, weights = analyze()
    broke = df["broke_down"] == 1
    print(f"{len(df)} cars, {broke.sum()} broke down\n")
    print(report.round(2).to_string(), "\n")
    print("Score weights:", ", ".join(f"{c} {w:.0%}" for c, w in weights.items()), "\n")
    print(f"Check: the score on its own separates broken from healthy cars with {separation(df['risk'], broke):.2f} "
          "(0.5 = useless, 1.0 = perfect)\n")

    # Step 3: rank, highest risk first.
    top = df.sort_values("risk", ascending=False).head(10)
    print("Top 10 riskiest cars:")
    print(top[["car_id", "risk", "km_since_service", "avg_daily_km", "load_factor", "broke_down"]]
          .round({"risk": 1}).to_string(index=False))


if __name__ == "__main__":
    main()
