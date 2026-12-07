# Tuần 7 – Bối cảnh, bài toán và khuyến nghị

**Tên đề tài** (chốt 2026-12-05): *Chi tiêu tối ưu trong chuyển nhượng cầu thủ cho các câu lạc bộ top*
- **Câu mở bài:** *Tiền có mua được chiến thắng?*
- **Phạm vi:** thị trường chuyển nhượng **mùa 2020/21–2025/26**.
- **Người dùng:** giám đốc thể thao của một **CLB lớn ở giải Top 5**.
- **Ngân sách:** không đặt trước. Mức €100tr đã bỏ vì là giả định tự đặt.

Số liệu tính bằng [scripts/week7_top_clubs.py](scripts/week7_top_clubs.py), mục T0–T18.
- Số của các khuyến nghị cũ đã đối chiếu bằng DAX ngày 2026-11-29 và **khớp 100%**.
- Các khuyến nghị mới (T8–T18) đã lên dashboard ngày 2026-12-05 (trang 4, 5, 6). Số trên trang 7 là số dashboard hiển thị, xem mục "Đối chiếu" ở cuối.

## Bối cảnh và bài toán (slide 1–4)

**Slide 1 – Bối cảnh** (trang 1).
- Chuyển nhượng là khoản chi lớn nhất và rủi ro nhất của một CLB. Trong 6 mùa, thị trường tiêu **€50,7 tỷ**; riêng 20 CLB top chiếm **26%, tức €13,2 tỷ**.
- Quy định tài chính của UEFA giới hạn chi phí đội hình ở 70% doanh thu, nên không thể giải quyết mọi thứ bằng tiền. Con số 70% là kiến thức ngoài dữ liệu, cần tra lại nguồn trước khi đưa lên slide.

**Slide 2 – Nghịch lý: chi nhiều chưa chắc thắng nhiều.**
- **Chelsea** chi **€2,07 tỷ**, nhiều nhất trong dữ liệu, nhưng chỉ đứng thứ 5 Premier League về tổng điểm 6 mùa. Liverpool chi bằng một nửa (€1,0 tỷ) mà hơn Chelsea 85 điểm.
- **Man Utd** chi ròng €862tr, gấp 4,5 lần Real Madrid (€190tr), nhưng ít hơn 133 điểm (trang 3).
- 20 CLB top đã chi **€9,56 tỷ** cho các thương vụ đánh giá được. Trong đó **€4,91 tỷ (51%) trả cho cầu thủ không thành trụ cột** (trang 5, thẻ thứ 2).
- Câu chốt: *"Chi bao nhiêu không quyết định thắng thua. Chi thế nào mới quyết định."*

**Slide 3 – Bài toán.**

> Từ khoảng 92 nghìn thương vụ 2020–2025, tìm cách chi tiền chuyển nhượng tối ưu cho CLB top: chọn ai, mua ở đâu và khi nào, trả bao nhiêu, đo hiệu quả thế nào.

- **Thành công** nghĩa là tân binh đá ≥ 50% số phút VĐQG trong 2 mùa đầu, tức thành trụ cột.
- **Chỉ số:**
  - Success Rate: mua trúng không;
  - Fee to Value: trả đắt hay rẻ so với định giá;
  - Points per €m: tiền có ra điểm không.

**Slide 4 – 3 câu hỏi và 9 khuyến nghị.**

| Câu hỏi | Trang | Khuyến nghị |
|---|---|---|
| 1. Chọn cầu thủ nào? | 4 (và 2) | A1 đang đá chính. A2 đã quen giải. A3 25–28 tuổi. A4 bàn thắng phải đi kèm số phút |
| 2. Chi tiền thế nào? | 5 | B5 tiền lớn mua sự chắc chắn. B6 trả theo tuổi. B7 không trả thêm cho "cơn sốt". B8 cắt lỗ sau mùa đầu |
| 3. Hè này mua ai? | 6 | C9 danh sách áp các quy tắc trên |

- Trang 1 (Market Overview) dùng làm bối cảnh. Trang 3 (điểm/€tr) dùng cho nghịch lý ở slide 2 và làm chỉ số theo dõi.
- Khoảng giá €30–100tr ở trang 6 **là kết quả của trang 5**, tức mức giá mua trúng nhiều nhất, chứ không phải ngân sách đặt trước.

**Câu kết** (số từ script, mục T12):
- Thương vụ thỏa cả 3 điều kiện (đang đá chính, 21–28 tuổi, mua kỳ hè) thành trụ cột **45,6%**. Các thương vụ còn lại chỉ 17,6%, tức kém 2,6 lần.
- Câu nói: *"Chi tiêu tối ưu là chi đúng người, đúng nơi, đúng lúc, đúng giá."*

**Phạm vi:** 6 mùa gần nhất, 2020/21–2025/26, khoảng 92 nghìn thương vụ. Dữ liệu 2015–2019 vẫn giữ trong model, nhưng báo cáo lọc từ 2020 vì thị trường trước đó đã quá khác.

