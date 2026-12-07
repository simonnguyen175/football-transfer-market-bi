"""Tuần 7 – số liệu cho khuyến nghị theo bối cảnh:
giám đốc thể thao của một CLB top đầu (Top 5 giải); câu hỏi lớn: tiền có mua được chiến thắng?
Phạm vi phân tích: mùa 2020/21–2025/26 (lọc ở báo cáo; model vẫn giữ 2015–2025).
Chạy: python scripts/week7_top_clubs.py [năm bắt đầu, mặc định 2020]
"""
from transfer_facts import *  # noqa: F401,F403  (tr, cs, pl, ref, name, TOP5, club_name …)

START = int(sys.argv[1]) if len(sys.argv) > 1 else 2020
tr = tr[tr.SeasonYear >= START].copy()
cs = cs[cs.season.between(START, 2025)].copy()
print(f"Scope: seasons {START}/{str(START + 1)[2:]} – 2025/26; transfers {len(tr):,}")

# ---------------- 20 top clubs = 4 clubs with most league points in scope in each Top-5 league
pts = cs[cs.competition_id.isin(TOP5)].groupby(["competition_id", "club_id"]).Points.sum().reset_index()
top = pts.sort_values("Points", ascending=False).groupby("competition_id").head(4)
top = top.assign(Club=top.club_id.map(club_name), League=top.competition_id.map(name)).sort_values(
    ["competition_id", "Points"], ascending=[True, False])
TOP = set(top.club_id)
print(f"== 20 top clubs (club_id, name, league, points {START}-2025)")
print(top[["club_id", "Club", "League", "Points"]].to_string(index=False))

E = tr[tr.SuccessFlag.notna()].copy()
E["SuccessFlag"] = E.SuccessFlag.astype(bool)
T = tr[tr.to_club_id.isin(TOP)].copy()
TE = E[E.to_club_id.isin(TOP)].copy()


def rate(df):
    return f"{df.SuccessFlag.mean():.1%} (n={len(df):,})"


def by(df, col, order=None):
    g = df.groupby(col).SuccessFlag.agg(["size", "mean"])
    g = g.loc[[o for o in order if o in g.index]] if order else g
    return "  ".join(f"{k}: {r['mean']:.1%} (n={int(r['size']):,})" for k, r in g.iterrows())


paidT = T[T.FeeType == "Paid"]
print(f"\n[T0] top-club buys: deals {len(T):,}, paid {len(paidT):,}, spend €{paidT.transfer_fee.sum() / 1e9:.2f}bn, "
      f"median fee €{paidT.transfer_fee.median() / 1e6:.1f}m (market €{tr.loc[tr.FeeType == 'Paid', 'transfer_fee'].median() / 1e6:.1f}m)")
print(f"     success: top clubs {rate(TE)} | market {rate(E)}")
print("     by fee type:", by(TE, "FeeType"))

# [T1] fee band (paid) – does a higher fee buy more certainty?
BANDS = ["< €10m", "€10–30m", "€30–60m", "€60–100m", "≥ €100m"]
for d in (T, TE):
    d.loc[:, "FeeBand"] = pd.cut(d.transfer_fee, [0, 10e6, 30e6, 60e6, 100e6, 1e12], right=False, labels=BANDS).astype(str)
print("\n[T1] success by fee band (top clubs, paid):", by(TE[TE.FeeType == "Paid"], "FeeBand", BANDS))
fb = T[T.FeeType == "Paid"].groupby("FeeBand").agg(Deals=("TransferKey", "size"),
                                                    FeeToValue=("FeeToValueRatio", "median"))
print(fb.loc[[b for b in BANDS if b in fb.index]].round(2).to_string())

# [T2] age
AGES = ["≤ 20", "21–24", "25–28", "≥ 29"]
print("\n[T2] success by age (top clubs, all):", by(TE, "AgeGroup", AGES))
print("     paid only:                      ", by(TE[TE.FeeType == "Paid"], "AgeGroup", AGES))
print("     paid >= €30m:                   ", by(TE[TE.transfer_fee >= 30e6], "AgeGroup", AGES))

