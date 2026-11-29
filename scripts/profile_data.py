"""Tuần 1 – Khảo sát chất lượng dữ liệu transfermarkt-datasets.

Cách chạy (từ thư mục project):
    python scripts/profile_data.py            # đọc CSV trong ./data/raw
    python scripts/profile_data.py <thư_mục>  # hoặc chỉ định thư mục khác

Kết quả ghi vào ./output/week1/:
    data_quality_report.md   – báo cáo tổng hợp, dán thẳng vào slide/báo cáo
    *.csv                    – bảng chi tiết để vẽ biểu đồ nếu cần
"""

import sys
from pathlib import Path

import pandas as pd

# Console Windows mặc định cp1252 → in tiếng Việt bị lỗi
sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
RAW = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data" / "raw"
OUT = ROOT / "output" / "week1"
OUT.mkdir(parents=True, exist_ok=True)

TABLES = [
    "transfers", "player_valuations", "players", "clubs",
    "competitions", "appearances", "club_games", "games",
]
# Cột cần đo tỷ lệ trống (theo PLAN.md + các cột khóa)
KEY_COLUMNS = {
    "transfers": ["player_id", "transfer_date", "transfer_season", "from_club_id",
                  "to_club_id", "transfer_fee", "market_value_in_eur"],
    "player_valuations": ["player_id", "date", "market_value_in_eur", "current_club_id",
                          "player_club_domestic_competition_id"],
    "players": ["player_id", "date_of_birth", "position", "sub_position",
                "contract_expiration_date", "market_value_in_eur", "current_club_id"],
    "clubs": ["club_id", "name", "domestic_competition_id"],
    "competitions": ["competition_id", "name", "type", "country_name"],
    "appearances": ["player_id", "game_id", "player_club_id", "date", "minutes_played",
                    "goals", "assists"],
    "club_games": ["game_id", "club_id", "own_goals", "opponent_goals", "own_position", "is_win"],
    "games": ["game_id", "season", "competition_id", "date"],
}
TOP5 = {"GB1", "ES1", "IT1", "L1", "FR1"}

report: list[str] = ["# Báo cáo chất lượng dữ liệu – Tuần 1", ""]


def md_table(df: pd.DataFrame) -> str:
    """DataFrame → bảng markdown (không cần thư viện tabulate)."""
    cols = [str(c) for c in df.columns]
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for row in df.itertuples(index=False):
        lines.append("| " + " | ".join("" if pd.isna(v) else str(v) for v in row) + " |")
    return "\n".join(lines)


def section(title: str, body: str) -> None:
    report.extend([f"## {title}", "", body, ""])
    print(f"\n== {title} ==\n{body}")


# ---------------------------------------------------------------- 1. Nạp bảng
dfs: dict[str, pd.DataFrame] = {}
for t in TABLES:
    path = RAW / f"{t}.csv"
    if not path.exists():
        path_gz = RAW / f"{t}.csv.gz"
        path = path_gz if path_gz.exists() else path
    if path.exists():
        dfs[t] = pd.read_csv(path, low_memory=False)
    else:
        print(f"[!] Thiếu file {t}.csv trong {RAW}")

if not dfs:
    sys.exit(f"Không tìm thấy CSV nào trong {RAW}. Giải nén dataset vào đó rồi chạy lại.")

# ---------------------------------------------------------------- 2. Kích thước
size = pd.DataFrame(
    [(t, len(d), d.shape[1], round(d.memory_usage(deep=True).sum() / 1e6, 1)) for t, d in dfs.items()],
    columns=["Bảng", "Số dòng", "Số cột", "RAM (MB)"],
)
size.to_csv(OUT / "table_sizes.csv", index=False)
section("1. Kích thước các bảng", md_table(size))

# ---------------------------------------------------------------- 3. Tỷ lệ trống
rows = []
for t, cols in KEY_COLUMNS.items():
    if t not in dfs:
        continue
    d = dfs[t]
    for c in cols:
        if c in d.columns:
            rows.append((t, c, int(d[c].isna().sum()), round(d[c].isna().mean() * 100, 2)))
        else:
            rows.append((t, c, None, "KHÔNG CÓ CỘT"))
nulls = pd.DataFrame(rows, columns=["Bảng", "Cột", "Số ô trống", "% trống"])
nulls.to_csv(OUT / "null_rates.csv", index=False)
section("2. Tỷ lệ ô trống ở các cột quan trọng", md_table(nulls))