**Định nghĩa "CLB top":** ở mỗi giải Top 5, lấy 4 CLB có nhiều điểm VĐQG nhất 2020–2025, tức 4 suất Champions League. Tổng cộng 20 CLB:

| Giải | CLB |
|---|---|
| Premier League | Man City, Arsenal, Liverpool, Man Utd |
| LaLiga | Real Madrid, Barcelona, Atlético, Villarreal |
| Serie A | Inter, Napoli, AC Milan, Juventus |
| Bundesliga | Bayern Munich, Dortmund, Leverkusen, Leipzig |
| Ligue 1 | PSG, Monaco, Lille, Marseille |

## 9 khuyến nghị (trang 7)

Giả thuyết lấy từ báo và nghiên cứu phân tích bóng đá (nguồn ở cuối mục), rồi kiểm tra trên dữ liệu của nhóm. Mọi con số là của 20 CLB top, mùa 2020/21 trở đi.

Con số trong bảng là **số dashboard hiển thị khi chưa chọn slicer nào**, tức tính trên mọi thương vụ đánh giá được (cả tự do). Số "chỉ thương vụ có phí" ghi thêm trong ngoặc; xem được bằng slicer **Fee type = Paid** ở trang 4.

**Nhóm A – Chọn cầu thủ (trang 4 "Player Selection")**

| # | Khuyến nghị | Con số | Xem ở đâu |
|---|---|---|---|
| A1 | Chỉ mua người đang đá chính ở CLB cũ | Đá ≥ 75% số phút VĐQG mùa trước: 49,7% thành trụ cột. Đá < 25% hoặc không có dữ liệu: 10,4%, mà còn bị trả 1,25 lần định giá | Trang 4, biểu đồ trên trái (cột `PrevSeasonRole`) |
| A2 | Ưu tiên cầu thủ đã quen giải | Mua trong cùng giải: 39,2% thành trụ cột. Mua từ giải khác: 19,9% (chỉ có phí: 44,2% so với 30,7%). Cầu thủ Bundesliga: trả 0,88 lần định giá, 49,2% | Trang 4, biểu đồ trên phải (cột `SourceLeague`); trang 2 cho Bundesliga |
| A3 | Cần người đá chính thì mua cầu thủ 25–28 tuổi; ≤ 20 tuổi chỉ là khoản đầu tư | 25–28 tuổi: trả 0,89 lần định giá, 37,0% thành trụ cột, mỗi trụ cột tốn €57tr. ≤ 20 tuổi: trả 1,36 lần, 10,5%, mỗi trụ cột tốn €79tr (chỉ có phí: 38,9% so với 23,0%) | Trang 4, biểu đồ dưới trái; rê chuột để xem Median Fee to Value và Cost per Starter |
| A4 | Với tiền đạo và tiền vệ, xem số phút trước rồi mới xem bàn thắng | Mùa trước ghi bàn nhiều **và** đá chính: 45,9% thành trụ cột. Ghi bàn nhiều nhưng không đá chính: 17,0%, mỗi trụ cột tốn €148tr | Trang 4, biểu đồ dưới phải (cột `PrevOutput`) |

Ngưỡng của A4 là số cố định: "ghi bàn nhiều" = từ 0,5 bàn thắng + kiến tạo mỗi 90 phút; "đá chính" = từ 50% số phút VĐQG; cầu thủ phải đá ít nhất 450 phút mùa trước.

**Nhóm B – Chi tiền (trang 5 "Spending")**

| # | Khuyến nghị | Con số | Xem ở đâu |
|---|---|---|---|
| B5 | Dồn tiền lớn cho vài trụ cột ở mức €30–100tr, không rải cho nhiều thương vụ rẻ | Thương vụ €30–60tr: 50,0% thành trụ cột; €60–100tr: 60,7%; dưới €10tr: 18,9%. Tự do: 21,5%; không công bố phí: 4,5% | Trang 5, biểu đồ trên trái (`FeeBand`, đã tách Free và Undisclosed) |
| B6 | Chỉ trả cao hơn định giá cho cầu thủ trẻ; từ 29 tuổi thì khống chế mức phí | Giá trị sau 2 năm so với phí: ≤ 20 tuổi 1,18; 21–24 tuổi 1,11; 25–28 tuổi 0,91; ≥ 29 tuổi 0,69 | Trang 5, biểu đồ trên phải (measure `Value Kept after 2 Years`) |
| B7 | Không trả thêm cho "cơn sốt" | Cầu thủ vừa tăng giá gấp đôi trong 12 tháng: CLB top trả 1,25 lần định giá, 33,1% thành trụ cột. Cầu thủ đang giảm giá: trả 0,87 lần, 36,1% | Trang 5, biểu đồ dưới trái (cột `ValueTrend`); rê chuột để xem Success Rate |
| B8 | Cắt lỗ sau mùa đầu | Tân binh có phí đá < 25% số phút mùa đầu: chỉ 7,9% đá chính ở mùa 2. Đá 25–50%: 28,6%. Đá ≥ 50%: 66,3% | Trang 5, biểu đồ dưới phải (measure `Second-Season Starter Rate`) |