# [T3] where from
refset = set(ref.competition_id)
TE = TE.assign(Source=np.where(TE.from_club_id.isin(TOP), "Other top club",
                               np.where(TE.SellerTier == "Top 5", "Top 5 (non-top club)",
                                        np.where(TE.SellerTier == "Selling League", "Selling league", "Other league"))))
T = T.assign(Source=np.where(T.from_club_id.isin(TOP), "Other top club",
                             np.where(T.SellerTier == "Top 5", "Top 5 (non-top club)",
                                      np.where(T.SellerTier == "Selling League", "Selling league", "Other league"))))
SRC = ["Other top club", "Top 5 (non-top club)", "Selling league", "Other league"]
print("\n[T3] success by source (top clubs, paid):", by(TE[TE.FeeType == "Paid"], "Source", SRC))
print("     fee/value by source:", T.groupby("Source").FeeToValueRatio.median().round(2).to_dict())
k = T[T.SellerLeague.isin(refset)].groupby("SellerLeague").agg(
    PaidDeals=("FeeType", lambda s: (s == "Paid").sum()), FeeToValue=("FeeToValueRatio", "median"))
k = k.join(TE[TE.SellerLeague.isin(refset)].groupby("SellerLeague").SuccessFlag.agg(Eligible="size", Success="mean"))
k.index = k.index.map(lambda c: f"{name[c]} [{c}]")
print("     by selling league (top-club buyers):")
print(k.sort_values("FeeToValue").round(3).to_string())

# [T4] window
print("\n[T4] success by window (top clubs):", by(TE, "TransferWindow", ["Summer", "Winter"]))
print("     paid:", by(TE[TE.FeeType == "Paid"], "TransferWindow", ["Summer", "Winter"]))

# [T5] resale
R = T[T.ResaleProfit.notna()]
g = R.groupby("AgeGroup").ResaleProfit.agg(size="size", median="median", profitable=lambda s: (s > 0).mean())
print("\n[T5] resale by age (top clubs):")
print(g.loc[[a for a in AGES if a in g.index]].round(3).to_string())
print(f"     overall median €{R.ResaleProfit.median() / 1e6:.2f}m, profitable {(R.ResaleProfit > 0).mean():.1%}")

# [T6] efficiency among the 20 top clubs (page 3)
spend = tr.groupby("to_club_id").transfer_fee.sum()
income = tr.groupby("from_club_id").transfer_fee.sum()
p = cs.groupby("club_id").agg(Points=("Points", "sum"), Matches=("Matches", "sum"))
c = top.set_index("club_id")[["Club", "League"]].join(p).join(spend.rename("Spend")).join(income.rename("Income"))
c["Net_m"] = ((c.Spend - c.Income) / 1e6).round(1)
c["Spend_m"] = (c.Spend / 1e6).round(1)
c["PtsPerEm"] = (c.Points / (c.Spend / 1e6)).round(2)
c["PPG"] = (c.Points / c.Matches).round(2)
print(f"\n[T6] top clubs – points, spend, net spend ({START}-2025):")
print(c.sort_values("Net_m", ascending=False)[["Club", "League", "Points", "PPG", "Spend_m", "Net_m", "PtsPerEm"]].to_string())
print("     corr(net spend, PPG) =", round(c.Net_m.corr(c.PPG), 2), "| corr(spend, PPG) =", round(c.Spend_m.corr(c.PPG), 2))

# [T7] shortlist: scored players, value €15-100m, age <= 28, not already at a top club
cur_top = set(c.Club)
S = pl[pl.Score.notna() & pl.market_value_in_eur.between(15e6, 100e6) & (pl.AgeNow <= 28)].copy()
S["AtTopClub"] = S.current_club_id.isin(TOP)
print(f"\n[T7] candidates €15-100m, age <= 28: {len(S):,} (at top clubs {S.AtTopClub.sum()}), "
      f"expiring {S.Expiring.sum()}; median value €{S.market_value_in_eur.median() / 1e6:.1f}m")