# ---------------------------------------------------------------- 4. transfers
if "transfers" in dfs:
    tr = dfs["transfers"].copy()
    tr["transfer_date"] = pd.to_datetime(tr["transfer_date"], errors="coerce")
    tr["FeeType"] = pd.Series("Có phí", index=tr.index)
    tr.loc[tr["transfer_fee"] == 0, "FeeType"] = "Tự do (phí = 0)"
    tr.loc[tr["transfer_fee"].isna(), "FeeType"] = "Không công bố (trống)"

    fee = tr["FeeType"].value_counts().rename_axis("FeeType").reset_index(name="Số thương vụ")
    fee["%"] = (fee["Số thương vụ"] / len(tr) * 100).round(1)
    section("3. Phân loại phí chuyển nhượng (FeeType)", md_table(fee))

    by_season = (tr.pivot_table(index="transfer_season", columns="FeeType", values="player_id",
                                aggfunc="count", fill_value=0).sort_index())
    by_season.to_csv(OUT / "transfers_by_season_feetype.csv")
    section("4. Số thương vụ theo mùa × loại phí",
            md_table(by_season.reset_index()))

    paid = tr[tr["transfer_fee"] > 0]
    desc = paid["transfer_fee"].describe(percentiles=[.5, .9, .99]).round(0)
    q1, q3 = paid["transfer_fee"].quantile([.25, .75])
    iqr_cut = q3 + 3 * (q3 - q1)
    p99 = paid["transfer_fee"].quantile(.99)
    section("5. Phân phối phí (chỉ thương vụ có phí)",
            md_table(desc.rename_axis("Thống kê").reset_index(name="EUR"))
            + f"\n\n- Q3 + 3×IQR = {iqr_cut:,.0f} € → {int((paid['transfer_fee'] > iqr_cut).sum())} thương vụ "
              "(quá nhiều vì phí lệch phải mạnh, không nên dùng)."
            + f"\n- **P99 = {p99:,.0f} €** → {int((paid['transfer_fee'] >= p99).sum())} thương vụ "
              "→ ngưỡng OutlierFlag đề xuất.")

    mv_missing = paid["market_value_in_eur"].isna().mean() * 100
    section("6. Thương vụ có phí nhưng thiếu market value lúc chuyển",
            f"{mv_missing:.1f}% → các dòng này không tính được FeeToValueRatio.")

    # CLB không có trong bảng clubs (CLB ngoài các giải được theo dõi)
    if "clubs" in dfs:
        known = set(dfs["clubs"]["club_id"])
        orphan_from = (~tr["from_club_id"].isin(known)).mean() * 100
        orphan_to = (~tr["to_club_id"].isin(known)).mean() * 100
        section("7. club_id trong transfers không có trong bảng clubs",
                f"- from_club_id: {orphan_from:.1f}%\n- to_club_id: {orphan_to:.1f}%\n\n"
                "Đây là CLB ngoài các giải được theo dõi (hoặc 'Retired', 'Without Club'). "
                "Dim_Club cần thêm dòng 'Khác/Ngoài phạm vi' hoặc tạo Dim_Club từ chính transfers.")

        # Giải của CLB mua / CLB bán
        club_league = dfs["clubs"].set_index("club_id")["domestic_competition_id"]
        tr["to_league"] = tr["to_club_id"].map(club_league).fillna("Ngoài phạm vi")
        tr["from_league"] = tr["from_club_id"].map(club_league).fillna("Ngoài phạm vi")
        league = pd.DataFrame({
            "Mua vào (số thương vụ)": tr["to_league"].value_counts(),
            "Bán ra (số thương vụ)": tr["from_league"].value_counts(),
            "Bán ra có phí": tr[tr["transfer_fee"] > 0]["from_league"].value_counts(),
        }).fillna(0).astype(int).sort_values("Mua vào (số thương vụ)", ascending=False)
        league["Top 5"] = league.index.isin(TOP5)
        league.to_csv(OUT / "transfers_by_league.csv")
        section("8. Thương vụ theo giải (để chốt phạm vi giải)",
                md_table(league.reset_index(names="competition_id"))
                + "\n\nGiải xuất khẩu = giải không thuộc Top 5 có nhiều 'Bán ra có phí' "
                  "(cần ≥ 30 thương vụ mỗi nhóm so sánh).")

    # Kỳ chuyển nhượng
    m = tr["transfer_date"].dt.month
    tr["TransferWindow"] = "Khác"
    tr.loc[m.between(6, 9), "TransferWindow"] = "Hè"
    tr.loc[m.isin([12, 1, 2]), "TransferWindow"] = "Đông"
    win = tr["TransferWindow"].value_counts().rename_axis("Kỳ").reset_index(name="Số thương vụ")
    section("9. Phân bố theo kỳ chuyển nhượng (Hè 6–9, Đông 12–2)", md_table(win))

# ---------------------------------------------------------------- 5. Bảng khác
if "player_valuations" in dfs:
    pv = dfs["player_valuations"]
    d = pd.to_datetime(pv["date"], errors="coerce")
    section("10. player_valuations",
            f"- Khoảng thời gian: {d.min():%Y-%m-%d} → {d.max():%Y-%m-%d}\n"
            f"- Số cầu thủ: {pv['player_id'].nunique():,}\n"
            f"- Trung bình {len(pv) / pv['player_id'].nunique():.1f} lần định giá / cầu thủ")

if "players" in dfs:
    pl = dfs["players"]
    pos = pl["position"].value_counts(dropna=False).rename_axis("position").reset_index(name="Số cầu thủ")
    section("11. Vị trí cầu thủ (để chuẩn hóa 4 nhóm)", md_table(pos))

if "appearances" in dfs:
    ap = dfs["appearances"]
    d = pd.to_datetime(ap["date"], errors="coerce")
    section("12. appearances",
            f"- Khoảng thời gian: {d.min():%Y-%m-%d} → {d.max():%Y-%m-%d}\n"
            f"- Số trận × cầu thủ: {len(ap):,}; số cầu thủ: {ap['player_id'].nunique():,}")

if "games" in dfs:
    g = dfs["games"]
    cov = g.groupby("season")["game_id"].count().rename("Số trận").reset_index()
    section("13. Số trận theo mùa (games)", md_table(cov))

(OUT / "data_quality_report.md").write_text("\n".join(report), encoding="utf-8")
print(f"\n✔ Đã ghi báo cáo: {OUT / 'data_quality_report.md'}")
