"""Expected dashboard numbers for pages 4-6 (20 top clubs, seasons 2020/21+).
Replica of the columns added on 2026-12-05 (Player_Season, SourceLeague, Season1Role, PrevSeasonRole,
ValueBefore, Value2Y, ValueTrend in Power Query and DAX), written with the report's default view:
all eligible deals, not paid-only.  Run: python scripts/week7_dashboard_check.py
"""
from transfer_facts import *  # noqa: F401,F403

pd.set_option("display.width", 250)
START = 2020
cs2 = cs[cs.season.between(START, 2025)]
pts = cs2[cs2.competition_id.isin(TOP5)].groupby(["competition_id", "club_id"]).Points.sum().reset_index()
TOP = set(pts.sort_values("Points", ascending=False).groupby("competition_id").head(4).club_id)

# Player_PrevSeason
ps = pa.assign(ClubMinutes=pa.Matches * 90).groupby(["player_id", "season"]).agg(
    Minutes=("Minutes", "sum"), Goals=("Goals", "sum"), Assists=("Assists", "sum"),
    ClubMinutes=("ClubMinutes", "sum")).reset_index()
ps["PrevShare"] = np.where(ps.ClubMinutes > 0, np.minimum(ps.Minutes / ps.ClubMinutes, 1), np.nan)
ps["PrevGA90"] = np.where(ps.Minutes >= 450, (ps.Goals + ps.Assists) * 90 / ps.Minutes, np.nan)
ps["SeasonYear"] = ps.season + 1
tr = tr.merge(ps[["player_id", "SeasonYear", "PrevShare", "PrevGA90"]], on=["player_id", "SeasonYear"], how="left")
assert tr.TransferKey.is_unique
tr["SourceLeague"] = np.where(tr.SellerLeague.notna() & (tr.SellerLeague == tr.BuyerLeague), "Same league", "Other league")
ROLES = ["< 25% / no data", "25–50%", "50–75%", "≥ 75%"]
tr["PrevSeasonRole"] = np.select([tr.PrevShare.isna() | (tr.PrevShare < .25), tr.PrevShare < .5, tr.PrevShare < .75], ROLES[:3], ROLES[3])
GA, SH = 0.5, 0.5  # high output = 0.5+ goals and assists per 90; starter = 50%+ of league minutes
OUT = ["High output, starter", "High output, not a starter", "Lower output, starter", "Lower output, not a starter", "No data"]
tr["PrevOutput"] = np.select([tr.PrevGA90.isna() | tr.PrevShare.isna(), (tr.PrevGA90 >= GA) & (tr.PrevShare >= SH), tr.PrevGA90 >= GA,
                              tr.PrevShare >= SH], [OUT[4], OUT[0], OUT[1], OUT[2]], OUT[3])
m = tr.FeeType == "Paid"
tr["FeeBand"] = np.where(m, pd.cut(tr.transfer_fee, [0, 10e6, 30e6, 60e6, 100e6, 1e12], right=False,
                                   labels=["< €10m", "€10–30m", "€30–60m", "€60–100m", "≥ €100m"]).astype(str), tr.FeeType)

# Season 1 / season 2 share
el = tr.loc[tr.SuccessFlag.notna(), ["TransferKey", "player_id", "to_club_id", "FirstSeason"]]
j = el.merge(pa[["player_id", "club_id", "season", "MinutesShare"]].rename(columns={"club_id": "to_club_id"}),
             on=["player_id", "to_club_id"], how="left")
tr["S1"] = tr.TransferKey.map(j[j.season == j.FirstSeason].groupby("TransferKey").MinutesShare.sum())
tr["S2"] = tr.TransferKey.map(j[j.season == j.FirstSeason + 1].groupby("TransferKey").MinutesShare.sum())
elig = tr.SuccessFlag.notna()
tr["Season1Role"] = np.where(~elig, None, np.where(tr.S1 >= .5, "≥ 50%", np.where(tr.S1 >= .25, "25–50%", "< 25%")))
tr["Season2Starter"] = np.where(~elig, np.nan, (tr.S2 >= .5).astype(float))

# valuations before / after
val = rd("player_valuations", usecols=["player_id", "date", "market_value_in_eur"]).rename(columns={"market_value_in_eur": "Value"})
val["date"] = pd.to_datetime(val.date)
val = val[(val.date >= "2015-01-01") & (val.date <= CUTOFF)]
c = tr.loc[m, ["TransferKey", "player_id", "transfer_date"]].merge(val, on="player_id")
c["d"] = (c.date - c.transfer_date).dt.days
b = c[c.d.between(-565, -365)].sort_values("d").drop_duplicates("TransferKey", keep="last")
a = c[c.d.between(460, 730) & (c.transfer_date <= "2024-09-30")].sort_values("d").drop_duplicates("TransferKey", keep="last")
tr["ValueBefore"] = tr.TransferKey.map(b.set_index("TransferKey").Value)
tr["Value2Y"] = tr.TransferKey.map(a.set_index("TransferKey").Value)
ok = (tr.ValueBefore > 0) & (tr.market_value_in_eur > 0)
tr["ValueChange12M"] = np.where(ok, tr.market_value_in_eur / tr.ValueBefore, np.nan)
TREND = ["Falling", "Stable", "Rising", "Doubled or more", "No data"]
tr["ValueTrend"] = np.select([tr.ValueChange12M.isna(), tr.ValueChange12M <= .9, tr.ValueChange12M <= 1.25, tr.ValueChange12M <= 2],
                             [TREND[4], TREND[0], TREND[1], TREND[2]], TREND[3])
