# Tuần 3 – Các bảng Fact còn lại, Dim và mô hình

**Mục tiêu:** cuối tuần có mô hình constellation chạy được: 4 Fact, 5 Dim, đủ quan hệ. Đây là mốc then chốt, vì DAX và dashboard từ tuần 4 đều dựa vào mô hình này.

**Cách làm tuần này: thao tác bằng giao diện, không dán code.** Mỗi thao tác hiện thành một dòng trong Applied Steps, nên tự tay làm thì tự giải thích được khi thầy hỏi. Chỉ có vài công thức một dòng trong **Add Column → Custom Column**, mỗi công thức đều có giải thích. Lý do của từng bước nằm trong [docs/defense_etl.md](docs/defense_etl.md).

| Ngày | Việc | Kết quả |
|---|---|---|
| 1 | Dọn file | Tắt auto date/time, bỏ load bảng gốc ✅ (đã làm) |
| 2 | `Fact_ClubSeason`, `Fact_Appearances` | Thành tích CLB theo mùa, phút thi đấu cầu thủ theo mùa |
| 3 | `Fact_Valuations`, cột lãi bán lại và thương vụ thành công | Hoàn thiện 4 bảng Fact |
| 4 | 5 bảng Dim | `Dim_Date`, `Dim_Season` (bằng DAX), `Dim_Club`, `Dim_Player`, `Dim_Competition` |
| 5 | Model view | Nối quan hệ, đối chiếu số, chụp sơ đồ |

**Điều kiện trước:** đã làm xong [WEEK2.md](WEEK2.md) bản giao diện, tức là có `Transfers_Clean` khớp số đối chiếu.

## Thao tác dùng nhiều lần (đọc một lần cho quen)

| Thao tác | Cách làm |
|---|---|
| **Reference** | Chuột phải một query → **Reference**. Tạo query mới bắt đầu từ kết quả của query cũ, query cũ không bị đổi. Chuột phải query mới → **Rename** |
| **Choose Columns** | Home → **Choose Columns** → tick các cột cần giữ |
| **Merge** (nối bảng) | Home → **Merge Queries**. Bấm cột khóa ở bảng trên, chọn bảng dưới, bấm cột khóa tương ứng. Nhiều cột khóa thì giữ **Ctrl** và bấm **cùng thứ tự** ở cả hai bảng. Chọn **Join Kind** |
| **Expand** (lấy cột từ bảng vừa nối) | Bấm biểu tượng ↔ ở tiêu đề cột mới, tick cột cần lấy, **bỏ tick** "Use original column name as prefix" |
| **Group By** (gộp) | Home → **Group By** → **Advanced**. Thêm cột nhóm bằng *Add grouping*, thêm phép tính bằng *Add aggregation* |
| **Custom Column** | Add Column → **Custom Column**, đặt tên, gõ công thức. Sau đó bấm biểu tượng kiểu dữ liệu ở tiêu đề cột để đặt kiểu |
| **Tắt load** | Chuột phải query → bỏ tick **Enable load**. Dùng cho query trung gian, không cần đưa vào model |

---

## Ngày 1 – Dọn file (khoảng 10 phút)

1. **File → Options and settings → Options → (CURRENT FILE) Data Load**:
   - Bỏ tick **Auto date/time**.
   - Bỏ tick **Autodetect new relationships after data is loaded**.
2. Trong Power Query, **tắt load** các query: `transfers`, `players`, `player_valuations`, `games`, `competitions`, `clubs`, `club_games`, `appearances`, `Ref_League`, `ClubSeasonLeague`. Có cảnh báo thì bấm **Continue**.
3. **Close & Apply**, rồi Ctrl+S. Panel Data chỉ còn `Fact_Transfers`.

---

## Ngày 2 – `Fact_ClubSeason` và `Fact_Appearances`

### `Fact_ClubSeason`: mỗi CLB, mỗi mùa giải VĐQG một dòng

1. **Reference** `club_games` → đổi tên `Fact_ClubSeason`.
2. **Choose Columns**: `game_id`, `club_id`, `own_goals`, `opponent_goals`, `is_win`.
3. **Merge** với `games` theo `game_id`, Join Kind **Inner**. **Expand** lấy `season`, `competition_id`, `competition_type`.
4. Lọc `competition_type` chỉ giữ **domestic_league**, rồi xóa cột `competition_type` (chuột phải → Remove).
5. Add Column → **Conditional Column**, tên `IsDraw`: *If* `own_goals` *equals* → bấm biểu tượng ABC123 ở ô Value, chọn **Select a column** → `opponent_goals` → *Then* `1` → *Else* `0`. Đặt kiểu Whole Number.
6. **Group By** (Advanced), nhóm theo `club_id`, `season`, `competition_id`:

   | Tên cột mới | Operation | Column |
   |---|---|---|
   | Matches | Count Rows | |
   | Wins | Sum | is_win |
   | Draws | Sum | IsDraw |
   | GoalsFor | Sum | own_goals |
   | GoalsAgainst | Sum | opponent_goals |