**Nhóm C – Hành động (trang 6 "Player Finder")**

| # | Khuyến nghị | Con số | Xem ở đâu |
|---|---|---|---|
| C9 | Lập danh sách từ những cầu thủ qua được mọi quy tắc: ví dụ Angelo Stiller (Stuttgart, 25 tuổi, €45tr) và Micky van de Ven (Tottenham, 25 tuổi, €50tr) | Stiller: đá 90% số phút, giá đứng yên 12 tháng (1,00), hợp đồng còn 19 tháng. Van de Ven: đá 89% số phút, giá giảm nhẹ (0,91). Baumgartner bị loại vì giá tăng 3,33 lần trong 12 tháng, Truffert vì tăng 2 lần | Trang 6: chỉnh slicer Age 25–28, Minutes share ≥ 0,75, Value change ≤ 1,25 |

Số phụ không đưa lên trang 7 nhưng có trên dashboard hoặc trong script:
- Bán lại: ≤ 20 tuổi lãi trung vị €3,1tr, ≥ 29 tuổi lỗ €2,3tr (trang 5, rê chuột biểu đồ trên phải).
- Cầu thủ không thành trụ cột vẫn giữ 0,88 lần phí sau 2 năm; bán ở 21–24 tuổi được đúng định giá, từ 29 tuổi chỉ 0,75 lần (script T13–T14).
- Giải "bán cầu thủ" (Bồ Đào Nha, Hà Lan, Bỉ): trả 1,21 lần định giá mà chỉ 29,2% thành trụ cột (script T18).

**Đã kiểm tra nhưng không dùng:**
- "Mua ít thì nhiều điểm": tính theo từng mùa thì tương quan yếu (−0,21), và CLB mùa trước yếu mới mua nhiều. Không đủ cơ sở.
- "Cầu thủ bản địa dễ thành công hơn": với thương vụ có phí, 37,3% so với 33,1%, chênh không đáng kể.
- "Kỳ đông là mua hớ": có khác biệt (17,0% so với 24,7% ở kỳ hè), giữ làm ý phụ khi trình bày trang 2.
- "Đo bằng điểm/€tr" (khuyến nghị 4 cũ): chuyển thành chỉ số theo dõi ở slide 3, không còn là khuyến nghị riêng.

**Nguồn bối cảnh:**
- ESPN, vì sao nhiều thương vụ lớn thất bại; có mô hình 6 lý do của Ian Graham (Liverpool): https://africa.espn.com/sports/soccer/insider/story/_/id/34247110/why-do-many-box-office-transfers-soccer-go-bad
- FourFourTwo, báo cáo Player Care Group: gần 1/3 tân binh Premier League thất bại: https://fourfourtwo.com/news/premier-league-clubs-make-gbp1-1-billion-net-loss-on-failed-transfers-report
- ESPN, tuổi đỉnh cao theo vị trí: https://global.espn.com/football/story/_/id/37467220/soccer-age-curves-show-goalkeepers-central-defenders-peak-latest
- ESPN, vì sao lên Premier League là bước nhảy khó: https://global.espn.com/football/story/_/id/45902141/why-premier-league-such-tough-leap-other-leagues-players
- ESPN, mô hình mua trẻ bán đắt của Brighton: https://global.espn.com/football/story/_/id/40069726/how-brightons-transfer-mastery-broke-premier-league-profit-record
- ESPN, chiến lược của Chelsea dưới thời Boehly: https://global.espn.com/football/story/_/id/45691162/chelsea-transfer-strategy-mystery-todd-boehly
- Sports Illustrated, các thương vụ tự do của Real Madrid: https://www.si.com/soccer/best-real-madrid-free-transfers-all-time-ranked
- FourFourTwo, "panic buy" kỳ tháng 1: https://www.fourfourtwo.com/us/features/partial-defence-panic-buys-what-january-evidence-really-suggests

## Thay đổi trong file

**Power Query** (thao tác GUI):

1. **Ref_TopClub:** Home → Enter Data, nhập 20 dòng ở bảng trên với 3 cột `club_id`, `ClubName`, `League`. Đổi `club_id` sang Whole Number. Bỏ tick Enable load.
2. **Dim_Club** có thêm 4 bước:
   - Merge Queries với Ref_TopClub theo `club_id` (Left Outer);
   - Expand cột `club_id`;
   - Conditional Column `ClubGroup`: null thì "Other", còn lại "Top club";
   - Remove Columns cột vừa expand.
   
   Cách làm giống IsLoanLike ở tuần 2.
