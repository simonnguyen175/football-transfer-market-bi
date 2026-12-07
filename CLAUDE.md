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
- ~~8 pages~~ → ~~6 pages (2026-11-29)~~ → **7 pages (2026-12-05, built for the 9 recommendations)**: 1 Market Overview
  (incl. money flow), 2 Where and When to Buy (incl. value-by-age, Source league slicer), 3 Club Efficiency, 4 Player
  Selection (A1–A4: PrevSeasonRole, SourceLeague, AgeGroup, PrevOutput), 5 Spending (B5–B8: FeeBand, Value Kept after
  2 Years by age, ValueTrend, Second-Season Starter Rate by Season1Role), 6 Player Finder (+ Minutes Share,
  ValueChange12M), 7 Recommendations (4 KPI cards + 3 text panels A/B/C, each recommendation 1 line + 1 line of numbers
  with source page; no navigation buttons). 23 measures in `_Measures`, **English names**, folders per page.
  GUI steps for every new query/column: [WEEK7.md](WEEK7.md) ("Đã làm ngày 2026-12-05"); older measures: [WEEK4.md](WEEK4.md).
- **Report design (2026-12-05, user asked for an eye-catching, football-flavoured look):** custom theme
  `StaticResources/RegisteredResources/TransferMarket2026120501.json` ("Transfer Market Matchday": grey-green page, white
  rounded cards with shadow, pitch-green table headers, dark-green outspace) + **page background images** drawn by
  `scripts/make_report_background.py` (`PitchSidebar…png` on pages 1–6: striped-grass header with chalk lines and a ball,
  half-pitch left column behind the slicers; `PitchHeader…png` on page 7: header only; set as page `objects.background`).
  Every page = header text over the image + slicers in the left column + **scoreboard-style KPI cards** (dark tile, white
  DIN digits, thin accent bar) + charts. Colour follows the measure family on every page: blue = money, orange = fee /
  market value, aqua = success rate, violet = value kept / efficiency, white accent = counts. Column charts show data
  labels and no value axis. Money in tables uses per-column display units (`columnFormatting`: €bn page 1, €M pages 3/6).
  Field display names are overridden per visual (`displayName` on the projection), model names unchanged.
  `Position Rank` uses `ALLSELECTED ( Dim_Player )` (fixed 2026-12-05: the column-list form ignored the page filter).
- **Purpose & persona (2026-11-29):** analyse the transfer market **2020/21–2025/26** (report-level filter
  SeasonYear ≥ 2020; model still holds 2015–2025) → recommendations for the sporting director of a **top club** in a
  Top-5 league. **Title (2026-12-05):** "Chi tiêu tối ưu trong chuyển nhượng cầu thủ cho các câu lạc bộ top"
  (EN: Optimal transfer spending for top clubs). 9 recommendations in WEEK7.md (A player selection ×4,
  B spending ×4, C shortlist; hypotheses from press, tested in `week7_top_clubs.py` T8–T18), all on the dashboard since
  2026-12-05; numbers on page 7 are the default dashboard view (all eligible deals, not paid-only).
  **No fixed budget (the €100m budget was dropped 2026-12-05 as too contrived):** opening question
  "Can money buy success? Only when it is spent right" (hook: Chelsea spent €2.07bn, the most, yet 5th in PL points;
  Man Utd net spend 4.5× Real Madrid's, 133 fewer points); page 6's €30–100m = page 5's best fee range. Top club = 4 clubs with most league points 2020–2025 in each
  Top-5 league (20 clubs, Enter Data `Ref_TopClub` → `Dim_Club[ClubGroup]`). Pages 2–5 and 7 have page filter ClubGroup = "Top club"; page 6 page filter
  value €30–100m; page 1 stays market-wide. See [WEEK7.md](WEEK7.md); numbers from `scripts/week7_top_clubs.py`
  (shared rebuild in `scripts/transfer_facts.py`; `week7_recommendations.py` = older market-wide candidates). The Claude Doc / PLAN.md still describe 8 pages — not yet updated.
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
  Claude may also open the .pbip in Power BI Desktop itself to test (done 2026-12-05): a TMSL `refresh` sent over ADOMD
  works but is slow, page tabs can be switched with UI Automation on the `Chrome_RenderWidgetHostHWND` child window,
  and `PrintWindow` captures the window; close without saving, then the user does Refresh + Ctrl+S.
  Keep heavy merges (anything reading Fact_Appearances) out of `Transfers_Clean` — it is referenced by many queries.
  **Lookups across tables by date range or previous season are DAX calculated columns, not Power Query merges**
  (2026-12-05): M range joins against the 500k-row valuations table ran > 20 min (mashup container capped at 432 MB).
  Hidden calculated table `Player_Season` (player × season minutes share, G+A/90) + `LOOKUPVALUE` give
  `Fact_Transfers[PrevShare/PrevGA90/PrevSeasonRole/PrevOutput]`; `CALCULATE` + `REMOVEFILTERS ( table )` gives
  `ValueBefore`, `Value2Y`, `ValueChange12M`, `ValueTrend`, `Value2YPerFee` (and `Dim_Player[ValueBefore/ValueChange12M]`).
  Full refresh of Fact_Transfers + Dim_Player ≈ 4–6 min. DAX gotchas hit: a variable named `LastDate` is a syntax error
  (function name); `column = FALSE ()` also matches BLANK (use total minus TRUE); compute the `…Order` column first and
  derive the label from it (sort-by column must not depend on the label). Expected dashboard numbers:
  `scripts/week7_dashboard_check.py`; all matched the live model on 2026-12-05.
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