7. Ba **Custom Column**, đều đặt kiểu Whole Number:
   - `Points` = `[Wins] * 3 + [Draws]`
   - `Losses` = `[Matches] - [Wins] - [Draws]`
   - `GoalDiff` = `[GoalsFor] - [GoalsAgainst]`

**Kiểm tra:** 3.906 dòng. Lọc `club_id = 281` (Man City), `season = 2023`: 38 trận, 28 thắng, 7 hòa, 96 bàn thắng, 34 bàn thua, **91 điểm**.

Thứ hạng CLB sẽ tính bằng DAX ở tuần 4 (xếp theo điểm trong cùng giải, cùng mùa), nên không cần làm ở đây.

### `Fact_Appearances`: mỗi cầu thủ, mỗi CLB, mỗi mùa một dòng

1. **Reference** `appearances` → đổi tên `Fact_Appearances`.
2. **Choose Columns**: `game_id`, `player_id`, `player_club_id`, `minutes_played`, `goals`, `assists`, `yellow_cards`, `red_cards`.
3. **Merge** với `games` theo `game_id`, **Inner**. **Expand** lấy `season`, `competition_type`. Lọc **domestic_league**, xóa `competition_type`.
4. **Group By** (Advanced), nhóm theo `player_id`, `player_club_id`, `season`:

   | Tên cột mới | Operation | Column |
   |---|---|---|
   | Apps | Count Rows | |
   | Minutes | Sum | minutes_played |
   | Goals | Sum | goals |
   | Assists | Sum | assists |
   | YellowCards | Sum | yellow_cards |
   | RedCards | Sum | red_cards |

5. Đổi tên cột `player_club_id` thành `club_id` (nhấp đúp tiêu đề).
6. **Merge** với `Fact_ClubSeason` theo `club_id` + `season` (giữ Ctrl, bấm đúng thứ tự ở cả hai bảng), **Left Outer**. **Expand** lấy `competition_id`, `Matches`. Đổi tên `Matches` thành `ClubMatches`.
7. **Custom Column** `MinutesShare` = `[Minutes] / ([ClubMatches] * 90)`, kiểu Decimal Number.

**Kiểm tra:** 96.093 dòng, tổng `Minutes` 109.784.853, tổng `Goals` 147.796, `MinutesShare` không có giá trị nào lớn hơn 1.

Bước Merge ở mục 3 nối 1,9 triệu dòng nên mất 1–2 phút. Đó là bình thường.

---

## Ngày 3 – `Fact_Valuations`, lãi bán lại, thương vụ thành công

### `Fact_Valuations`: lịch sử định giá

1. **Reference** `player_valuations` → đổi tên `Fact_Valuations`.
2. Đổi kiểu cột `date` sang **Date**.
3. Lọc `date`: Date Filters → **Between** 01/01/2015 và 22/11/2026.
4. **Merge** với `players` theo `player_id`, **Left Outer**. **Expand** lấy `date_of_birth`, đổi kiểu sang **Date**.
5. **Custom Column** `Age` = `Number.RoundDown(Duration.Days([date] - [date_of_birth]) / 365.25)`, kiểu Whole Number.
   Giải thích: số ngày từ lúc sinh đến ngày định giá, chia 365,25 ra số năm, làm tròn xuống.
6. Xóa cột `date_of_birth`, `current_club_name`. Đổi tên `market_value_in_eur` → `MarketValue`, `current_club_id` → `club_id`, `player_club_domestic_competition_id` → `competition_id`.

**Kiểm tra:** 524.251 dòng, `Age` trống 266.

### Chuẩn bị

**Tắt load** `Transfers_Clean`. Bảng `Fact_Transfers` mới tạo ở cuối ngày 3, bằng cách lấy `Transfers_Clean` rồi gắn thêm cột lãi bán lại và thành công.

### `Resale_Candidates`: các lần CLB mua bán lại cầu thủ

