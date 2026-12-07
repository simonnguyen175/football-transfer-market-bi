# Football Transfer Market Intelligence (Power BI)

**Optimal transfer spending for top clubs.** University BI course project. It analyses the transfer market for
seasons **2020/21–2025/26** and gives recommendations to the sporting director of a **top club in a Top-5 league**:
whom to buy, where and when, how much to pay, and how to measure the result.

## Contents

| Path | What it is |
|---|---|
| `Football_Market_Analyze.pbip` | Power BI project (open with Power BI Desktop) |
| `Football_Market_Analyze.SemanticModel/` | Data model (TMDL): Power Query steps, tables, relationships, DAX measures |
| `Football_Market_Analyze.Report/` | Report (PBIR): 7 pages and a custom theme |
| `scripts/` | Python scripts that recompute the key numbers to check the model |
| `docs/`, `WEEK*.md`, `PLAN.md` | Plan, weekly guides and defence notes (Vietnamese) |

## Report pages

1. Market Overview
2. Where and When to Buy
3. Club Efficiency
4. Player Selection
5. Spending
6. Player Finder
7. Recommendations

## Data

Source: the [Transfermarkt dataset on Kaggle](https://www.kaggle.com/datasets/davidcariboo/player-scores). The CSV
files are not included in this repository (one of them is over GitHub's size limit).

To run the project:
1. Download the dataset and put the CSV files in `data/raw/`.
2. The Power Query sources point to `D:\Study\Uni\BI\Project\data\raw\`. If your folder is different, change the
   source paths in Power Query.
3. Open the `.pbip` file and click Refresh.

## Model

The model is a constellation schema:
- **Facts:** `Fact_Transfers`, `Fact_Valuations`, `Fact_Appearances`, `Fact_ClubSeason`
- **Shared dimensions:** `Dim_Player`, `Dim_Club`, `Dim_Competition`, `Dim_Date`, `Dim_Season`

The measures live in the `_Measures` table.