3. **Transfers_Clean** có thêm 2 Conditional Column:
   - `FeeBand`: không có phí thì "Free / undisclosed", còn lại theo mốc < €10m / €10–30m / €30–60m / €60–100m / ≥ €100m.
   - `FeeBandOrder`: số 1–6 để sắp xếp đúng thứ tự (Sort by column).

**Báo cáo** (các dòng dưới ghi theo số trang cũ, khi báo cáo còn 6 trang):

- **Bộ lọc toàn báo cáo:** `SeasonYear ≥ 2020`, xem ở khung Filters, mục "Filters on all pages".
- **Biểu đồ định giá theo tuổi (trang 2)** lọc riêng `Year ≥ 2020`. Lý do: bảng định giá nối với Dim_Date chứ không nối với Dim_Season, nên không ăn theo bộ lọc mùa.
- **Trang 2, 3, 4:** bộ lọc trang `ClubGroup = Top club`.
- **Trang 2:** biểu đồ giải chỉ hiện 7 giải (Top 5 + Bồ Đào Nha + Hà Lan).
- **Trang 4:** biểu đồ đổi sang "theo mức phí".
- **Trang 5:** bộ lọc trang giá trị €30–100tr, lấy từ kết quả trang 4.
- **Ngày 2026-12-05, bỏ chữ "ngân sách €100m":**
  - câu hỏi trang 3 đổi thành "Does spending more win more points?";
  - câu hỏi trang 5 đổi thành "Who should a top club sign?";
  - dòng phụ trang 6 đổi thành "Can money buy success? Only when it is spent right.";
  - khuyến nghị 1 và 4 trên trang 6 sửa lời.
  
  Bản sao lưu nằm ở `backup/Report_before_nobudget`.

**Đã làm ngày 2026-12-05 – đưa 9 khuyến nghị lên dashboard** (sao lưu ở `backup/SemanticModel_before_recs9` và `backup/Report_before_recs9`).

Chia việc giữa Power Query và DAX:
- **Power Query** làm các cột chỉ cần so sánh trong cùng một dòng hoặc đã có sẵn phép nối (bước GUI, công thức một dòng).
- **DAX** làm các cột phải tra cứu sang bảng khác theo khoảng ngày hoặc theo mùa trước. Bản đầu làm bằng Merge Queries trong Power Query thì Refresh chạy hơn 20 phút chưa xong (phải nối bảng chuyển nhượng với 500 nghìn dòng định giá); chuyển sang DAX thì tính trong vài giây vì dữ liệu đã nằm sẵn trong model.

**Power Query** (thao tác GUI):

1. **`Transfers_Clean`:**
   - sửa Conditional Column `FeeBand`: "Free" và "Undisclosed" thành 2 nhóm riêng; `FeeBandOrder` thành 1–7;
   - thêm Conditional Column `SourceLeague`: `SellerLeague` null → "Other league"; `SellerLeague` bằng `BuyerLeague` → "Same league"; còn lại "Other league".
2. **`Transfer_Success`** – thêm tỷ lệ phút từng mùa:
   - Custom Column `Share1` = `if [season] = [FirstSeason] then [MinutesShare] else 0`;
   - Custom Column `Share2` = `if [season] = [FirstSeason] + 1 then [MinutesShare] else 0`;
   - trong bước Group By có sẵn, thêm 2 phép Sum: `Season1Share`, `Season2Share`;
   - Conditional Column `Season1Role` ("< 25%", "25–50%", "≥ 50%") và `Season1RoleOrder`;
   - Custom Column `Season2Starter` = `[Season2Share] <> null and [Season2Share] >= 0.5`.
3. **`Fact_Transfers`:** trong bước Expand `Transfer_Success`, tick thêm 5 cột mới (`Season1Share`, `Season2Share`, `Season1Role`, `Season1RoleOrder`, `Season2Starter`).

**DAX – bảng tính `Player_Season`** (Modeling → New table; bảng ẩn, không nối quan hệ, chỉ để tra cứu). Mỗi dòng là một cầu thủ trong một mùa, gộp mọi CLB cầu thủ đá trong mùa đó:

```dax
Player_Season =
ADDCOLUMNS (
    SUMMARIZECOLUMNS (
        Fact_Appearances[player_id],
        Fact_Appearances[season],
        "Minutes", SUM ( Fact_Appearances[Minutes] ),
        "Goals", SUM ( Fact_Appearances[Goals] ),
        "Assists", SUM ( Fact_Appearances[Assists] ),
        "ClubMinutes", SUMX ( Fact_Appearances, Fact_Appearances[ClubMatches] * 90 )
    ),
    "MinutesShare", IF ( [ClubMinutes] > 0, MIN ( DIVIDE ( [Minutes], [ClubMinutes] ), 1 ) ),
    "GA90", IF ( [Minutes] >= 450, DIVIDE ( ( [Goals] + [Assists] ) * 90, [Minutes] ) )
)
```