1. **Reference** `Transfers_Clean` → đổi tên `Resale_Candidates`.
2. Lọc `FeeType` chỉ giữ **Paid** (chỉ tính lãi cho thương vụ mua có phí).
3. **Choose Columns**: `TransferKey`, `player_id`, `to_club_id`, `transfer_date`, `transfer_fee`.
4. **Merge** với `Transfers_Clean`. Bảng trên chọn `player_id` rồi `to_club_id`; bảng dưới chọn `player_id` rồi **`from_club_id`**. Join Kind **Inner**.
   Ý nghĩa: tìm những lần cầu thủ này **rời khỏi** CLB đã mua anh ta.
5. **Expand** lấy `transfer_date`, `transfer_fee`, `IsLoanLike`. Đổi tên thành `SaleDate`, `SaleFee`, `SaleIsLoan`.
6. Lọc `SaleIsLoan` chỉ giữ **FALSE** (cho mượn đi không phải là bán).
7. **Custom Column** `DaysHeld` = `Duration.Days([SaleDate] - [transfer_date])`, kiểu Whole Number. Lọc `DaysHeld` **> 0** (chỉ lấy lần rời đi *sau* khi mua).
8. **Tắt load**.

**Kiểm tra:** 9.399 dòng.

### `Transfer_Resale`: lần bán đầu tiên sau khi mua

1. **Reference** `Resale_Candidates` → đổi tên `Transfer_Resale`.
2. **Group By** (Basic) theo `TransferKey`: tên `ResaleDays`, Operation **Min**, cột `DaysHeld`. Còn 8.998 dòng.
3. **Merge** với `Resale_Candidates`: bảng trên `TransferKey` rồi `ResaleDays`; bảng dưới `TransferKey` rồi `DaysHeld`. Join Kind **Inner**. **Expand** lấy `SaleDate`, `SaleFee`, `transfer_fee`.
   Ý nghĩa: Group By chỉ cho biết lần bán đầu tiên là sau bao nhiêu ngày. Merge lại để lấy ngày bán và phí bán của đúng lần đó.
4. Đổi tên `SaleDate` → `ResaleDate`, `SaleFee` → `ResaleFee`.
5. **Custom Column** `ResaleProfit`, kiểu Decimal Number:
   ```
   if [ResaleFee] <> null and [ResaleFee] > 0 then [ResaleFee] - [transfer_fee] else null
   ```
   Chỉ tính lãi khi phí bán có công bố, đúng từ điển chỉ số.
6. Xóa cột `transfer_fee` (bảng chính đã có). **Tắt load**.

**Kiểm tra:** 8.998 dòng; `ResaleProfit` có giá trị 5.109; lãi > 0: 3.180.

### `Transfer_Success`: cầu thủ có được đá chính 2 mùa đầu không

1. **Reference** `Transfers_Clean` → đổi tên `Transfer_Success`.
2. Lọc `BuyerTier` bỏ tick **Other** (cần số trận của CLB mua, nên chỉ xét CLB thuộc 14 giải). Lọc `IsLoanLike` chỉ giữ **FALSE**.
3. **Custom Column** `FirstSeason`, kiểu Whole Number:
   ```
   if Date.Month([transfer_date]) >= 10 then Date.Year([transfer_date]) + 1 else Date.Year([transfer_date])
   ```
   Mùa trọn vẹn đầu tiên: mua từ tháng 10 trở đi (giữa mùa hoặc kỳ đông) thì tính từ mùa sau.
4. Lọc `FirstSeason` **≤ 2024** (cần đủ 2 mùa 2024/25 và 2025/26).
5. **Choose Columns**: `TransferKey`, `player_id`, `to_club_id`, `FirstSeason`.
6. **Merge** với `Fact_Appearances`: bảng trên `player_id` rồi `to_club_id`; bảng dưới `player_id` rồi `club_id`. Join Kind **Left Outer**. **Expand** lấy `season`, `MinutesShare`.
7. **Custom Column** `ShareInWindow`, kiểu Decimal Number:
   ```
   if [season] <> null and [season] >= [FirstSeason] and [season] <= [FirstSeason] + 1 then [MinutesShare] else 0
   ```
   Chỉ giữ tỷ lệ phút của 2 mùa đầu; mùa khác hoặc không ra sân thì tính 0.
8. **Group By** (Advanced) theo `TransferKey` và `FirstSeason`: tên `ShareSum`, Operation **Sum**, cột `ShareInWindow`.
9. **Custom Column** `MinutesShare2Y` = `[ShareSum] / 2` (Decimal Number).
   **Custom Column** `SuccessFlag` = `[MinutesShare2Y] >= 0.5` (kiểu True/False).
