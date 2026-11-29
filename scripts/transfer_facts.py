"""Rebuild the model's fact tables in pandas (same logic as the Power Query steps).
Used by the week 7 analysis scripts:  from transfer_facts import *
"""
import base64
import json
import sys
import zlib
from pathlib import Path

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
CUTOFF = pd.Timestamp("2026-11-22")
rd = lambda t, **k: pd.read_csv(RAW / f"{t}.csv", low_memory=False, **k)

# Ref_League (decoded from the Enter Data step in Ref_League.tmdl)
_tm = (ROOT / "Football_Market_Analyze.SemanticModel/definition/tables/Ref_League.tmdl").read_text(encoding="utf-8")
_blob = _tm.split('Binary.FromText("')[1].split('"')[0]
ref = pd.DataFrame(json.loads(zlib.decompress(base64.b64decode(_blob), -15)),
                   columns=["competition_id", "LeagueName", "Country", "LeagueTier"])
name = ref.set_index("competition_id").LeagueName
TOP5 = list(ref.loc[ref.LeagueTier == "Top 5", "competition_id"])

# Fact_ClubSeason + ClubSeasonLeague
games = rd("games", usecols=["game_id", "season", "competition_id", "date", "competition_type"])
games = games[games.competition_type == "domestic_league"].drop(columns="competition_type")
_cg = rd("club_games", usecols=["game_id", "club_id", "own_goals", "opponent_goals", "is_win"])
_x = _cg.merge(games, on="game_id")
_cnt = _x.groupby(["club_id", "season", "competition_id"]).size().rename("n").reset_index()
csl = _cnt.loc[_cnt.groupby(["club_id", "season"]).n.idxmax(), ["club_id", "season", "competition_id"]]
_x["draw"] = (_x.own_goals == _x.opponent_goals).astype(int)
cs = _x.groupby(["club_id", "season", "competition_id"]).agg(
    Matches=("game_id", "size"), Wins=("is_win", "sum"), Draws=("draw", "sum")).reset_index()
cs["Points"] = 3 * cs.Wins + cs.Draws

# Fact_Appearances
_ap = rd("appearances", usecols=["game_id", "player_id", "player_club_id", "minutes_played", "goals", "assists"])
pa = _ap.merge(games[["game_id", "season"]], on="game_id").groupby(["player_id", "player_club_id", "season"]).agg(
    Minutes=("minutes_played", "sum"), Goals=("goals", "sum"), Assists=("assists", "sum")).reset_index()
pa = pa.rename(columns={"player_club_id": "club_id"}).merge(cs[["club_id", "season", "Matches"]],
                                                            on=["club_id", "season"], how="left")
pa["MinutesShare"] = pa.Minutes / (pa.Matches * 90)

# Dim_Player (+ Player Score)
pl = rd("players")
pl["dob"] = pd.to_datetime(pl.date_of_birth)
pl["position"] = pl.position.replace("Missing", "Unknown")
_ce = pd.to_datetime(pl.contract_expiration_date)
pl["ContractMonthsLeft"] = (_ce.dt.year - 2026) * 12 + _ce.dt.month - 11
pl["AgeNow"] = np.floor((CUTOFF - pl.dob).dt.days / 365.25)
_last = pa[pa.season == 2025].assign(ClubMinutes=lambda d: d.Matches * 90).groupby("player_id")[
    ["Minutes", "Goals", "Assists", "ClubMinutes"]].sum()
pl = pl.merge(_last, left_on="player_id", right_index=True, how="left")
_share = np.minimum(pl.Minutes / pl.ClubMinutes, 1)
_ga90 = np.minimum((pl.Goals + pl.Assists) * 90 / pl.Minutes, 1)
pl["Expiring"] = pl.ContractMonthsLeft.between(0, 17)
pl["Score"] = np.where(pl.Minutes >= 900, (50 * _share + 30 * _ga90 + 20 * pl.Expiring.astype(int)).round(1), np.nan)

# Fact_Transfers
tr = rd("transfers")
tr["transfer_date"] = pd.to_datetime(tr.transfer_date)
tr["SeasonYear"] = 2000 + tr.transfer_season.str[:2].astype(int)
tr = tr[tr.SeasonYear.between(2015, 2025) & (tr.transfer_date <= CUTOFF)
        & ~tr.to_club_name.isin(["Without Club", "Retired", "Unknown"])].reset_index(drop=True)
