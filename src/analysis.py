import os

import numpy as np
import pandas as pd

REGIONS = ["NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales"]

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DATA_PATH = os.path.join(PROJECT_ROOT, "data", "raw", "vgsales.csv")
CLEANED_DATA_PATH = os.path.join(PROJECT_ROOT, "data", "processed", "vgsales_cleaned.csv")


def load_analysis_data(path):
    """Read a CSV and explain common input-file problems."""
    try:
        return pd.read_csv(path)
    except FileNotFoundError as error:
        raise ValueError(
            f"Dataset not found: {path}. Check the file location; "
            "for cleaned data, run main.py from the project folder first."
        ) from error
    except pd.errors.EmptyDataError as error:
        raise ValueError(f"Dataset file is empty: {path}.") from error
    except pd.errors.ParserError as error:
        raise ValueError(f"Cannot read CSV file: {path}. Check its format.") from error


def validate_analysis_data(data, sales_columns, group_columns=()):
    """Require usable group labels and finite, nonnegative numeric sales."""
    required = list(group_columns) + list(sales_columns)
    missing = [column for column in required if column not in data.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))
    if data.empty:
        raise ValueError("No data available for analysis. Check the input or filter.")
    for column in group_columns:
        labels = data[column].astype("string")
        if labels.isna().any() or labels.str.strip().eq("").any():
            raise ValueError(f"Column {column} contains missing or blank group labels.")
    for column in sales_columns:
        values = data[column]
        if (not pd.api.types.is_numeric_dtype(values)
                or pd.api.types.is_bool_dtype(values)
                or pd.api.types.is_complex_dtype(values)):
            raise ValueError(f"Column {column} must contain numeric sales values.")
        if values.isna().any():
            raise ValueError(f"Column {column} contains missing sales values.")
        if not np.isfinite(values.to_numpy(dtype=float)).all():
            raise ValueError(f"Column {column} contains infinite sales values.")
        if (values < 0).any():
            raise ValueError(f"Column {column} contains negative sales values.")


def add_top_region(data):
    """Add the top-selling region per release without changing the input."""
    validate_analysis_data(data, REGIONS)
    data = data.copy()
    sales = data[REGIONS]
    region_names = {
        "NA_Sales": "North America",
        "EU_Sales": "Europe",
        "JP_Sales": "Japan",
        "Other_Sales": "Other",
    }

    highest_sales = sales.max(axis=1)
    tied_regions = sales.eq(highest_sales, axis=0).sum(axis=1)
    data["Top_Region"] = sales.idxmax(axis=1).map(region_names)
    data.loc[tied_regions > 1, "Top_Region"] = "Tie"
    data.loc[highest_sales == 0, "Top_Region"] = "No recorded sales"
    return data


class SalesAnalysis:
    def run(self, data):
        raise NotImplementedError("Subclasses must override run()")


class GenreSummary(SalesAnalysis):
    # Q2: total and average global sales per genre
    def run(self, data):
        validate_analysis_data(data, ["Global_Sales"], ["Genre"])
        out = (data.groupby("Genre")["Global_Sales"]
               .agg(total="sum", average="mean")
               .sort_values("total", ascending=False))
        out["avg_rank"] = out["average"].rank(ascending=False).astype(int)  # 1 = highest average
        return out


class RegionalComparison(SalesAnalysis):
    # Q1: best-selling genre-platform pair in each region
    def run(self, data):
        validate_analysis_data(data, REGIONS, ["Genre", "Platform"])
        M = data[REGIONS].to_numpy()  # one row per release, one column per region

        # region totals and average sales per release
        self.region_stats = pd.DataFrame(
            {"total": M.sum(axis=0), "average": M.mean(axis=0)}, index=REGIONS)

        # v marks the releases of one pair (1 = match, 0 = not); v @ M = that pair's 4 regional totals
        rows = {}
        for g, p in data[["Genre", "Platform"]].drop_duplicates().itertuples(index=False):
            v = ((data["Genre"] == g) & (data["Platform"] == p)).to_numpy().astype(int)
            rows[(g, p)] = v @ M
        self.pair_sales = pd.DataFrame(rows, index=REGIONS).T

        # self-check: matrix result must equal pandas groupby
        ref = data.groupby(["Genre", "Platform"])[REGIONS].sum()
        assert np.allclose(self.pair_sales.sort_index().to_numpy(), ref.sort_index().to_numpy())

        return pd.DataFrame({"best_pair": self.pair_sales.idxmax(),
                             "sales": self.pair_sales.max()})