10. Xóa `ShareSum`, rồi **tắt load**.

**Kiểm tra:** 16.017 dòng; `SuccessFlag = TRUE` 3.597 dòng (22,5%).

### `Fact_Transfers` mới

1. **Reference** `Transfers_Clean` → đổi tên **`Fact_Transfers`**. Query này **giữ** load.
2. **Merge** với `Transfer_Resale` theo `TransferKey`, **Left Outer**. **Expand** lấy `ResaleDays`, `ResaleDate`, `ResaleFee`, `ResaleProfit`.
3. **Merge** với `Transfer_Success` theo `TransferKey`, **Left Outer**. **Expand** lấy `FirstSeason`, `MinutesShare2Y`, `SuccessFlag`.
4. Đổi kiểu `transfer_date` và `ResaleDate` sang **Date**.
5. **Close & Apply**, rồi Ctrl+S.

**Kiểm tra:** vẫn đúng 142.115 dòng; `SuccessFlag` có giá trị 16.017 (TRUE 3.597); `ResaleProfit` có giá trị 5.109.

Lần load này lâu hơn các ngày trước (`Transfers_Clean` được tính lại cho mỗi bảng dùng nó), có thể vài phút.

---

## Ngày 4 – Các bảng Dim

### `Dim_Date` và `Dim_Season`: tạo bằng DAX

Ở Report view → **Modeling → New table**, dán từng công thức:

```dax
Dim_Date =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2014, 1, 1 ), DATE ( 2026, 12, 31 ) ),
    "Year", YEAR ( [Date] ),
    "Quarter", "Q" & QUARTER ( [Date] ),
    "Month", MONTH ( [Date] ),
    "MonthName", FORMAT ( [Date], "MMM" ),
    "YearMonth", FORMAT ( [Date], "YYYY-MM" )
)
```

```dax
Dim_Season =
SELECTCOLUMNS (
    GENERATESERIES ( 2012, 2025, 1 ),
    "SeasonYear", [Value],
    "SeasonLabel", [Value] & "/" & RIGHT ( [Value] + 1, 2 ),
    "InTransferScope", [Value] >= 2015
)
```

Sau đó:
- `Dim_Date`: **Table tools → Mark as date table** → cột `Date`. Chọn cột `MonthName` → **Sort by column → Month**.
- `Dim_Season`: chọn cột `SeasonLabel` → **Sort by column → SeasonYear**.

### `Dim_Club`

Bảng `clubs` chỉ có 796 CLB, còn chuyển nhượng liên quan hơn 17 nghìn CLB. Vì vậy lấy danh sách CLB từ cả hai phía của `transfers`.

1. **Reference** `transfers` → đổi tên `Club_From`. **Choose Columns** `from_club_id`, `from_club_name`, đổi tên thành `club_id`, `ClubName`. **Tắt load**.
2. Làm tương tự `Club_To` với `to_club_id`, `to_club_name`. **Tắt load**.
3. Chọn `Club_From` → Home → **Append Queries → Append Queries as New** → bảng thứ hai `Club_To`. Đổi tên query mới thành `Dim_Club`.
4. Chọn cột `club_id` → Home → **Remove Rows → Remove Duplicates**.
5. **Merge** với `clubs` theo `club_id`, **Left Outer**. **Expand** lấy `domestic_competition_id`, đổi tên thành `CurrentLeague`.

**Kiểm tra:** 17.553 dòng.

### `Dim_Player`

1. **Reference** `players` → đổi tên `Dim_Player`.
2. **Choose Columns**: `player_id`, `name`, `date_of_birth`, `position`, `sub_position`, `foot`, `height_in_cm`, `country_of_citizenship`, `contract_expiration_date`, `market_value_in_eur`, `highest_market_value_in_eur`, `current_club_name`, `image_url`.
3. Đổi tên `name` → `PlayerName`, `market_value_in_eur` → `CurrentMarketValue`, `highest_market_value_in_eur` → `HighestMarketValue`.
4. Chọn cột `position` → Transform → **Replace Values**: `Missing` → `Unknown`.
5. Đổi kiểu `date_of_birth` và `contract_expiration_date` sang **Date**.
6. Hai **Custom Column**, kiểu Whole Number. Ngày mốc là ngày tải dữ liệu, 22/11/2026:
   - `Age` = `Number.RoundDown(Duration.Days(#date(2026, 11, 22) - [date_of_birth]) / 365.25)`
   - `ContractMonthsLeft` = `(Date.Year([contract_expiration_date]) - 2026) * 12 + Date.Month([contract_expiration_date]) - 11`

     Số tháng còn lại của hợp đồng, dùng cho điểm cộng "hợp đồng dưới 18 tháng" ở trang 7. Cầu thủ không có hạn hợp đồng sẽ tự ra trống.