cols = ["name", "AgeNow", "current_club_name", "market_value_in_eur", "ContractMonthsLeft", "Score"]
for pos in ["Attack", "Midfield", "Defender", "Goalkeeper"]:
    t = S[(S.position == pos) & ~S.AtTopClub].nlargest(4, "Score")
    print(f"  {pos}: " + "; ".join(f"{r['name']} ({int(r.AgeNow)}, {r.current_club_name}, €{r.market_value_in_eur / 1e6:.0f}m, "
                                  f"{int(r.ContractMonthsLeft) if pd.notna(r.ContractMonthsLeft) else '?'} mo, {r.Score})"
                                  for _, r in t.iterrows()))
ex = S[S.Expiring & ~S.AtTopClub].nlargest(6, "Score")
print("  expiring (<18 mo): " + "; ".join(f"{r['name']} ({r.position}, {int(r.AgeNow)}, {r.current_club_name}, "
                                          f"€{r.market_value_in_eur / 1e6:.0f}m, {r.Score})" for _, r in ex.iterrows()))

# ---------------- extra recommendations (added 2026-12-05)
# [T8] role at the old club = share of league minutes in the season before the move (all clubs that season)
form = pa.assign(ClubMin=pa.Matches * 90).groupby(["player_id", "season"]).agg(
    Min=("Minutes", "sum"), ClubMin=("ClubMin", "sum")).reset_index()
form["PrevShare"] = np.minimum(form.Min / form.ClubMin, 1)
form["SeasonYear"] = form.season + 1
T = T.merge(form[["player_id", "SeasonYear", "PrevShare"]], on=["player_id", "SeasonYear"], how="left")
ROLES = ["< 25% / no data", "25–50%", "50–75%", "≥ 75%"]
T["PrevRole"] = np.select([T.PrevShare.isna() | (T.PrevShare < .25), T.PrevShare < .5, T.PrevShare < .75],
                          ROLES[:3], ROLES[3])
TE = T[T.SuccessFlag.notna()].copy()
TE["SuccessFlag"] = TE.SuccessFlag.astype(bool)
print("\n[T8] success by league minutes share in the season before the move (top clubs):", by(TE, "PrevRole", ROLES))
print("     median fee/value:", T.groupby("PrevRole").FeeToValueRatio.median().round(2).to_dict())
for a in AGES:
    d = TE[TE.AgeGroup == a]
    print(f"     {a}: >= 50% before {rate(d[d.PrevShare >= .5])} | < 50% / no data {rate(d[~(d.PrevShare >= .5)])}")

# [T9] window: page 2 cards (fee/value over all paid deals, success over eligible deals) + month inside the summer
for w in ["Summer", "Winter"]:
    print(f"\n[T9] {w}: median fee/value {T[T.TransferWindow == w].FeeToValueRatio.median():.2f}, "
          f"success {rate(TE[TE.TransferWindow == w])}", end="")
P = TE[TE.FeeType == "Paid"].copy()
_mo = P.transfer_date.dt.month
P["Timing"] = np.select([_mo.isin([6, 7]), _mo == 8, _mo == 9, P.TransferWindow == "Winter"],
                        ["Jun–Jul", "Aug", "Sep", "Winter"], "Other")
print("\n     paid deals by month:", by(P, "Timing", ["Jun–Jul", "Aug", "Sep", "Winter"]))
print("     paid fee/value by month:", P.groupby("Timing").FeeToValueRatio.median().round(2).to_dict())

# [T10] free agents vs paid signings
print("\n[T10] free vs paid by age (top clubs):")
for a in AGES:
    print(f"     {a}: free {rate(TE[(TE.FeeType == 'Free') & (TE.AgeGroup == a)])} | "
          f"paid {rate(TE[(TE.FeeType == 'Paid') & (TE.AgeGroup == a)])}")
fs = TE[(TE.FeeType == "Free") & TE.SuccessFlag & (TE.Age >= 23)].merge(pl[["player_id", "name"]], on="player_id")
print("     free signings (age >= 23) who became starters: " + "; ".join(
    f"{r['name']} ({club_name[r.to_club_id]})" for _, r in fs.nlargest(10, "market_value_in_eur").iterrows()))

