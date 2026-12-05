"""Shared validation and derived attributes for cleaning and analysis."""
import numpy as np
import pandas as pd

REGIONS = ["NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales"]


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


