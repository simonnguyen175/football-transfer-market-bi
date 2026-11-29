"""Tuần 3 – tính sẵn các con số đối chiếu cho Fact_ClubSeason, Fact_Appearances,
Fact_Valuations, các Dim và cột mới của Fact_Transfers (SuccessFlag, ResaleProfit).
Logic bám đúng code M trong WEEK3.md.  Chạy: python scripts/week3_checkpoints.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
CUTOFF = pd.Timestamp("2026-11-22")
rd = lambda t, **k: pd.read_csv(RAW / f"{t}.csv", low_memory=False, **k)

games = rd("games", usecols=["game_id", "season", "competition_id", "date", "competition_type"])
games = games[games.competition_type == "domestic_league"].drop(columns="competition_type")
games["date"] = pd.to_datetime(games.date)
cg = rd("club_games", usecols=["game_id", "club_id", "own_goals", "opponent_goals", "own_position", "is_win"])

# ---------------- ClubSeasonLeague (tuần 2)
x = cg.merge(games, on="game_id")
cnt = x.groupby(["club_id", "season", "competition_id"]).size().rename("n").reset_index()
csl = cnt.loc[cnt.groupby(["club_id", "season"]).n.idxmax(), ["club_id", "season", "competition_id"]]

# ---------------- Fact_ClubSeason
x["draw"] = (x.own_goals == x.opponent_goals).astype(int)
g = x.groupby(["club_id", "season", "competition_id"])
cs = g.agg(Matches=("game_id", "size"), Wins=("is_win", "sum"), Draws=("draw", "sum"),
           GoalsFor=("own_goals", "sum"), GoalsAgainst=("opponent_goals", "sum")).reset_index()
last = x.loc[g.date.idxmax(), ["club_id", "season", "competition_id", "own_position"]]
cs = cs.merge(last, on=["club_id", "season", "competition_id"]).rename(columns={"own_position": "FinalPosition"})
cs = cs.merge(csl, on=["club_id", "season", "competition_id"])
cs["Losses"] = cs.Matches - cs.Wins - cs.Draws
cs["Points"] = 3 * cs.Wins + cs.Draws
print("== Fact_ClubSeason")
print(f"rows {len(cs):,}; FinalPosition null {cs.FinalPosition.isna().sum()}; "
      f"total Matches {cs.Matches.sum():,}; total Points {cs.Points.sum():,}")
print("example Man City (281) 2023:", cs[(cs.club_id == 281) & (cs.season == 2023)].to_dict("records"))

# ---------------- Fact_Appearances (player x club x season, league games only)
ap = rd("appearances", usecols=["game_id", "player_id", "player_club_id", "goals", "assists",
                                 "minutes_played", "yellow_cards", "red_cards"])
a = ap.merge(games[["game_id", "season"]], on="game_id")
pa = a.groupby(["player_id", "player_club_id", "season"]).agg(
    Apps=("game_id", "size"), Minutes=("minutes_played", "sum"), Goals=("goals", "sum"),
    Assists=("assists", "sum"), YellowCards=("yellow_cards", "sum"), RedCards=("red_cards", "sum")).reset_index()
pa = pa.rename(columns={"player_club_id": "club_id"})
pa = pa.merge(cs[["club_id", "season", "competition_id", "Matches"]], on=["club_id", "season"], how="left")
pa["MinutesShare"] = pa.Minutes / (pa.Matches * 90)
print("\n== Fact_Appearances")
print(f"rows {len(pa):,}; Minutes total {pa.Minutes.sum():,}; Goals {pa.Goals.sum():,}; "
      f"competition_id null {pa.competition_id.isna().sum()}; MinutesShare>1: {(pa.MinutesShare > 1).sum()}")

# ---------------- Fact_Valuations
pv = rd("player_valuations", usecols=["player_id", "date", "market_value_in_eur", "current_club_id"])
pv["date"] = pd.to_datetime(pv.date)
pl = rd("players")
pl["dob"] = pd.to_datetime(pl.date_of_birth)
fv = pv[(pv.date >= "2015-01-01") & (pv.date <= CUTOFF)].merge(pl[["player_id", "dob"]], on="player_id", how="left")
fv["Age"] = np.floor((fv.date - fv.dob).dt.days / 365.25)
print("\n== Fact_Valuations")
print(f"rows {len(fv):,}; players {fv.player_id.nunique():,}; Age null {fv.Age.isna().sum()}; "
      f"value sum {fv.market_value_in_eur.sum() / 1e9:,.1f}bn")

# ---------------- Fact_Transfers (tuần 2) – tái tạo để thêm cột tuần 3
tr = rd("transfers")
tr["transfer_date"] = pd.to_datetime(tr.transfer_date)
tr["SeasonYear"] = 2000 + tr.transfer_season.str[:2].astype(int)
tr = tr[tr.SeasonYear.between(2015, 2025) & (tr.transfer_date <= CUTOFF)
        & ~tr.to_club_name.isin(["Without Club", "Retired", "Unknown"])].reset_index(drop=True)
tr["TransferKey"] = np.arange(1, len(tr) + 1)
m = tr.transfer_date.dt.month
tr["TransferWindow"] = np.where(m.between(6, 9), "Summer", np.where((m == 12) | (m <= 2), "Winter", "Other"))
tr["FeeType"] = np.where(tr.transfer_fee.isna(), "Undisclosed", np.where(tr.transfer_fee == 0, "Free", "Paid"))
# IsLoanLike
legs = tr[["TransferKey", "player_id", "from_club_id", "to_club_id", "transfer_date", "transfer_fee"]]
rev = legs.drop(columns="TransferKey").rename(columns={"from_club_id": "to_club_id", "to_club_id": "from_club_id",
                                                       "transfer_date": "r_date", "transfer_fee": "r_fee"})
p = legs.merge(rev, on=["player_id", "from_club_id", "to_club_id"])
gap = (p.r_date - p.transfer_date).dt.days
hit = ((p.transfer_fee == 0) & (gap > 0) & (gap <= 400)) | \
      ((p.transfer_fee.isna() | (p.transfer_fee == 0)) & (gap < 0) & (gap >= -400) & (p.r_fee == 0))
tr["IsLoanLike"] = tr.TransferKey.isin(p.loc[hit, "TransferKey"])
# Buyer tier
ref = {"GB1", "ES1", "IT1", "L1", "FR1", "PO1", "NL1", "BE1", "DK1", "RU1", "TR1", "UKR1", "GR1", "SC1"}
tr = tr.merge(csl.rename(columns={"club_id": "to_club_id", "season": "SeasonYear", "competition_id": "BuyerLeague"}),
              on=["to_club_id", "SeasonYear"], how="left")
tr["BuyerInScope"] = tr.BuyerLeague.isin(ref)
assert tr.IsLoanLike.sum() == 50190 and len(tr) == 142115

# ---------------- Transfer_Resale (paid buys only): first later non-loan move out of the buying club
paid = tr.loc[tr.FeeType == "Paid", ["TransferKey", "player_id", "to_club_id", "transfer_date", "transfer_fee"]]
sales = tr.loc[~tr.IsLoanLike, ["player_id", "from_club_id", "transfer_date", "transfer_fee"]].rename(
    columns={"from_club_id": "to_club_id", "transfer_date": "SaleDate", "transfer_fee": "SaleFee"})
cand = paid.merge(sales, on=["player_id", "to_club_id"])
cand = cand[cand.SaleDate > cand.transfer_date]
first = cand.groupby("TransferKey").SaleDate.min().rename("ResaleDate").reset_index()
res = first.merge(cand[["TransferKey", "SaleDate", "SaleFee"]], left_on=["TransferKey", "ResaleDate"],
                  right_on=["TransferKey", "SaleDate"])
print("\n== Transfer_Resale")
print(f"candidates {len(cand):,}; paid buys with a resale {len(first):,}; rows after merge {len(res):,} "
      f"(ties {len(res) - len(first)})")
res = res.drop_duplicates("TransferKey")
res = res.merge(paid[["TransferKey", "transfer_fee"]], on="TransferKey")
res["ResaleProfit"] = np.where(res.SaleFee > 0, res.SaleFee - res.transfer_fee, np.nan)
print(f"ResaleFee > 0 {(res.SaleFee > 0).sum():,}; profit > 0 {(res.ResaleProfit > 0).sum():,}; "
      f"median profit {np.nanmedian(res.ResaleProfit) / 1e6:.2f}m")
tr = tr.merge(res[["TransferKey", "ResaleDate", "SaleFee", "ResaleProfit"]].rename(columns={"SaleFee": "ResaleFee"}),
              on="TransferKey", how="left")

# ---------------- Transfer_Success: avg share of league minutes in first 2 full seasons >= 50%
mo, yr = tr.transfer_date.dt.month, tr.transfer_date.dt.year
tr["FirstSeason"] = np.where(mo >= 10, yr + 1, yr)
el = tr.loc[tr.BuyerInScope & ~tr.IsLoanLike & (tr.FirstSeason <= 2024),
            ["TransferKey", "player_id", "to_club_id", "FirstSeason", "FeeType"]]
j = el.merge(pa[["player_id", "club_id", "season", "MinutesShare"]].rename(columns={"club_id": "to_club_id"}),
             on=["player_id", "to_club_id"], how="left")
j["ShareInWindow"] = np.where((j.season >= j.FirstSeason) & (j.season <= j.FirstSeason + 1), j.MinutesShare, 0)
s = j.groupby("TransferKey").ShareInWindow.sum().rename("MinutesShare2Y") / 2
el = el.merge(s, left_on="TransferKey", right_index=True)
el["SuccessFlag"] = el.MinutesShare2Y >= 0.5
print("\n== Transfer_Success")
print(f"rows {len(el):,}; MinutesShare2Y median {el.MinutesShare2Y.median():.3f}; "
      f"SuccessFlag true {el.SuccessFlag.sum():,} ({el.SuccessFlag.mean():.1%})")
print(el.groupby("FeeType").SuccessFlag.agg(["size", "mean"]).round(3))
tr = tr.merge(el[["TransferKey", "MinutesShare2Y", "SuccessFlag"]], on="TransferKey", how="left")
print(f"Fact_Transfers rows after merges {len(tr):,}")

# ---------------- Dims
clubs = rd("clubs", usecols=["club_id", "name"])
dc = pd.concat([tr[["from_club_id", "from_club_name"]].set_axis(["club_id", "name"], axis=1),
                tr[["to_club_id", "to_club_name"]].set_axis(["club_id", "name"], axis=1), clubs])
dc = dc.drop_duplicates("club_id")
fact_clubs = set(tr.from_club_id) | set(tr.to_club_id) | set(cs.club_id) | set(pa.club_id)
print("\n== Dims")
print(f"Dim_Club rows {len(dc):,}; fact club ids missing from Dim_Club {len(fact_clubs - set(dc.club_id))}")
fact_players = set(tr.player_id) | set(pa.player_id) | set(fv.player_id)
print(f"Dim_Player rows {len(pl):,}; fact player ids missing from players {len(fact_players - set(pl.player_id))} "
      f"(transfers only: {len(set(tr.player_id) - set(pl.player_id))})")
print(f"Dim_Date 2015-01-01..2026-12-31 = {len(pd.date_range('2015-01-01', '2026-12-31')):,} rows")

# Dim_Club built from raw transfers (all seasons) + clubs, as in the M code
raw = rd("transfers", usecols=["from_club_id", "from_club_name", "to_club_id", "to_club_name"])
dc2 = pd.concat([raw[["from_club_id", "from_club_name"]].set_axis(["club_id", "ClubName"], axis=1),
                 raw[["to_club_id", "to_club_name"]].set_axis(["club_id", "ClubName"], axis=1),
                 clubs.rename(columns={"name": "ClubName"})]).drop_duplicates("club_id")
print(f"Dim_Club (raw transfers + clubs) rows {len(dc2):,}; null club_id {dc2.club_id.isna().sum()}")
comp = rd("competitions")
print(f"Dim_Competition rows {(comp.type == 'domestic_league').sum()}; "
      f"fact league ids missing: {set(cs.competition_id) - set(comp.loc[comp.type == 'domestic_league', 'competition_id'])}")
ce = pd.to_datetime(pl.contract_expiration_date)
months = (ce.dt.year - CUTOFF.year) * 12 + ce.dt.month - CUTOFF.month
print(f"Dim_Player ContractMonthsLeft not null {months.notna().sum():,}; 0..17: {months.between(0, 17).sum():,}; "
      f"position Unknown {(pl.position == 'Missing').sum()}")