# [T11] number of paid signings vs league points (page 3 table)
c = c.join(T[T.FeeType == "Paid"].groupby("to_club_id").size().rename("PaidDeals"))
print(f"\n[T11] paid deals per top club vs PPG: corr {c.PaidDeals.corr(c.PPG):.2f}")
print(c.sort_values("PaidDeals")[["Club", "PaidDeals", "Points", "PPG"]].to_string())

# [T12] the rules together: starter before (>= 50%), age 21–28, summer window
rules = (TE.PrevShare >= .5) & TE.Age.between(21, 28) & (TE.TransferWindow == "Summer")
print(f"\n[T12] starter before + age 21–28 + summer: {rate(TE[rules])} | the rest {rate(TE[~rules])}")

# ---------------- spending and player-selection findings (added 2026-12-05, hypotheses taken from press analysis)
PD = T[T.FeeType == "Paid"]
PE = TE[TE.FeeType == "Paid"].copy()

# [T13] age economics: price premium, cost per starter, market value 2 years later
ae = PD.groupby("AgeGroup").agg(PaidDeals=("TransferKey", "size"), FeeToValue=("FeeToValueRatio", "median"),
                                Spend_bn=("transfer_fee", lambda s: s.sum() / 1e9)).loc[AGES]
ce = PE.groupby("AgeGroup").agg(Hit=("SuccessFlag", "mean"), Spend=("transfer_fee", "sum"),
                                Starters=("SuccessFlag", "sum"))
ae["Hit"] = ce.Hit
ae["CostPerStarter_m"] = ce.Spend / ce.Starters / 1e6
val = rd("player_valuations", usecols=["player_id", "date", "market_value_in_eur"])
val["date"] = pd.to_datetime(val.date)
val = val.sort_values("date")
D2 = PD[PD.transfer_date <= "2024-09-30"].assign(t2=lambda d: d.transfer_date + pd.Timedelta(days=730)).sort_values("t2")
D2 = pd.merge_asof(D2, val.rename(columns={"market_value_in_eur": "Value2Y", "date": "vdate"}), left_on="t2",
                   right_on="vdate", by="player_id", direction="backward", tolerance=pd.Timedelta(days=270))
D2 = D2[D2.Value2Y.notna()].assign(Keep=lambda d: d.Value2Y / d.transfer_fee)
ae["Value2Y_per_fee"] = D2.groupby("AgeGroup").Keep.median()
print("\n[T13] age economics (top clubs, paid): fee/value, hit rate, € per starter, value 2 years later / fee")
print(ae.round(2).to_string())
print("     fee >= €30m, value 2 years later / fee:",
      D2[D2.transfer_fee >= 30e6].groupby("AgeGroup").Keep.agg(["size", "median"]).round(2).to_dict("index"))
print("     value 2 years later / fee by outcome:", D2[D2.SuccessFlag.notna()].groupby("SuccessFlag").Keep.median().round(2).to_dict())

# [T14] top clubs as sellers: what the market pays by age at sale
SL = tr[tr.from_club_id.isin(TOP)]
sg = SL[SL.FeeType == "Paid"].groupby("AgeGroup").agg(Sales=("TransferKey", "size"), FeeToValue=("FeeToValueRatio", "median")).loc[AGES]
sg["ShareWithFee"] = SL[~SL.IsLoanLike].assign(p=lambda d: d.FeeType == "Paid").groupby("AgeGroup").p.mean()
print("\n[T14] top clubs selling, by age at sale:"); print(sg.round(2).to_string())

# [T15] first season -> second season (paid signings)
j = PE[["TransferKey", "player_id", "to_club_id", "FirstSeason"]].merge(
    pa[["player_id", "club_id", "season", "MinutesShare"]].rename(columns={"club_id": "to_club_id"}), on=["player_id", "to_club_id"], how="left")
PE["S1"] = PE.TransferKey.map(j[j.season == j.FirstSeason].groupby("TransferKey").MinutesShare.sum()).fillna(0)
PE["S2"] = PE.TransferKey.map(j[j.season == j.FirstSeason + 1].groupby("TransferKey").MinutesShare.sum()).fillna(0)
print("\n[T15] paid signings: minutes share in season 1 -> starter (>= 50%) in season 2")
for lab, d in [(">= 50%", PE[PE.S1 >= .5]), ("25–50%", PE[(PE.S1 >= .25) & (PE.S1 < .5)]), ("< 25%", PE[PE.S1 < .25])]:
    print(f"     season 1 {lab}: n={len(d)}, starter in season 2 {(d.S2 >= .5).mean():.1%}, no league minutes in season 2 {(d.S2 == 0).mean():.1%}")

