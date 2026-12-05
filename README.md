# Video Game Sales

## Data cleaning

The data cleaning workflow loads the raw
dataset, applies the approved cleaning decisions, and produces a cleaned CSV
suitable for the Pandas/NumPy analysis and the Matplotlib/Seaborn
visualizations.

Source: `vgsales.csv` from Kaggle (`gregorut/videogamesales`, VGChartz sales
figures), downloaded manually. The raw file is kept unmodified in
`data/raw/`.

Research questions supported:

1. Which genre + platform combinations sold the most copies in each region?
2. Which genre had the highest total global sales, and did it also have the
   highest average sales per release?
3. For the same genre on the same platform, how did sales compare across
   North America, Europe, and Japan?

## Project structure

```
video_game_sales_project/
├── data/
│   ├── raw/                    # Original downloaded dataset (never modified)
│   └── processed/              # vgsales_cleaned.csv (16,595 rows)
├── outputs/cleaning_reports/   # Audit, cleaning report, review records
├── src/data_cleaning.py        # Reusable Pandas cleaning functions
├── src/data_features.py        # Shared validation and Top_Region derivation
├── notebooks/                  # Stage A audit scripts (read-only checks)
├── main.py                     # Runs the whole cleaning workflow
└── README.md
```

Before running, download the dataset manually from Kaggle
(`https://www.kaggle.com/datasets/gregorut/videogamesales`) and place it at
`data/raw/vgsales.csv`. The program stops with a clear error message if the
file is missing, and never overwrites the raw file.

## Workflow

1. Load the raw dataset and record "before" statistics.
2. Clean in memory, applying only the approved decisions:
   - Remove Rank 16130 (Madden NFL 13, PS3): duplicate game+platform record
     with conflicting sales figures; keep Rank 604.
   - Quarantine Rank 4147 (Sonic the Hedgehog, PS3, Genre Platform) to
     `outputs/cleaning_reports/records_requiring_review.csv` — its EU_Sales
     (0.48) conflicts with retained Rank 1717's EU_Sales (0.07), and its
     Year and Publisher are missing. Not deleted.
   - Remove Rank 15002 (Wii de Asobu: Metroid Prime): exact duplicate of
     Rank 15000 in every field except Rank.
   - Convert `Year` to nullable `Int64`, preserving missing values.
   - Validate all sales columns; genuine zeros stay zeros.
   - Create `Top_Region` before saving the cleaned CSV: the region with the
     largest sales, `Tie` for equal positive maxima, or `No recorded sales`
     when all four regional sales values are zero.
   - Remove U+200B ZERO WIDTH SPACE from text columns (approved rule):
     one invisible character was found at the end of Rank 11595's Name,
     inherited from the Kaggle source. Only U+200B is removed — every other
     Unicode character and all other text is preserved exactly.
3. Validate in memory before writing anything.
4. Snapshot the current outputs in memory, create any missing output directories,
   then save the cleaned CSV, the
   quarantined record and the full before/after cleaning report.
5. Reload the saved files and verify their actual contents (rows, columns,
   Rank, sales values, missing Years, Int64 load, quarantined record vs the
   raw record). If verification fails, the previous outputs are restored —
   existing files are overwritten only after every check passes.

Final numbers: **16,598 raw → 16,595 cleaned** (2 removed, 1 quarantined).
Full details in `outputs/cleaning_reports/cleaning_report.md`.

Running `python main.py` also works if `data/processed/` or
`outputs/cleaning_reports/` has been deleted: it recreates the missing directories
and writes the cleaned CSV and cleaning reports after validation succeeds.
The original input `data/raw/vgsales.csv` must still be present.

## Loading the cleaned dataset

CSV does not store pandas dtypes, so restore the Year type on load:

```python
import pandas as pd

df = pd.read_csv(
    "data/processed/vgsales_cleaned.csv",
    dtype={"Year": "Int64"},
)
```

Notes on the cleaned dataset:

- The cleaned CSV has **12 columns**: the 11 original columns in their original
  order, followed by the derived `Top_Region` column. Nothing was aggregated.
- `Top_Region` is saved for every row and read directly by the notebook and
  `run_analysis.py`. Counts: North America 9,786; Japan 4,027; Europe 2,363;
  Other 76; Tie 342; No recorded sales 1. Its values are checked before saving
  and again after reloading the CSV. The raw CSV remains at 11 columns.
- Missing `Year` (269 rows) and missing `Publisher` (57 rows) are preserved
  as missing — never filled or zeroed.
- Four records dated 2017/2020 are retained with their source-provided Year
  values; they have not been independently verified and exceed most of the
  dataset's time range (2016 is not a confirmed coverage cutoff). They do
  not change any leading result (checked in Stage A).
- `Global_Sales` was never recalculated; the largest difference between it
  and the sum of the four regions is 0.02M (rounding to 2 decimals).
- Zeros in sales columns are genuine sales information, not missing data.

## Reports

- `outputs/cleaning_reports/dataset_audit.md` — audit of the raw data.
- `outputs/cleaning_reports/cleaning_report.md` — before/after statistics,
  record-level explanations, sales reconciliation, limitations.
- `outputs/cleaning_reports/records_requiring_review.csv` — quarantined
  record kept for human review.

## Data analysis (Member 2)

- `src/analysis.py`: the `SalesAnalysis` base class and its `GenreSummary` and `RegionalComparison` subclasses (pandas + NumPy).
- `run_analysis.py`: answers Q1–Q3 on `data/processed/vgsales_cleaned.csv`.
- `compare_before_after.py`: compares the results on the raw and the cleaned data.
- `outputs/analysis_reports/analysis_report.md`: results and findings.
- `outputs/analysis_reports/work_log.md`: a step-by-step record of how the analysis was built.

```bash
pip install pandas numpy
python run_analysis.py
python compare_before_after.py
```

The merged project uses the latest cleaned CSV from the data-cleaning
branch, including removal of the U+200B hidden character. The analysis
reads this shared file; it does not generate or overwrite cleaned data.
Missing Year and Publisher values remain in the dataset because Q1-Q3
use Genre, Platform and the sales columns. The derived-region summary uses
the saved `Top_Region` column.

Run these commands from the project root after changing the raw data or
cleaning rules, so the analysis uses regenerated cleaning outputs:

```bash
python main.py
python run_analysis.py
python compare_before_after.py
```

## Using the analysis for visualization

Use the same cleaned CSV and the existing analysis classes:

```python
import pandas as pd
from src.analysis import CLEANED_DATA_PATH, GenreSummary, RegionalComparison

data = pd.read_csv(CLEANED_DATA_PATH, dtype={"Year": "Int64"})
genre_summary = GenreSummary().run(data)
regional = RegionalComparison()
best_pairs = regional.run(data)
region_stats = regional.region_stats
pair_sales = regional.pair_sales
```

`genre_summary` contains total and average global sales by genre.
`best_pairs` contains the winning genre-platform pair in each region.
`region_stats` contains regional totals and averages, and `pair_sales`
contains the four regional sales totals for every genre-platform pair.
All sales values are in millions of copies.

## Data visualization

`src/visualization.py` provides `plot_results(data, output_dir, show)` and creates
four figures with Matplotlib and Seaborn. It reads the existing cleaned CSV,
uses `GenreSummary` and `RegionalComparison` for the analysis results, and saves
300-DPI PNG images in `outputs/figures/`. It never changes the input CSV.

### Setup and run

From the project root:

```bash
python -m pip install -r requirements.txt
python src/visualization.py
```

In PyCharm, select the project's Python interpreter, install the requirements,
then right-click `src/visualization.py` and select **Run**. Data and output paths
are relative to the script location, so the working directory does not matter.
The four images are saved before the plot windows are displayed. Re-running
replaces those four generated images.

To use the plotting function from a notebook without opening windows:

```python
from src.analysis import CLEANED_DATA_PATH, load_analysis_data
from src.visualization import plot_results

data = load_analysis_data(CLEANED_DATA_PATH)
paths = plot_results(data, show=False)
```

| Figure | Purpose |
| --- | --- |
| [Global sales histogram](outputs/figures/01_global_sales_histogram.png) | Exploratory distribution of game sales; supports interpretation of averages |
| [Genre totals and averages](outputs/figures/02_genre_total_and_average.png) | Q2: compare total and average global sales by genre |
| [Top-ten regional heatmap](outputs/figures/03_top10_regional_heatmap.png) | Q3: compare the same genre–platform pairs across North America, Europe and Japan |
| [Regional winners](outputs/figures/04_regional_winners.png) | Q1: identify the best-selling genre–platform pair in each region |

One row is one game on one platform, not one unique title across all platforms.
All sales are in millions of copies. The histogram shows 0–5 million using
0.5-million bins; its note explicitly counts rows above this display range.
Bins include their left boundary and exclude their right boundary, except the
last bin which includes 5. The heatmap selects ten pairs by combined `NA_Sales + EU_Sales + JP_Sales`,
using the same pairs and order as the Q3 table in `run_analysis.py`. The final chart searches all
pairs independently in each region, including Other (the remaining regions).
The analysis selects the first maximum if pairs tie; the current data have
unique regional winners.

### Figure interpretations

**1. Global sales histogram.** Of 16,595 game-platform records, 12,577 sold less
than 0.5 million copies, showing a strongly right-skewed distribution. A further
205 records sold more than 5 million and are excluded only from this figure's
display range, as stated below the chart; they remain in all other calculations.

**2. Genre totals and averages.** Action has the largest total global sales,
about 1,751.18 million copies, but Platform has the highest average, about 0.94
million per game-platform record. The genre leading in total sales therefore
differs from the genre leading in average sales.

**3. Regional heatmap.** Among the ten leading genre–platform pairs ranked by
combined North America, Europe and Japan sales, every pair has higher sales in
North America than in Europe or Japan. Shooter–X360 has 174.22, 76.59 and 3.10
million respectively. The selection and row order match the Q3 analysis table;
these are the combined top ten, not each region's individual top ten.

**4. Regional winners.** The leading pairs are Shooter–X360 in North America
(174.22 million), Action–PS3 in Europe (110.62 million), Role-Playing–DS in Japan
(54.55 million), and Action–PS2 in Other regions (47.64 million). These historical
results show that the leading genre–platform combination varies by market;
they do not establish demand for a future release.

## End-to-end notebook

Open `analysis.ipynb` in the project root with Jupyter or PyCharm, select the
project Python kernel, then use **Restart Kernel and Run All**. Install dependencies
first with `python -m pip install -r requirements.txt`.

The notebook runs the existing cleaning workflow, demonstrates polymorphism,
reads the saved `Top_Region` column, shows its summary and Q1–Q3 results, embeds all four figures
with interpretations, and writes `summary_results.csv` in the project root.
The CSV contains the four regional winners, total/average sales for every genre,
all genre–platform pairs across North America, Europe and Japan, and six
`Derived` rows summarizing `Top_Region` with metric `top_region_count`.
Sales values are in millions of copies; derived counts use `game-platform records`.
`All` identifies an aggregated dimension.
Running all cells regenerates the cleaned CSV, cleaning reports, figures and
summary CSV, while preserving the original input CSV.

## Verified environment

The extracted ZIP was checked by running the cleaning and analysis workflows
with the following Python and scientific-package versions:

| Component | Version |
| --- | --- |
| Python | 3.12.16 |
| pandas | 2.2.3 |
| numpy | 2.3.5 |
| matplotlib | 3.10.8 |
| seaborn | 0.13.2 |

Open the notebook in PyCharm or Jupyter using the project Python environment
as its kernel. Install the packages in `requirements.txt`, including `jupyter`
and `ipykernel` for notebook support. The versions above record the tested
workflow environment; other compatible versions may also work.