**Kiểm tra:** 50.149 dòng; `ContractMonthsLeft` từ 0 đến 17: 9.234 cầu thủ.

### `Dim_Competition`

1. **Reference** `competitions` → đổi tên `Dim_Competition`.
2. Lọc `type` chỉ giữ **domestic_league**.
3. **Choose Columns**: `competition_id`, `name`, `country_name`.
4. **Merge** với `Ref_League` theo `competition_id`, **Left Outer**. **Expand** lấy `LeagueName`, `LeagueTier`.
5. Chọn cột `LeagueTier` → **Replace Values**: Value To Find gõ `null`, Replace With gõ `Other`.
6. **Custom Column** `League` = `if [LeagueName] = null then Text.Proper([name]) & " (" & [country_name] & ")" else [LeagueName]`. Giải ngoài 14 giải chưa có tên đẹp, nên lấy tên gốc, viết hoa chữ cái đầu và **thêm tên nước**. Lý do thêm tên nước: có giải trùng tên (Bundesliga Đức – Áo, Superliga Đan Mạch – Romania); nếu trùng, biểu đồ theo `League` sẽ gộp hai giải làm một cột (sửa ngày 2026-11-29, cùng lúc đổi RU1/UKR1 trong Ref_League thành Russian/Ukrainian Premier Liga).
7. Xóa `name`, `LeagueName`. Đổi tên `country_name` → `Country`.

**Kiểm tra:** 31 dòng.

**Close & Apply**, rồi Ctrl+S.

---

## Ngày 5 – Nối quan hệ và hoàn thiện

### Quan hệ (Model view: kéo cột ở bảng Fact thả vào cột ở bảng Dim)

Tất cả là **many-to-one (\*:1)**, Cross filter **Single**.

| Fact | Cột | Dim | Trạng thái |
|---|---|---|---|
| Fact_Transfers | to_club_id | Dim_Club[club_id] | **Active** (CLB mua) |
| Fact_Transfers | from_club_id | Dim_Club[club_id] | **Inactive** (CLB bán) |
| Fact_Transfers | BuyerLeague | Dim_Competition[competition_id] | **Active** (giải mua) |
| Fact_Transfers | SellerLeague | Dim_Competition[competition_id] | **Inactive** (giải bán) |
| Fact_Transfers | player_id | Dim_Player[player_id] | Active |
| Fact_Transfers | transfer_date | Dim_Date[Date] | Active |
| Fact_Transfers | SeasonYear | Dim_Season[SeasonYear] | Active |
| Fact_Appearances | player_id, club_id, season, competition_id | Dim_Player, Dim_Club, Dim_Season, Dim_Competition | Active |
| Fact_ClubSeason | club_id, season, competition_id | Dim_Club, Dim_Season, Dim_Competition | Active |
| Fact_Valuations | player_id, date | Dim_Player, Dim_Date | Active |

- Khi kéo quan hệ thứ hai giữa cùng hai bảng, Power BI tự đặt là inactive (nét đứt). Đúng như mong muốn.
- Không nối `Fact_Valuations[club_id]`: đây là CLB tại thời điểm định giá, nhiều CLB không có trong `Dim_Club`.

### Hoàn thiện

1. **Home → Enter data** → đặt tên `_Measures` → Load. Bảng này để chứa các measure ở tuần 4.
2. Ẩn cột khóa ở các bảng Fact (chuột phải → Hide in report view): `player_id`, `club_id`, `to_club_id`, `from_club_id`, `competition_id`, `BuyerLeague`, `SellerLeague`, `season`, `SeasonYear`, `date`, `transfer_date`, `TransferKey`.
3. Sắp xếp sơ đồ: Fact ở giữa, Dim xung quanh. **Chụp ảnh Model view** cho slide "Mô hình constellation".
4. Ctrl+S rồi nhắn mình kiểm tra.

### Checklist cuối tuần 3

- [ ] Auto date/time tắt, bảng gốc và bảng trung gian không load vào model.
- [ ] 4 Fact + 5 Dim khớp số kiểm tra.
- [ ] Quan hệ đủ, có 2 quan hệ inactive.
- [ ] Bảng `_Measures`, đã ẩn cột khóa.
- [ ] Ảnh sơ đồ mô hình.
