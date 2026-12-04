"""Create the four project figures from the cleaned sales data."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns

if __package__:
    from .analysis import (CLEANED_DATA_PATH, REGIONS, GenreSummary,
                           RegionalComparison, load_analysis_data,
                           validate_analysis_data)
else:
    from analysis import (CLEANED_DATA_PATH, REGIONS, GenreSummary,
                          RegionalComparison, load_analysis_data,
                          validate_analysis_data)

FIGURES_DIR = Path(__file__).resolve().parent.parent / "outputs" / "figures"
REGION_NAMES = ["North America", "Europe", "Japan", "Other"]


def plot_results(data, output_dir=FIGURES_DIR, show=True):
    """Save four PNG figures; optionally display them. Return their paths."""
    validate_analysis_data(data, ["Global_Sales", *REGIONS], ["Genre", "Platform"])
    genre_summary = GenreSummary().run(data)
    regional = RegionalComparison()
    winners = regional.run(data)
    # Match Q3 in run_analysis.py: top ten by combined NA + EU + JP sales.
    q3 = regional.pair_sales[REGIONS[:3]]
    top_pairs = q3.sum(axis=1).nlargest(10).index
    heatmap_data = q3.loc[top_pairs].copy()
    heatmap_data.columns = REGION_NAMES[:3]
    heatmap_data.index = [f"{genre} — {platform}" for genre, platform in top_pairs]

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    figures = []
    sns.set_theme(style="whitegrid")

    # Figure 1: each bin counts game-platform rows, not distinct titles.
    shown = data.loc[data["Global_Sales"] <= 5]
    above_5 = int((data["Global_Sales"] > 5).sum())
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.histplot(data=shown, x="Global_Sales", bins=np.arange(0, 5.5, 0.5),
                 color="#2A9D8F", edgecolor="white", alpha=0.9, ax=ax)
    ax.set(title="How Many Games Fall in Each Sales Range?",
           xlabel="Global Sales (millions of copies)",
           ylabel="Number of Games (counted per platform)", xlim=(0, 5))
    ax.set_xticks(np.arange(0, 5.5, 0.5))
    ax.bar_label(ax.containers[0], fmt="%.0f", padding=3, fontsize=9)
    ax.margins(y=0.15)
    ax.grid(axis="x", visible=False)
    sns.despine(ax=ax)
    fig.text(0.5, 0.02, f"Each bar covers 0.5 million copies. {above_5:,} games above 5 million are not shown.",
             ha="center", fontsize=10)
    fig.tight_layout(rect=[0, 0.07, 1, 1])
    figures.append((fig, "01_global_sales_histogram.png"))

    # Figure 2: use the same genre order for total and average comparisons.
    fig, axes = plt.subplots(1, 2, figsize=(14, 7))
    for ax, column, title, label, color, fmt in [
        (axes[0], "total", "Total Global Sales by Genre", "Total Sales", "#2A9D8F", "%.1f"),
        (axes[1], "average", "Average Global Sales per Game by Genre", "Average Sales", "#457B9D", "%.2f"),
    ]:
        ax.barh(genre_summary.index, genre_summary[column], color=color)
        ax.set_title(title)
        ax.set_xlabel(f"{label} (millions of copies)")
        ax.invert_yaxis()
        ax.bar_label(ax.containers[0], fmt=fmt, padding=4, fontsize=9)
        ax.margins(x=0.2)
        ax.grid(axis="y", visible=False)
        ax.set_axisbelow(True)
        sns.despine(ax=ax)
    axes[0].set_ylabel("Genre")
    fig.suptitle("Which Genre Leads in Total and Average Sales?", fontsize=15)
    fig.text(0.5, 0.02, "Each game is counted separately for each platform.", ha="center", fontsize=10)
    fig.tight_layout(rect=[0, 0.05, 1, 0.95])
    figures.append((fig, "02_genre_total_and_average.png"))

    # Figure 3: use the same ten pairs and order as the Q3 analysis table.
    fig, ax = plt.subplots(figsize=(11, 8))
    sns.heatmap(heatmap_data, annot=True, fmt=".2f", cmap="YlGnBu",
                linewidths=1, linecolor="white", vmin=0,
                cbar_kws={"label": "Sales (millions of copies)"}, ax=ax)
    ax.set_title("Regional Sales of the Top 10 Genre–Platform Pairs\nRanked by combined North America + Europe + Japan sales", pad=15)
    ax.set(xlabel="Region", ylabel="Genre — Platform")
    ax.set_yticklabels(ax.get_yticklabels(), rotation=0)
    fig.tight_layout()
    figures.append((fig, "03_top10_regional_heatmap.png"))

    # Figure 4: winners are selected from all pairs, not just the selected top ten.
    fig, ax = plt.subplots(figsize=(11, 7))
    bars = ax.bar(REGION_NAMES, winners.loc[REGIONS, "sales"].to_numpy(),
                  color=["#2A9D8F", "#457B9D", "#E9C46A", "#E76F51"], width=0.6)
    for bar, region in zip(bars, REGIONS):
        genre, platform = winners.loc[region, "best_pair"]
        sales = winners.loc[region, "sales"]
        ax.annotate(f"{genre} — {platform}\n{sales:.2f}",
                    xy=(bar.get_x() + bar.get_width() / 2, sales),
                    xytext=(0, 7), textcoords="offset points", ha="center", va="bottom", fontsize=10)
    ax.set_title("Best-Selling Genre–Platform Pair in Each Region", pad=15)
    ax.set(xlabel="Region", ylabel="Total Sales (millions of copies)")
    ax.margins(y=0.25)
    ax.grid(axis="x", visible=False)
    ax.set_axisbelow(True)
    sns.despine(ax=ax)
    fig.tight_layout()
    figures.append((fig, "04_regional_winners.png"))

    for fig, filename in figures:
        path = output_dir / filename
        fig.savefig(path, dpi=300, bbox_inches="tight")
        paths.append(path)
    if show:
        plt.show()
    for fig, _ in figures:
        plt.close(fig)
    return paths


def main():
    """Load cleaned data and print the saved figure locations."""
    try:
        data = load_analysis_data(CLEANED_DATA_PATH)
        for path in plot_results(data):
            print(f"Saved: {path}")
    except (ValueError, OSError) as error:
        raise SystemExit(f"Visualization stopped: {error}") from None


if __name__ == "__main__":
    main()