**DAX – cột tính trong `Fact_Transfers`** (New column):

| Cột | Cách tính | Dùng cho |
|---|---|---|
| `PrevShare` | `LOOKUPVALUE ( Player_Season[MinutesShare], Player_Season[player_id], Fact_Transfers[player_id], Player_Season[season], Fact_Transfers[SeasonYear] - 1 )` | Tỷ lệ phút VĐQG ở mùa trước khi chuyển đến |
| `PrevGA90` | như trên, lấy `Player_Season[GA90]` | Bàn thắng + kiến tạo mỗi 90 phút ở mùa trước |
| `PrevSeasonRoleOrder` | `SWITCH ( TRUE (), ISBLANK ( [PrevShare] ) \|\| [PrevShare] < 0.25, 1, [PrevShare] < 0.5, 2, [PrevShare] < 0.75, 3, 4 )` | Thứ tự sắp xếp |
| `PrevSeasonRole` | `SWITCH ( [PrevSeasonRoleOrder], 1, "< 25% / no data", 2, "25–50%", 3, "50–75%", "≥ 75%" )` | A1 |
| `PrevOutputOrder` | `SWITCH ( TRUE (), ISBLANK ( [PrevGA90] ) \|\| ISBLANK ( [PrevShare] ), 5, [PrevGA90] >= 0.5 && [PrevShare] >= 0.5, 1, [PrevGA90] >= 0.5, 2, [PrevShare] >= 0.5, 3, 4 )` | Thứ tự sắp xếp |
| `PrevOutput` | `SWITCH ( [PrevOutputOrder], 1, "High output, starter", 2, "High output, not a starter", 3, "Lower output, starter", 4, "Lower output, not a starter", "No data" )` | A4 |
| `ValueBefore` | xem công thức bên dưới | Định giá khoảng 12 tháng trước thương vụ |
| `Value2Y` | như `ValueBefore`, nhưng khoảng ngày là `d + 460` đến `d + 730` và chỉ tính thương vụ trước 30/09/2024 | Định giá 2 năm sau thương vụ |
| `ValueChange12M` | `IF ( [ValueBefore] > 0 && [market_value_in_eur] > 0, DIVIDE ( [market_value_in_eur], [ValueBefore] ) )` | Giá tăng hay giảm trong 12 tháng |
| `ValueTrendOrder` | `SWITCH ( TRUE (), ISBLANK ( x ), 5, x <= 0.9, 1, x <= 1.25, 2, x <= 2, 3, 4 )` với `x` = `[ValueChange12M]` | Thứ tự sắp xếp |
| `ValueTrend` | `SWITCH ( [ValueTrendOrder], 1, "Falling", 2, "Stable", 3, "Rising", 4, "Doubled or more", "No data" )` | B7 |
| `Value2YPerFee` | `IF ( NOT ISBLANK ( [Value2Y] ) && [transfer_fee] > 0, DIVIDE ( [Value2Y], [transfer_fee] ) )` | B6 |

```dax
ValueBefore =
VAR p = Fact_Transfers[player_id]
VAR d = Fact_Transfers[transfer_date]
VAR ValueDate =                      -- ngày định giá gần mốc "12 tháng trước" nhất
    IF (
        Fact_Transfers[FeeType] = "Paid",
        CALCULATE (
            MAX ( Fact_Valuations[date] ),
            Fact_Valuations[player_id] = p,
            Fact_Valuations[date] >= d - 565 && Fact_Valuations[date] <= d - 365,
            REMOVEFILTERS ( Fact_Transfers )
        )
    )
RETURN
    IF (
        NOT ISBLANK ( ValueDate ),
        CALCULATE (                  -- lấy định giá của đúng ngày đó
            MAX ( Fact_Valuations[MarketValue] ),
            Fact_Valuations[player_id] = p,
            Fact_Valuations[date] = ValueDate,
            REMOVEFILTERS ( Fact_Transfers )
        )
    )
```

- Chỉ tính cho thương vụ có phí (`FeeType = "Paid"`), vì chỉ các thương vụ này mới so được phí với định giá.
- `REMOVEFILTERS ( Fact_Transfers )` bỏ bộ lọc mà `CALCULATE` tự sinh ra từ dòng hiện tại. Nhờ vậy cột chỉ phụ thuộc vào `player_id`, `transfer_date`, `FeeType`, không phụ thuộc vòng với các cột tính khác.
- Cột thứ tự (`…Order`) tính trước, cột nhãn suy ra từ cột thứ tự. Làm ngược lại thì Sort by column báo lỗi phụ thuộc vòng.

**DAX – cột tính trong `Dim_Player`:**