# [T16] hype: market value change in the 12 months before the move (paid)
H = PE.assign(t0=lambda d: d.transfer_date - pd.Timedelta(days=365)).sort_values("t0")
H = pd.merge_asof(H, val.rename(columns={"market_value_in_eur": "ValueBefore", "date": "vdate"}), left_on="t0",
                  right_on="vdate", by="player_id", direction="backward", tolerance=pd.Timedelta(days=200))
H = H[H.ValueBefore.notna() & (H.market_value_in_eur > 0)]
H["Trend"] = pd.cut(H.market_value_in_eur / H.ValueBefore, [0, 0.9, 1.25, 2, 99],
                    labels=["falling (< 0.9x)", "stable", "rising (1.25–2x)", "doubled or more"])
print("\n[T16] value trend in the 12 months before the move (paid):")
print(H.groupby("Trend", observed=True).agg(n=("SuccessFlag", "size"), Hit=("SuccessFlag", "mean"),
                                            FeeToValue=("FeeToValueRatio", "median"), MedianAge=("Age", "median")).round(3).to_string())

# [T17] goals need minutes: attackers and midfielders, previous season (>= 450 minutes)
fm = pa.groupby(["player_id", "season"]).agg(M=("Minutes", "sum"), G=("Goals", "sum"), A=("Assists", "sum")).reset_index()
fm["GA90"] = (fm.G + fm.A) * 90 / fm.M.where(fm.M >= 450)
fm["SeasonYear"] = fm.season + 1
AM = PE[PE.position.isin(["Attack", "Midfield"])].merge(fm[["player_id", "SeasonYear", "GA90"]], on=["player_id", "SeasonYear"], how="left")
AM = AM[AM.GA90.notna()]
AM["HighOutput"] = AM.GA90 >= AM.GA90.quantile(2 / 3)
AM["Starter"] = AM.PrevShare >= .6
print("\n[T17] attackers + midfielders (paid): top-third goals+assists per 90 x starter (>= 60% of minutes) last season")
print(AM.groupby(["HighOutput", "Starter"]).agg(n=("SuccessFlag", "size"), Hit=("SuccessFlag", "mean"),
                                                 MedianFee_m=("transfer_fee", lambda s: s.median() / 1e6)).round(3).to_string())

# [T18] source ladder: how close is the selling club to the buyer?
PE["Ladder"] = np.where(PE.from_club_id.isin(TOP), "1 other top club", np.where(PE.SellerLeague == PE.BuyerLeague, "2 same league",
                np.where(PE.SellerTier == "Top 5", "3 other Top-5 league", np.where(PE.SellerTier == "Selling League", "4 selling league", "5 other league"))))
print("\n[T18] source ladder (paid):")
print(PE.groupby("Ladder").agg(n=("SuccessFlag", "size"), Hit=("SuccessFlag", "mean"), FeeToValue=("FeeToValueRatio", "median")).round(3).to_string())
same = PE.SellerLeague == PE.BuyerLeague
print(f"     same league {rate(PE[same])} | other league {rate(PE[~same])}; all deals: same {rate(TE[TE.SellerLeague == TE.BuyerLeague])} | other {rate(TE[TE.SellerLeague != TE.BuyerLeague])}")

# shortlist check against the new rules
for nm in ["Christoph Baumgartner", "Adrien Truffert"]:
    r = pl[pl.name == nm].iloc[0]
    vv = val[val.player_id == r.player_id]
    before = vv[vv.date <= CUTOFF - pd.Timedelta(days=365)].market_value_in_eur.iloc[-1]
    print(f"     {nm}: value now €{r.market_value_in_eur / 1e6:.0f}m, 12 months ago €{before / 1e6:.0f}m, "
          f"minutes share 2025/26 {min(r.Minutes / r.ClubMinutes, 1):.0%}, G+A {int(r.Goals + r.Assists)}")
