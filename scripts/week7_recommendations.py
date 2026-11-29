"""Tuần 7 – tính số liệu cho các khuyến nghị ứng viên (cùng logic với model Power BI).
Chạy: python scripts/week7_recommendations.py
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
pct = lambda s: f"{s.mean():.1%} (n={len(s):,})"

# ---------------- Ref_League (decoded from the Enter Data step in Ref_League.tmdl)
tm = (ROOT / "Football_Market_Analyze.SemanticModel/definition/tables/Ref_League.tmdl").read_text(encoding="utf-8")
blob = tm.split('Binary.FromText("')[1].split('"')[0]
ref = pd.DataFrame(json.loads(zlib.decompress(base64.b64decode(blob), -15)),
                   columns=["competition_id", "LeagueName", "Country", "LeagueTier"])

# ---------------- league facts
games = rd("games", usecols=["game_id", "season", "competition_id", "date", "competition_type"])
games = games[games.competition_type == "domestic_league"].drop(columns="competition_type")
cg = rd("club_games", usecols=["game_id", "club_id", "own_goals", "opponent_goals", "is_win"])
x = cg.merge(games, on="game_id")
cnt = x.groupby(["club_id", "season", "competition_id"]).size().rename("n").reset_index()
csl = cnt.loc[cnt.groupby(["club_id", "season"]).n.idxmax(), ["club_id", "season", "competition_id"]]
x["draw"] = (x.own_goals == x.opponent_goals).astype(int)
cs = x.groupby(["club_id", "season", "competition_id"]).agg(
    Matches=("game_id", "size"), Wins=("is_win", "sum"), Draws=("draw", "sum")).reset_index()
cs["Points"] = 3 * cs.Wins + cs.Draws

ap = rd("appearances", usecols=["game_id", "player_id", "player_club_id", "minutes_played", "goals", "assists"])
pa = ap.merge(games[["game_id", "season"]], on="game_id").groupby(["player_id", "player_club_id", "season"]).agg(
    Minutes=("minutes_played", "sum"), Goals=("goals", "sum"), Assists=("assists", "sum")).reset_index()
pa = pa.rename(columns={"player_club_id": "club_id"}).merge(cs[["club_id", "season", "Matches"]],
                                                            on=["club_id", "season"], how="left")
pa["MinutesShare"] = pa.Minutes / (pa.Matches * 90)

pl = rd("players")
pl["dob"] = pd.to_datetime(pl.date_of_birth)
pl["position"] = pl.position.replace("Missing", "Unknown")

# ---------------- Fact_Transfers
tr = rd("transfers")
tr["transfer_date"] = pd.to_datetime(tr.transfer_date)
tr["SeasonYear"] = 2000 + tr.transfer_season.str[:2].astype(int)
tr = tr[tr.SeasonYear.between(2015, 2025) & (tr.transfer_date <= CUTOFF)
        & ~tr.to_club_name.isin(["Without Club", "Retired", "Unknown"])].reset_index(drop=True)
tr["TransferKey"] = np.arange(1, len(tr) + 1)
m = tr.transfer_date.dt.month
tr["TransferWindow"] = np.where(m.between(6, 9), "Summer", np.where((m == 12) | (m <= 2), "Winter", "Other"))
tr["FeeType"] = np.where(tr.transfer_fee.isna(), "Undisclosed", np.where(tr.transfer_fee == 0, "Free", "Paid"))
paid_mv = (tr.FeeType == "Paid") & (tr.market_value_in_eur > 0)
tr["FeeToValueRatio"] = np.where(paid_mv, tr.transfer_fee / tr.market_value_in_eur, np.nan)
legs = tr[["TransferKey", "player_id", "from_club_id", "to_club_id", "transfer_date", "transfer_fee"]]
rev = legs.drop(columns="TransferKey").rename(columns={"from_club_id": "to_club_id", "to_club_id": "from_club_id",
                                                       "transfer_date": "r_date", "transfer_fee": "r_fee"})
p = legs.merge(rev, on=["player_id", "from_club_id", "to_club_id"])
gap = (p.r_date - p.transfer_date).dt.days
hit = ((p.transfer_fee == 0) & (gap > 0) & (gap <= 400)) | \
      ((p.transfer_fee.isna() | (p.transfer_fee == 0)) & (gap < 0) & (gap >= -400) & (p.r_fee == 0))
tr["IsLoanLike"] = tr.TransferKey.isin(p.loc[hit, "TransferKey"])
tr["SellerSeason"] = np.where(tr.TransferWindow == "Winter", tr.SeasonYear, tr.SeasonYear - 1)
tr = tr.merge(csl.rename(columns={"club_id": "to_club_id", "season": "SeasonYear", "competition_id": "BuyerLeague"}),
              on=["to_club_id", "SeasonYear"], how="left")
tr = tr.merge(csl.rename(columns={"club_id": "from_club_id", "season": "SellerSeason",
                                  "competition_id": "SellerLeague"}), on=["from_club_id", "SellerSeason"], how="left")
tier = ref.set_index("competition_id").LeagueTier
name = ref.set_index("competition_id").LeagueName
tr["BuyerTier"] = tr.BuyerLeague.map(tier).fillna("Other")
tr["SellerTier"] = tr.SellerLeague.map(tier).fillna("Other")
tr = tr.merge(pl[["player_id", "dob", "position"]], on="player_id", how="left")
tr["Age"] = np.floor((tr.transfer_date - tr.dob).dt.days / 365.25)
tr["AgeGroup"] = pd.cut(tr.Age, [0, 20, 24, 28, 99], labels=["≤ 20", "21–24", "25–28", "≥ 29"]).astype(str)
assert len(tr) == 142115 and tr.IsLoanLike.sum() == 50190

# resale (paid buys): first later non-loan move out of the buying club
paid = tr.loc[tr.FeeType == "Paid", ["TransferKey", "player_id", "to_club_id", "transfer_date", "transfer_fee"]]
sales = tr.loc[~tr.IsLoanLike, ["player_id", "from_club_id", "transfer_date", "transfer_fee"]].rename(
    columns={"from_club_id": "to_club_id", "transfer_date": "SaleDate", "transfer_fee": "SaleFee"})
cand = paid.merge(sales, on=["player_id", "to_club_id"])
cand = cand[cand.SaleDate > cand.transfer_date].sort_values(["TransferKey", "SaleDate"]).drop_duplicates("TransferKey")
cand["ResaleProfit"] = np.where(cand.SaleFee > 0, cand.SaleFee - cand.transfer_fee, np.nan)
tr = tr.merge(cand[["TransferKey", "ResaleProfit"]], on="TransferKey", how="left")

# success flag
mo, yr = tr.transfer_date.dt.month, tr.transfer_date.dt.year
tr["FirstSeason"] = np.where(mo >= 10, yr + 1, yr)
el = tr.loc[tr.BuyerLeague.isin(ref.competition_id) & ~tr.IsLoanLike & (tr.FirstSeason <= 2024),
            ["TransferKey", "player_id", "to_club_id", "FirstSeason"]]
j = el.merge(pa[["player_id", "club_id", "season", "MinutesShare"]].rename(columns={"club_id": "to_club_id"}),
             on=["player_id", "to_club_id"], how="left")
j["w"] = np.where((j.season >= j.FirstSeason) & (j.season <= j.FirstSeason + 1), j.MinutesShare, 0)
el = el.merge((j.groupby("TransferKey").w.sum() / 2).rename("MinutesShare2Y"), left_on="TransferKey", right_index=True)
el["SuccessFlag"] = el.MinutesShare2Y >= 0.5
tr = tr.merge(el[["TransferKey", "SuccessFlag"]], on="TransferKey", how="left")
E = tr[tr.SuccessFlag.notna()].copy()
E["SuccessFlag"] = E.SuccessFlag.astype(bool)
print(f"Eligible deals {len(E):,}; success rate {E.SuccessFlag.mean():.1%}")


def by(df, col, val="SuccessFlag", order=None):
    g = df.groupby(col)[val].agg(["size", "mean"])
    g = g.loc[[o for o in order if o in g.index]] if order else g
    return "  ".join(f"{k}: {r['mean']:.1%} (n={int(r['size']):,})" for k, r in g.iterrows())


AGES = ["≤ 20", "21–24", "25–28", "≥ 29"]
print("\n[A] Success by fee type:", by(E, "FeeType"))
print("[B] Success by age group:", by(E, "AgeGroup", order=AGES))
print("    paid deals only:     ", by(E[E.FeeType == "Paid"], "AgeGroup", order=AGES))
print("[C] Success by window:", by(E, "TransferWindow", order=["Summer", "Winter", "Other"]))
print("    paid deals only:  ", by(E[E.FeeType == "Paid"], "TransferWindow", order=["Summer", "Winter"]))
print("[D] Success by seller tier, Top 5 buyers, paid:",
      by(E[(E.BuyerTier == "Top 5") & (E.FeeType == "Paid")], "SellerTier"))
print("    by buyer tier (all):", by(E, "BuyerTier"))

# [E] fee / market value by seller league (paid deals with a value)
fv = tr[tr.FeeToValueRatio.notna()]
g = fv.groupby("SellerLeague").FeeToValueRatio.agg(["size", "median"]).query("size >= 30").sort_values("median")
g.index = g.index.map(lambda c: name.get(c, c))
print("\n[E] Median fee/value by selling league (n>=30):")
print(g.round(2).to_string())
print("    overall median", round(fv.FeeToValueRatio.median(), 2),
      "| by seller tier:", fv.groupby("SellerTier").FeeToValueRatio.median().round(2).to_dict())
# success of paid buys by Top 5 clubs, by selling league
s5 = E[(E.BuyerTier == "Top 5") & (E.FeeType == "Paid")]
g2 = s5.groupby("SellerLeague").SuccessFlag.agg(["size", "mean"]).query("size >= 30").sort_values("mean")
g2.index = g2.index.map(lambda c: name.get(c, c))
print("    Top 5 buyers, paid: success by selling league (n>=30):")
print(g2.round(3).to_string())

# [F] market value by age (valuations 2015+)
pv = rd("player_valuations", usecols=["player_id", "date", "market_value_in_eur"])
pv["date"] = pd.to_datetime(pv.date)
pv = pv[(pv.date >= "2015-01-01") & (pv.date <= CUTOFF)].merge(pl[["player_id", "dob"]], on="player_id", how="left")
pv["Age"] = np.floor((pv.date - pv.dob).dt.days / 365.25)
va = pv[pv.Age.between(16, 38)].groupby("Age").market_value_in_eur.median()
print("\n[F] Median market value by age:", {int(k): int(v) for k, v in va.items()})
print("    peak age", int(va.idxmax()), "value", int(va.max()))

# [G] resale profit by age group (paid buys later sold for a fee)
R = tr[tr.ResaleProfit.notna()]
gr = R.groupby("AgeGroup").ResaleProfit.agg(size="size", median="median", profitable=lambda s: (s > 0).mean())
print("\n[G] Resale by age at purchase:")
print(gr.loc[[a for a in AGES if a in gr.index]].round(3).to_string())
print("    overall median", R.ResaleProfit.median(), "profitable", f"{(R.ResaleProfit > 0).mean():.1%}")

# [H] club efficiency (2015-2025): net spend vs points
spend = tr.groupby("to_club_id").transfer_fee.sum()
income = tr.groupby("from_club_id").transfer_fee.sum()
pts = cs[cs.season.between(2015, 2025)].groupby("club_id").agg(Points=("Points", "sum"), Seasons=("season", "nunique"),
                                                               Matches=("Matches", "sum"))
league_now = csl[csl.season == 2025].set_index("club_id").competition_id
club = pts.join(spend.rename("Spend")).join(income.rename("Income")).fillna({"Spend": 0, "Income": 0})
club["Net"] = club.Spend - club.Income
club["PPG"] = club.Points / club.Matches
club["League"] = league_now.reindex(club.index).map(lambda c: name.get(c, c))
cn = pd.concat([tr[["to_club_id", "to_club_name"]].set_axis(["id", "n"], axis=1),
                tr[["from_club_id", "from_club_name"]].set_axis(["id", "n"], axis=1)]).drop_duplicates("id").set_index("id").n
club["Club"] = cn.reindex(club.index)
full = club[club.Seasons >= 10]
print(f"\n[H] Clubs with >= 10 league seasons 2015-2025: {len(full)}")
print("    corr(net spend, points per game) =", round(full.Net.corr(full.PPG), 2),
      "| corr(spend, PPG) =", round(full.Spend.corr(full.PPG), 2))
top = full.sort_values("PPG", ascending=False).head(25)
print("    top 25 by points per game – net sellers among them:")
print(top.loc[top.Net < 0, ["Club", "League", "Points", "PPG", "Net"]].assign(Net=lambda d: (d.Net / 1e6).round(1),
                                                                              PPG=lambda d: d.PPG.round(2)).to_string())
print("    top 25 by PPG – biggest net spenders:")
print(top.nlargest(5, "Net")[["Club", "League", "Points", "PPG", "Net"]].assign(
    Net=lambda d: (d.Net / 1e6).round(1), PPG=lambda d: d.PPG.round(2)).to_string())

# [I] money flow by tier (paid fees)
flow = tr.pivot_table(index="SellerTier", columns="BuyerTier", values="transfer_fee", aggfunc="sum") / 1e9
print("\n[I] Money flow (bn €), rows = seller tier, columns = buyer tier:")
print(flow.round(2).to_string())

# [J] Player Finder: expiring contracts with high score
last = pa[pa.season == 2025].assign(ClubMinutes=lambda d: d.Matches * 90).groupby("player_id")[
    ["Minutes", "Goals", "Assists", "ClubMinutes"]].sum()
ce = pd.to_datetime(pl.contract_expiration_date)
pl["ContractMonthsLeft"] = (ce.dt.year - 2026) * 12 + ce.dt.month - 11
pl["AgeNow"] = np.floor((CUTOFF - pl.dob).dt.days / 365.25)
P = pl.merge(last, left_on="player_id", right_index=True, how="left")
share = np.minimum(P.Minutes / P.ClubMinutes, 1)
ga90 = np.minimum((P.Goals + P.Assists) * 90 / P.Minutes, 1)
exp = P.ContractMonthsLeft.between(0, 17)
P["Score"] = np.where(P.Minutes >= 900, (50 * share + 30 * ga90 + 20 * exp.astype(int)).round(1), np.nan)
S = P[P.Score.notna()]
print(f"\n[J] Players with score {len(S):,}; expiring {exp[S.index].sum():,}")
print("    median value: expiring", S.loc[exp[S.index], "market_value_in_eur"].median(),
      "| others", S.loc[~exp[S.index], "market_value_in_eur"].median())
cols = ["name", "position", "AgeNow", "current_club_name", "market_value_in_eur", "ContractMonthsLeft", "Score"]
print("    shortlist by position (expiring, age <= 29):")
for pos in ["Attack", "Midfield", "Defender", "Goalkeeper"]:
    t = S[(S.position == pos) & exp[S.index] & (S.AgeNow <= 29)].nlargest(3, "Score")[cols]
    print(f"    {pos}: " + "; ".join(f"{r['name']} ({int(r.AgeNow)}, {r.current_club_name}, "
                                    f"€{r.market_value_in_eur / 1e6:.1f}m, {int(r.ContractMonthsLeft)} mo, {r.Score})"
                                    for _, r in t.iterrows()))

# [K] where to buy: reference leagues only, buyers from the Top 5 (as on page 2 with BuyerTier = Top 5)
refset = set(ref.competition_id)
t5 = tr[(tr.BuyerTier == "Top 5") & tr.SellerLeague.isin(refset)]
k = t5.groupby("SellerLeague").agg(PaidDeals=("FeeType", lambda s: (s == "Paid").sum()),
                                   FeeToValue=("FeeToValueRatio", "median"))
k = k.join(E[(E.BuyerTier == "Top 5") & E.SellerLeague.isin(refset)].groupby("SellerLeague").SuccessFlag.agg(
    Eligible="size", Success="mean"))
k.index = k.index.map(lambda c: name.get(c, c) + f" [{c}]")
print("\n[K] Buyers in Top 5 leagues – by selling league:")
print(k.sort_values("FeeToValue").round(3).to_string())

# [L] selling leagues: top clubs by points 2015-2025 inside the league, and their net spend (as page 3 + League slicer)
for lg in ["PO1", "NL1", "BE1", "TR1"]:
    pts_l = cs[(cs.competition_id == lg) & cs.season.between(2015, 2025)].groupby("club_id").Points.sum()
    sp = tr[tr.BuyerLeague == lg].groupby("to_club_id").transfer_fee.sum()
    inc = tr[tr.SellerLeague == lg].groupby("from_club_id").transfer_fee.sum()
    t = pd.DataFrame({"Points": pts_l}).join(sp.rename("Spend")).join(inc.rename("Income")).fillna(0)
    t["Net_m"] = ((t.Spend - t.Income) / 1e6).round(1)
    t["Club"] = cn.reindex(t.index)
    print(f"\n[L] {name[lg]} – top 5 by points:")
    print(t.nlargest(5, "Points")[["Club", "Points", "Net_m"]].to_string())