| Cột | Cách tính |
|---|---|
| `Minutes Share` | `IF ( NOT ISBLANK ( Dim_Player[LastSeasonMinutes] ), MIN ( DIVIDE ( Dim_Player[LastSeasonMinutes], Dim_Player[LastSeasonClubMinutes] ), 1 ) )` |
| `ValueBefore` | cùng mẫu với `Fact_Transfers[ValueBefore]`: lấy lần định giá cuối cùng không muộn hơn 22/11/2025 (12 tháng trước ngày dữ liệu), chỉ tính cho cầu thủ có số phút mùa 2025/26 |
| `ValueChange12M` | `IF ( [ValueBefore] > 0 && NOT ISBLANK ( [CurrentMarketValue] ), DIVIDE ( [CurrentMarketValue], [ValueBefore] ) )` |

**DAX – measure mới:**

| Tên | Công thức | Ý nghĩa |
|---|---|---|
| `Cost per Starter` | `DIVIDE ( CALCULATE ( [Total Spend], NOT ISBLANK ( Fact_Transfers[SuccessFlag] ) ), CALCULATE ( [Deals], Fact_Transfers[SuccessFlag] = TRUE (), Fact_Transfers[FeeType] = "Paid" ) )` | Tiền chi cho mỗi tân binh có phí thành trụ cột |
| `Spend on Non-Starters %` | `VAR KnownOutcome = CALCULATE ( [Total Spend], NOT ISBLANK ( Fact_Transfers[SuccessFlag] ) ) VAR OnStarters = CALCULATE ( [Total Spend], Fact_Transfers[SuccessFlag] = TRUE () ) RETURN DIVIDE ( KnownOutcome - OnStarters, KnownOutcome )` | Phần tiền trả cho cầu thủ không thành trụ cột. Không viết `SuccessFlag = FALSE ()` vì trong DAX ô trống cũng bằng FALSE, sẽ tính nhầm cả thương vụ chưa đánh giá được |
| `Second-Season Starter Rate` | `DIVIDE ( CALCULATE ( [Deals], Fact_Transfers[Season2Starter] = TRUE () ), [Eligible Deals] )` | Tỷ lệ đá chính ở mùa thứ 2 |
| `Value Kept after 2 Years` | `MEDIAN ( Fact_Transfers[Value2YPerFee] )` | Giá trị sau 2 năm so với phí đã trả |

Tổng cộng `_Measures` có 23 measure, chia thư mục theo trang: 1. Market, 2. Where and When, 3. Clubs, 4. Player Selection, 5. Spending, 6. Player Finder.

**Báo cáo có 7 trang** (trang "Deal Success" cũ tách thành trang 4 và 5):

| Trang | Thẻ | Biểu đồ |
|---|---|---|
| 1. Market Overview | Total Spend, Paid Deals, Median Fee | Tổng chi theo mùa; dòng tiền giữa các nhóm giải; **Top 10 CLB chi nhiều nhất** (bộ lọc Top N = 10 theo Total Spend) |
| 2. Where and When to Buy | Median Fee to Value, Success Rate, Paid Deals | Phí/định giá theo giải bán; định giá theo tuổi (lọc tuổi 16–38 vì ngoài khoảng này quá ít cầu thủ). Thêm slicer **Source league** |
| 3. Club Efficiency | Net Spend, Points, Points per €m | Chi ròng và điểm; bảng xếp hạng CLB |
| 4. Player Selection | Success Rate, Eligible Deals, Cost per Starter | 4 biểu đồ cho A1–A4. Thêm slicer **Fee type** |
| 5. Spending | Total Spend, Spend on Non-Starters %, Value Kept after 2 Years, Median Resale Profit | 4 biểu đồ cho B5–B8 |
| 6. Player Finder | Players, Median Current Value, Expiring Contracts | Bảng danh sách, thêm cột và slicer **Minutes share**, **Value change (12 months)**. Các slicer số (Age, Market value, Contract months left, Minutes share, Value change) ở dạng **Between** (thanh kéo từ–đến) |
| 7. Recommendations | 4 thẻ nêu vấn đề | 3 khung chữ: A. Who to buy, B. How to spend, C. Who fits now |

- Trang 4, 5, 7 có bộ lọc trang `ClubGroup = Top club` (như trang 2, 3).
- Biểu đồ A4 lọc riêng `position` = Attack, Midfield và bỏ nhóm "No data". Biểu đồ B7 bỏ nhóm "No data". Biểu đồ B8 lọc riêng `FeeType = Paid`.