tr["TransferKey"] = np.arange(1, len(tr) + 1)
_m = tr.transfer_date.dt.month
tr["TransferWindow"] = np.where(_m.between(6, 9), "Summer", np.where((_m == 12) | (_m <= 2), "Winter", "Other"))
tr["FeeType"] = np.where(tr.transfer_fee.isna(), "Undisclosed", np.where(tr.transfer_fee == 0, "Free", "Paid"))
_paid_mv = (tr.FeeType == "Paid") & (tr.market_value_in_eur > 0)
tr["FeeToValueRatio"] = np.where(_paid_mv, tr.transfer_fee / tr.market_value_in_eur, np.nan)
_legs = tr[["TransferKey", "player_id", "from_club_id", "to_club_id", "transfer_date", "transfer_fee"]]
_rev = _legs.drop(columns="TransferKey").rename(columns={"from_club_id": "to_club_id", "to_club_id": "from_club_id",
                                                         "transfer_date": "r_date", "transfer_fee": "r_fee"})
_p = _legs.merge(_rev, on=["player_id", "from_club_id", "to_club_id"])
_gap = (_p.r_date - _p.transfer_date).dt.days
_hit = ((_p.transfer_fee == 0) & (_gap > 0) & (_gap <= 400)) | \
       ((_p.transfer_fee.isna() | (_p.transfer_fee == 0)) & (_gap < 0) & (_gap >= -400) & (_p.r_fee == 0))
tr["IsLoanLike"] = tr.TransferKey.isin(_p.loc[_hit, "TransferKey"])
tr["SellerSeason"] = np.where(tr.TransferWindow == "Winter", tr.SeasonYear, tr.SeasonYear - 1)
tr = tr.merge(csl.rename(columns={"club_id": "to_club_id", "season": "SeasonYear", "competition_id": "BuyerLeague"}),
              on=["to_club_id", "SeasonYear"], how="left")
tr = tr.merge(csl.rename(columns={"club_id": "from_club_id", "season": "SellerSeason",
                                  "competition_id": "SellerLeague"}), on=["from_club_id", "SellerSeason"], how="left")
_tier = ref.set_index("competition_id").LeagueTier
tr["BuyerTier"] = tr.BuyerLeague.map(_tier).fillna("Other")
tr["SellerTier"] = tr.SellerLeague.map(_tier).fillna("Other")
tr = tr.merge(pl[["player_id", "dob", "position"]], on="player_id", how="left")
tr["Age"] = np.floor((tr.transfer_date - tr.dob).dt.days / 365.25)
tr["AgeGroup"] = pd.cut(tr.Age, [0, 20, 24, 28, 99], labels=["≤ 20", "21–24", "25–28", "≥ 29"]).astype(str)
assert len(tr) == 142115 and tr.IsLoanLike.sum() == 50190

# Resale (paid buys): first later non-loan move out of the buying club
_paid = tr.loc[tr.FeeType == "Paid", ["TransferKey", "player_id", "to_club_id", "transfer_date", "transfer_fee"]]
_sales = tr.loc[~tr.IsLoanLike, ["player_id", "from_club_id", "transfer_date", "transfer_fee"]].rename(
    columns={"from_club_id": "to_club_id", "transfer_date": "SaleDate", "transfer_fee": "SaleFee"})
_cand = _paid.merge(_sales, on=["player_id", "to_club_id"])
_cand = _cand[_cand.SaleDate > _cand.transfer_date].sort_values(["TransferKey", "SaleDate"]).drop_duplicates(
    "TransferKey")
_cand["ResaleProfit"] = np.where(_cand.SaleFee > 0, _cand.SaleFee - _cand.transfer_fee, np.nan)
tr = tr.merge(_cand[["TransferKey", "ResaleProfit"]], on="TransferKey", how="left")

# SuccessFlag: avg share of league minutes in the first 2 full seasons >= 50%
_mo, _yr = tr.transfer_date.dt.month, tr.transfer_date.dt.year
tr["FirstSeason"] = np.where(_mo >= 10, _yr + 1, _yr)
_el = tr.loc[tr.BuyerLeague.isin(ref.competition_id) & ~tr.IsLoanLike & (tr.FirstSeason <= 2024),
             ["TransferKey", "player_id", "to_club_id", "FirstSeason"]]
_j = _el.merge(pa[["player_id", "club_id", "season", "MinutesShare"]].rename(columns={"club_id": "to_club_id"}),
               on=["player_id", "to_club_id"], how="left")
_j["w"] = np.where((_j.season >= _j.FirstSeason) & (_j.season <= _j.FirstSeason + 1), _j.MinutesShare, 0)
_el = _el.merge((_j.groupby("TransferKey").w.sum() / 2).rename("MinutesShare2Y"), left_on="TransferKey",
                right_index=True)
_el["SuccessFlag"] = _el.MinutesShare2Y >= 0.5
tr = tr.merge(_el[["TransferKey", "SuccessFlag"]], on="TransferKey", how="left")

# club names (as Dim_Club: transfers names first, then clubs.csv)
club_name = pd.concat([tr[["to_club_id", "to_club_name"]].set_axis(["id", "n"], axis=1),
                       tr[["from_club_id", "from_club_name"]].set_axis(["id", "n"], axis=1)]
                      ).drop_duplicates("id").set_index("id").n