tr["Value2YPerFee"] = np.where(tr.Value2Y.notna() & (tr.transfer_fee > 0), tr.Value2Y / tr.transfer_fee, np.nan)

T = tr[tr.to_club_id.isin(TOP) & (tr.SeasonYear >= START)].copy()
T["S"] = T.SuccessFlag.astype(float)


def tab(d, col, order=None):
    g = d.groupby(col, dropna=False).agg(
        Deals=("TransferKey", "size"), Eligible=("S", "count"), SuccessRate=("S", "mean"),
        FeeToValue=("FeeToValueRatio", "median"), Season2Starter=("Season2Starter", "mean"),
        ValueKept=("Value2YPerFee", "median"), nValueKept=("Value2YPerFee", "count"),
        Spend=("transfer_fee", "sum"))
    paid_hit = d[(d.S == 1) & (d.FeeType == "Paid")].groupby(col).size()
    g["CostPerStarter_m"] = d[d.S.notna()].groupby(col).transfer_fee.sum() / paid_hit / 1e6
    g["Spend"] = (g.Spend / 1e6).round(0)
    if order:
        g = g.loc[[o for o in order if o in g.index]]
    return g.round(3).to_string()


E = T[T.S.notna()]
print(f"Top clubs {START}+: deals {len(T)}, eligible {len(E)}, success {E.S.mean():.1%}, median fee/value {T.FeeToValueRatio.median():.2f}")
print(f"cards: Total spend €{T.transfer_fee.sum() / 1e9:.2f}bn | Cost per starter €{E.transfer_fee.sum() / ((E.S == 1) & (E.FeeType == 'Paid')).sum() / 1e6:.1f}m | "
      f"Spend on non-starters {E[E.S == 0].transfer_fee.sum() / E.transfer_fee.sum():.1%} (€{E[E.S == 0].transfer_fee.sum() / 1e9:.2f}bn of €{E.transfer_fee.sum() / 1e9:.2f}bn) | "
      f"Value kept {T.Value2YPerFee.median():.2f} | 2nd-season starter rate {E.Season2Starter.mean():.1%} | median resale profit €{T.ResaleProfit.median() / 1e6:.2f}m")
P = T[T.FeeType == "Paid"]
for nm, d in [("ALL DEALS", T), ("PAID", P)]:
    print(f"\n######## {nm}")
    print("\n-- PrevSeasonRole"); print(tab(d, "PrevSeasonRole", ROLES))
    print("\n-- SourceLeague"); print(tab(d, "SourceLeague"))
    print("\n-- AgeGroup"); print(tab(d, "AgeGroup", ["≤ 20", "21–24", "25–28", "≥ 29"]))
    print("\n-- PrevOutput (Attack + Midfield)"); print(tab(d[d.position.isin(["Attack", "Midfield"])], "PrevOutput", OUT))
    print("\n-- PrevOutput (Attack only)"); print(tab(d[d.position.isin(["Attack"])], "PrevOutput", OUT))
    print("\n-- FeeBand"); print(tab(d, "FeeBand", ["< €10m", "€10–30m", "€30–60m", "€60–100m", "≥ €100m", "Free", "Undisclosed"]))
    print("\n-- ValueTrend"); print(tab(d, "ValueTrend", TREND))
    print("\n-- Season1Role"); print(tab(d, "Season1Role", ["< 25%", "25–50%", "≥ 50%"]))
print("\n-- window"); print(tab(T, "TransferWindow"))

# Player Finder: value 12 months ago
pv = val[val.date <= "2025-11-22"].sort_values("date").drop_duplicates("player_id", keep="last").set_index("player_id").Value
pl["ValueBefore"] = pl.player_id.map(pv)
pl["ValueChange12M"] = pl.market_value_in_eur / pl.ValueBefore
pl["MinShare"] = np.minimum(pl.Minutes / pl.ClubMinutes, 1)
S = pl[pl.Score.notna() & pl.market_value_in_eur.between(30e6, 100e6)].copy()
S["AtTop"] = S.current_club_id.isin(TOP)
print(f"\nPlayer Finder pool: {len(S)} players; value change 12M <= 1.25: {(S.ValueChange12M <= 1.25).sum()}; minutes share >= 75%: {(S.MinShare >= .75).sum()}")
f = S[(S.MinShare >= .75) & (S.ValueChange12M <= 1.25) & S.AgeNow.between(25, 28) & ~S.AtTop].sort_values("Score", ascending=False)
print(f[["name", "position", "AgeNow", "current_club_name", "market_value_in_eur", "ContractMonthsLeft", "Score", "MinShare", "ValueChange12M"]].head(15).round(2).to_string(index=False))
for nm in ["Angelo Stiller", "Micky van de Ven", "Christoph Baumgartner", "Adrien Truffert"]:
    r = pl[pl.name == nm].iloc[0]
    print(f"   {nm}: {r.current_club_name}, age {int(r.AgeNow)}, €{r.market_value_in_eur / 1e6:.0f}m, share {r.MinShare:.0%}, change {r.ValueChange12M:.2f}, contract {r.ContractMonthsLeft:.0f} mo, score {r.Score}")