**Giao diện (chủ đề sân bóng, cập nhật tối 2026-12-05):**
- **Ảnh nền trang** (Format page → Canvas background → Image, Image fit = Fit, Transparency 0%): dải tiêu đề là mặt cỏ cắt sọc có vạch vôi (vòng tròn giữa sân, vòng cấm) và quả bóng; cột slicer bên trái là nửa sân có vòng cấm ở cuối. Trang 1–6 dùng ảnh `PitchSidebar…png`, trang 7 dùng `PitchHeader…png` (không có cột trái). Hai ảnh do [scripts/make_report_background.py](scripts/make_report_background.py) vẽ ra, nằm trong `Football_Market_Analyze.Report/StaticResources/RegisteredResources/`.
- **Theme riêng `Transfer Market Matchday`** (file JSON cùng thư mục; xem và đổi ở View → Themes): nền trang xám xanh nhạt, mỗi biểu đồ là một thẻ trắng bo góc có bóng đổ, bảng có dòng tiêu đề màu xanh sân cỏ, vùng ngoài trang màu xanh đậm.
- **Thẻ KPI kiểu bảng tỷ số:** nền tối, số trắng phông DIN, bên trái có vạch màu theo loại chỉ số.
- Bố cục mỗi trang: dải tiêu đề ở trên, slicer ở cột trái, hàng thẻ KPI, rồi các biểu đồ.
- Màu đi theo loại chỉ số, giống nhau ở mọi trang: **xanh dương** = tiền, **cam** = giá so với định giá, **xanh ngọc** = tỷ lệ thành công, **tím** = giá trị giữ lại hoặc hiệu quả, **trắng** (vạch trên thẻ) = số lượng. Bảng màu đã kiểm tra để người mù màu vẫn phân biệt được.
- Biểu đồ cột hiện nhãn số trên từng cột và bỏ trục giá trị, để đọc được số ngay khi trình bày.
- Số tiền trong bảng hiện gọn (chọn cột trong Format visual → Specific column → Display units): ma trận dòng tiền trang 1 theo **tỷ €**, cột Net Spend trang 3 và Market value trang 6 theo **triệu €**.
- Cột `Dim_Player[CurrentMarketValue]` đặt định dạng `€#,0` (Column tools → Format) để slicer trang 6 hiện số tiền dễ đọc.
- Tên trường trên slicer, thẻ và bảng đã đổi sang tên dễ đọc (ví dụ "Season", "Market value") bằng cách đổi tên ngay trong visual; tên trong model giữ nguyên.
- **Sửa `Position Rank` (2026-12-05):** bản cũ dùng `ALLSELECTED ( Dim_Player[player_id], Dim_Player[position], Dim_Player[Player Score] )` nên xếp hạng so với mọi cầu thủ có điểm (3.628 người), bỏ qua bộ lọc giá trị €30–100tr của trang 6; Harry Kane đứng đầu danh sách tiền đạo mà lại hiện hạng 2. Bản mới dùng `ALLSELECTED ( Dim_Player )`: hạng tính trong đúng danh sách đang lọc (313 người khi chưa chọn slicer), và tự đánh số lại khi kéo slicer.

## Câu hỏi thầy dễ hỏi

- **"Sao bỏ 2015–2019?"** Thị trường thay đổi nhiều: giá tăng mạnh, rồi COVID. Số liệu 6 mùa gần nhất phản ánh đúng hơn điều CLB sẽ gặp hè này. Dữ liệu cũ vẫn còn trong model, bỏ bộ lọc là xem được.
- **"Sao không đặt ngân sách cụ thể?"** Mỗi CLB có ngân sách khác nhau. Các quy tắc rút ra (chọn ai, mua ở đâu, khi nào, trả bao nhiêu) dùng được với mọi mức ngân sách. Ở trang 6, slicer giá trị cầu thủ cho phép thu hẹp theo ngân sách thật của từng CLB.
- **"Cầu thủ đang đá chính thành công hơn, có phải chỉ vì họ lớn tuổi hơn hay đắt hơn?"** Không. Hiệu ứng vẫn còn khi so trong cùng nhóm:
  - nhóm 25–28 tuổi: 48,8% nếu trước đó đá chính (≥ 50% số phút), 21,0% nếu không;
  - thương vụ từ €30tr trở lên: 60,2% so với 37,5%.
- **"Nhóm '< 25% / không có dữ liệu' gồm ai?"**
  - Khoảng 2/3 là cầu thủ đến từ giải ngoài 14 giải theo dõi, phần lớn ≤ 20 tuổi từ đội trẻ hoặc đội B. Nhóm này thành trụ cột 7,9%.
  - Số còn lại có dữ liệu nhưng đá dưới 25% số phút, thành trụ cột 15,4%. Cả hai đều thấp.
- **"Mua rẻ thì mỗi trụ cột tốn ít tiền hơn, sao lại khuyên dồn tiền?"** Đúng là ở mức dưới €10tr, trung bình khoảng €25tr ra được 1 trụ cột, còn ở mức €30–60tr là khoảng €81tr. Tuy vậy:
  - CLB top cần người đá chính ngay, trong khi 4/5 thương vụ rẻ không ra sân mà vẫn chiếm suất đăng ký và quỹ lương (dữ liệu không có lương).
  - Tiền lớn mua được **sự chắc chắn**. Thương vụ rẻ hợp với cầu thủ trẻ để bán lại (B6).
