# BI Project – Football Transfer Market Intelligence

University BI course project (2-person team), built in **Power BI**. Communicate in Vietnamese.

- Dataset: Kaggle transfermarkt-datasets — https://www.kaggle.com/datasets/davidcariboo/player-scores
  Main tables: transfers, player_valuations, players, clubs, competitions, appearances, club_games.
- Full plan / task checklist: [PLAN.md](PLAN.md) (local mirror of the Claude Doc
  https://claude.ai/artifact/3L35XLx4k9RufgAiEvAP5f — the doc is the source of truth).

## Decisions already made (from planning chat, 2026-11-15)
- **No fixed task split** — both members work on everything; only the presentation is split
  (Member 1: problem, data, ETL, model, pages 1–3; Member 2: DAX, pages 4–7, recommendations, limitations).
- **No machine learning for now** (bonus criterion, deferred). Page 7 "Tìm cầu thủ" uses a DAX player score
  (group-median value / current value + minutes share + G+A per 90 + contract < 18 months bonus), ranked per position.
- Grading caps (BIprojectRequirements2026): max 5 if only lab-level knowledge; max 7 without sound recommendations.
  Score drivers: complex M ETL, rich DAX, number of dashboards, 4–5 data-backed recommendations.
- ~~8 pages~~ → **6 pages (simplified 2026-11-29)**: 1 Market Overview (incl. money flow), 2 Where and When to Buy
  (incl. value-by-age), 3 Club Efficiency, 4 Deal Success, 5 Player Finder, 6 Recommendations. Each page: title +
  question, slicers left, 3 KPI cards, 2 charts. 19 measures in `_Measures`, **English names**, folders per page
  (see [WEEK4.md](WEEK4.md)). Page 6 = one textbox, 5 recommendations, each 1 line + 1 line of
  numbers with source page; no navigation buttons (user wants it simple).
- **Purpose & persona (2026-11-29):** analyse the transfer market **2020/21–2025/26** (report-level filter
  SeasonYear ≥ 2020; model still holds 2015–2025) → recommendations for the sporting director of a **top club** in a
  Top-5 league with a summer budget up to **€100m**. Top club = 4 clubs with most league points 2020–2025 in each
  Top-5 league (20 clubs, Enter Data `Ref_TopClub` → `Dim_Club[ClubGroup]`). Pages 2–4 have page filter ClubGroup = "Top club"; page 5 page filter
  value €30–100m; page 1 stays market-wide. See [WEEK7.md](WEEK7.md); numbers from `scripts/week7_top_clubs.py`
  (shared rebuild in `scripts/transfer_facts.py`; `week7_recommendations.py` = older market-wide candidates). The Claude Doc / PLAN.md still describe 8 pages and ≥ 20 measures — not yet updated.
- SuccessFlag (changed 2026-11-24): avg league-minutes share in first 2 full seasons ≥ 50% (dropped "or value rose").
  Player Score (simplified): 50×minutes share 2025/26 + 30×min(G+A/90,1) + 20 if contract < 18 months, ≥ 900 min;
  no group-median value gap. Ranked per position via `Position Rank` measure.
- **Power Query work is written as GUI-style steps** (Merged Queries, Grouped Rows…), not hand-written M blocks; the
  user wants to explain every step. Defense notes: [docs/defense_etl.md](docs/defense_etl.md).
- Constellation model: Fact_Transfers, Fact_Valuations, Fact_Appearances, Fact_ClubSeason + shared Dim_Player,
  Dim_Club, Dim_Competition, Dim_Date, Dim_Season. Fact_Transfers → Dim_Club twice (buyer active, seller inactive + USERELATIONSHIP).
- Fee = 0 (free transfer) ≠ fee blank (undisclosed); fee analysis uses disclosed fees only. Outliers flagged, not deleted.
- Reference projects from previous year: SaaS churn (constellation + XGBoost) and Steam (feature engineering
  with per-column rationale, custom "Opportunity Score"). This project follows the Steam style.
- Deliverables: .pbix project + dataset CSVs + slides (PDF/PPTX).
- Power BI file is saved as **PBIP**: `Football_Market_Analyze.pbip` (+ `.SemanticModel/` TMDL, `.Report/`).
  Read TMDL on disk to inspect the model; the live (unsaved) model can be read from
  `%LOCALAPPDATA%\Microsoft\Power BI Desktop\AnalysisServicesWorkspaces\*\Data\*.db\metadata.sqlitedb` (copy first).
  Don't edit TMDL while Power BI Desktop has the file open — guide the user to change it in Power Query instead.
  When the user asks Claude to build things, Claude edits TMDL / PBIR (report is PBIR: `definition/pages/*/visuals/*`)
  with Power BI closed, after backing up to `backup/`; bundled PBIR schemas live in
  `C:\Program Files\Microsoft Power BI Desktop\bin\WebView2Resources\minerva\scripts\desktop.schema.json.*.min.js`.
  Verify against the live model via ADOMD (`bin\Microsoft.PowerBI.AdomdClient.dll`, port in `msmdsrv.port.txt`).
  File → Options → Current File → Privacy must be "Ignore privacy levels" (else Merge queries fail with firewall errors).
- QuoteStyle.None in Csv.Document is fine for this data: Power Query still honours quotes for commas; QuoteStyle only
  affects line breaks inside quotes, and no CSV field contains one (verified 2026-11-22).

## Data facts (week 1 profiling, data downloaded 2026-11-22 into data/raw)
Details and proposed decisions: [docs/week1_decisions.md](docs/week1_decisions.md) (status: proposed, pending team review).
- Only 14 leagues have games since 2012 (Top 5 + PO1, NL1, BE1, DK1, RU1, TR1, UKR1, GR1, SC1); 17 others only 2024+.
- clubs.domestic_competition_id = CURRENT league; derive league per club×season from club_games+games instead.
- fee = 0 includes many loans (no loan flag in data) → IsLoanLike heuristic (return to origin club ≤ 400 days).
- transfers has future dates (2028/2030) and pseudo-clubs (Without Club/Retired/Unknown) → filter out.
- Outlier threshold: fee ≥ 50M € (P99), not IQR.
