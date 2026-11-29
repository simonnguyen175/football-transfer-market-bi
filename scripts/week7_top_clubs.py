"""Tuần 7 – số liệu cho khuyến nghị theo bối cảnh:
giám đốc thể thao của một CLB top đầu (Top 5 giải), ngân sách hè tối đa €100 triệu.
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

# [T1] fee band (paid) – how to split €100m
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

# [T7] shortlist within budget: scored players, value €15-100m, age <= 28, not already at a top club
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