- **"Vì sao số ở trang 4 khác số 'chỉ thương vụ có phí'?"** Trang 4 mặc định tính mọi thương vụ đánh giá được, kể cả tự do. Chọn slicer Fee type = Paid thì ra số của riêng thương vụ có phí. Kết luận không đổi ở cả hai cách tính.
- **"Ngưỡng 0,5 bàn thắng + kiến tạo mỗi 90 phút lấy ở đâu?"** Là mốc tròn gần với nhóm 1/3 cầu thủ ghi bàn nhiều nhất trong dữ liệu. Thử với mốc khác (nhóm 1/3 cao nhất, đá chính từ 60% số phút) kết luận vẫn vậy: 54,3% so với 29,0%.
- **"Giá Baumgartner tăng 3,3 lần thì sao lại loại?"** Không phải vì anh ấy kém. Dữ liệu cho thấy cầu thủ vừa tăng giá gấp đôi bị trả 1,25 lần định giá, trong khi tỷ lệ thành trụ cột không cao hơn. Vẫn mua được nếu đàm phán về đúng định giá.
- **"Cầu thủ tự do có thật sự rẻ?"** Không mất phí chuyển nhượng, nhưng lương và phí lót tay thường cao, và dữ liệu không có hai khoản này. Một vài thương vụ cho mượn kèm điều khoản mua đứt bị ghi phí 0 (ví dụ Griezmann về Atlético năm 2021), nên số liệu "tự do" có chút nhiễu.
- **"Thương vụ 2025/26 tính thành công kiểu gì?"** Chưa tính được, vì cần đủ 2 mùa thi đấu. Tỷ lệ thành công chỉ dựa trên thương vụ có mùa đầu tiên từ 2020/21 đến 2024/25.
- **"Cầu thủ đắt thành công hơn có phải vì CLB mua họ để đá chính?"** Đúng, đây là tương quan. Thông điệp là: tiền lớn nên dồn vào cầu thủ mà CLB thực sự định cho đá chính.
- **"Bundesliga cao vì CLB Đức mua lẫn nhau?"** Không. Riêng các CLB top không thuộc Đức mua từ Bundesliga cũng thành công 47,4% (38 thương vụ), so với 26,2% khi mua từ Premier League.
- **"Sao danh sách CLB top lại nhập tay?"** Danh sách được tính từ dữ liệu theo quy tắc rõ ràng. Nhập bằng Enter Data giúp ai cũng kiểm tra được.
- **Hạn chế:**
  - Nhóm €60–100tr chỉ có 28 thương vụ, cầu thủ tự do 25–28 tuổi chỉ 37 thương vụ, nên các con số này cần đọc thận trọng.
  - Định giá là ước tính của Transfermarkt.
  - Không có dữ liệu lương.
  - Điểm cầu thủ thiên về cầu thủ tấn công.
  - Điểm số còn phụ thuộc HLV, chiến thuật, chấn thương; dữ liệu chỉ cho thấy tương quan, không chứng minh nhân quả.

## Đối chiếu

Số kỳ vọng tính bằng [scripts/week7_dashboard_check.py](scripts/week7_dashboard_check.py), viết lại bằng pandas đúng logic của các cột mới (20 CLB top, mùa 2020/21 trở đi). Sau khi Refresh, mở từng trang và so với bảng này.

| Trang | Chỉ số | Số kỳ vọng |
|---|---|---|
| 4 | Success Rate / Eligible Deals / Cost per Starter | 23,4% / 820 / €65,1tr |
| 4 | Theo tỷ lệ phút mùa trước | 10,4% / 28,3% / 33,1% / 49,7% |
| 4 | Cùng giải / giải khác | 39,2% / 19,9% |
| 4 | Theo tuổi | 10,5% / 26,6% / 37,0% / 32,5% |
| 4 | Tiền đạo + tiền vệ theo `PrevOutput` | 45,9% / 17,0% / 41,2% / 26,0% |
| 5 | Total Spend / Spend on Non-Starters % / Value Kept / Median Resale Profit | €13,21 tỷ / 51,3% / 1,00 / €0,71tr |
| 5 | Theo mức phí | 18,9% / 33,1% / 50,0% / 60,7% / 100% (3 thương vụ) / Free 21,5% / Undisclosed 4,5% |
| 5 | Giá trị sau 2 năm theo tuổi | 1,18 / 1,11 / 0,91 / 0,69 |
| 5 | Phí/định giá theo xu hướng giá | 0,87 / 0,88 / 1,00 / 1,25 |
| 5 | Đá chính mùa 2 theo số phút mùa 1 (có phí) | 7,9% / 28,6% / 66,3% |

## Bạn làm

1. Mở `Football_Market_Analyze.pbip` → bấm **Refresh** → Ctrl+S.
2. Xem 7 trang. Muốn đổi màu hay bố cục thì nhắn mình.
3. Ở trang 6, thử chỉnh slicer Age 25–28, Minutes share từ 0,75, Value change đến 1,25 để ra danh sách của khuyến nghị C9.
