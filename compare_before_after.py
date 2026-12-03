import pandas as pd

from src.analysis import load_analysis_data, CLEANED_DATA_PATH, RAW_DATA_PATH, REGIONS, GenreSummary, RegionalComparison


def main():
    before = load_analysis_data(RAW_DATA_PATH)
    after = load_analysis_data(CLEANED_DATA_PATH)

    print("=== Rows ===")
    print(f"before: {len(before)}  after: {len(after)}  removed: {len(before) - len(after)}")
    print("\nRows not in the cleaned data:")
    print(before[~before["Rank"].isin(after["Rank"])][["Rank", "Name", "Platform", "Year", "Genre", "Global_Sales"]]
          .to_string(index=False))

    print("\n=== Sales totals (millions) ===")
    totals = pd.DataFrame({"before": before[REGIONS + ["Global_Sales"]].sum(),
                           "after": after[REGIONS + ["Global_Sales"]].sum()})
    totals["change"] = totals["after"] - totals["before"]
    print(totals.round(2))

    print("\n=== Q1: best genre-platform pair per region ===")
    q1 = RegionalComparison().run(before).join(RegionalComparison().run(after), lsuffix="_before", rsuffix="_after")
    print(q1)

    print("\n=== Q2: genre totals and averages ===")
    q2 = GenreSummary().run(before).join(GenreSummary().run(after), lsuffix="_before", rsuffix="_after")
    print(q2.round(4).to_string())


if __name__ == "__main__":
    try:
        main()
    except ValueError as error:
        raise SystemExit(f"Analysis stopped: {error}")
