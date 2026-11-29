"""Tuần 4 – giá trị mong đợi của các measure DAX và điểm cầu thủ (Player Score).
Logic bám đúng định nghĩa trong WEEK4.md.  Chạy: python scripts/week4_checkpoints.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
rd = lambda t, **k: pd.read_csv(RAW / f"{t}.csv", low_memory=False, **k)
CUTOFF = pd.Timestamp("2026-11-22")

games = rd("games", usecols=["game_id", "season", "competition_id", "competition_type"])
games = games[games.competition_type == "domestic_league"]
cg = rd("club_games", usecols=["game_id", "club_id", "own_goals", "opponent_goals", "is_win"]).merge(games, on="game_id")
cg["draw"] = (cg.own_goals == cg.opponent_goals).astype(int)
cs = cg.groupby(["club_id", "season", "competition_id"]).agg(
    Matches=("game_id", "size"), Wins=("is_win", "sum"), Draws=("draw", "sum")).reset_index()
cs["Points"] = cs.Wins * 3 + cs.Draws

ap = rd("appearances", usecols=["game_id", "player_id", "player_club_id", "minutes_played", "goals", "assists"])
ap = ap.merge(games[["game_id", "season"]], on="game_id")
pa = ap.groupby(["player_id", "player_club_id", "season"]).agg(
    Minutes=("minutes_played", "sum"), Goals=("goals", "sum"), Assists=("assists", "sum")).reset_index()
pa = pa.rename(columns={"player_club_id": "club_id"}).merge(cs[["club_id", "season", "Matches"]], on=["club_id", "season"])

# ---------------- Player Score (season 2025/26)
last = pa[pa.season == 2025].assign(ClubMinutes=lambda d: d.Matches * 90).groupby("player_id")[
    ["Minutes", "Goals", "Assists", "ClubMinutes"]].sum()
pl = rd("players")
pl["position"] = pl.position.replace("Missing", "Unknown")
ce = pd.to_datetime(pl.contract_expiration_date)
pl["ContractMonthsLeft"] = (ce.dt.year - 2026) * 12 + ce.dt.month - 11
pl = pl.merge(last, left_on="player_id", right_index=True, how="left")
share = np.minimum(pl.Minutes / pl.ClubMinutes, 1)
ga90 = np.minimum((pl.Goals + pl.Assists) * 90 / pl.Minutes, 1)
bonus = pl.ContractMonthsLeft.between(0, 17).astype(int)
pl["Score"] = np.where(pl.Minutes >= 900, (50 * share + 30 * ga90 + 20 * bonus).round(1), np.nan)
s = pl[pl.Score.notna()]
print("== Player Finder")
print(f"Players with score {len(s):,}; expiring contracts {(s.ContractMonthsLeft.between(0, 17)).sum():,}; "
      f"median current value {s.market_value_in_eur.median():,.0f}")
for pos, g in s.groupby("position"):
    top = g.nlargest(3, "Score")[["name", "current_club_name", "Score"]].values.tolist()
    print(f"  {pos:<10} n={len(g):>5}  top3: {top}")

# ---------------- Transfers measures (reuse week 3 logic quickly)
tr = rd("transfers")
tr["transfer_date"] = pd.to_datetime(tr.transfer_date)
tr["SeasonYear"] = 2000 + tr.transfer_season.str[:2].astype(int)
tr = tr[tr.SeasonYear.between(2015, 2025) & (tr.transfer_date <= CUTOFF)
        & ~tr.to_club_name.isin(["Without Club", "Retired", "Unknown"])]
paid = tr[tr.transfer_fee > 0]
print("\n== Market")
print(f"Total Spend {tr.transfer_fee.sum() / 1e9:.2f}bn; Deals {len(tr):,}; Paid Deals {len(paid):,}; "
      f"Median Fee {paid.transfer_fee.median():,.0f}")
pv = rd("player_valuations", usecols=["date", "market_value_in_eur"])
pv["date"] = pd.to_datetime(pv.date)
pv = pv[(pv.date >= "2015-01-01") & (pv.date <= CUTOFF)]
print(f"Median Market Value (valuations 2015+) {pv.market_value_in_eur.median():,.0f}")

# Club example: spend, income, net spend, points (all seasons) for Chelsea (631) and Benfica (294)
for cid, name in [(631, "Chelsea"), (294, "Benfica")]:
    spend = tr.loc[tr.to_club_id == cid, "transfer_fee"].sum()
    income = tr.loc[tr.from_club_id == cid, "transfer_fee"].sum()
    pts = cs.loc[cs.club_id == cid, "Points"].sum()
    print(f"{name}: spend {spend / 1e6:,.1f}m, income {income / 1e6:,.1f}m, net {(spend - income) / 1e6:,.1f}m, "
          f"points (2012-2025) {pts}")
