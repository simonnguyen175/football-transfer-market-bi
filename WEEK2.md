# Tuần 2 – ETL bằng giao diện Power Query: bảng chuyển nhượng sạch

**Mục tiêu cuối tuần:** có bảng `Transfers_Clean` sạch, đủ các cột mới, khớp với số đối chiếu bên dưới. Đây là bảng trung tâm của trang 1, 2, 3. Tuần 3 sẽ gắn thêm cột lãi bán lại và thành công để thành `Fact_Transfers`.

**Cách làm: toàn bộ bằng thao tác giao diện, không dán code.** Mỗi thao tác hiện thành một dòng trong Applied Steps, có bánh răng ⚙ để mở lại hộp thoại. Chỉ có 3 công thức một dòng trong Custom Column, mỗi công thức đều có giải thích. Lý do của từng bước nằm trong [docs/defense_etl.md](docs/defense_etl.md).

| Ngày | Việc |
|---|---|
| 1 | (Đã làm) tắt auto date/time, bỏ load bảng gốc |
| 2 | Hai bảng phụ: `Ref_League`, `ClubSeasonLeague` |
| 3 | `Transfers_Base`: lọc và các cột đơn giản |
| 4 | `Loan_Keys` và `Transfers_Clean`: cờ cho mượn, giải mua/bán, tuổi |
| 5 | Đối chiếu số, xóa bản code cũ, chụp ảnh |

> Bản code M cũ (query `Fact_Transfers`, `Ref_League`, `ClubSeasonLeague` dạng code) cứ để nguyên cho đến ngày 5. Nó là mốc để so số; khớp rồi mới xóa. Khi tạo query mới trùng tên với query cũ, hãy đổi tên query cũ thêm đuôi `_old` trước (chuột phải → Rename).

## Thao tác dùng nhiều lần

| Thao tác | Cách làm |
|---|---|
| **Reference** | Chuột phải một query → **Reference**. Tạo query mới bắt đầu từ kết quả query cũ. Chuột phải query mới → **Rename** |
| **Choose Columns** | Home → **Choose Columns** → tick các cột cần giữ |
| **Lọc** | Bấm mũi tên ở tiêu đề cột → bỏ tick giá trị, hoặc Number/Text/Date Filters |
| **Merge** (nối bảng) | Home → **Merge Queries**. Bấm cột khóa ở bảng trên, chọn bảng dưới, bấm cột khóa tương ứng. Nhiều cột khóa thì giữ **Ctrl** và bấm **cùng thứ tự** ở cả hai bảng. Chọn **Join Kind** |
| **Expand** | Bấm biểu tượng ↔ ở tiêu đề cột mới, tick cột cần lấy, **bỏ tick** "Use original column name as prefix" (trừ khi bị trùng tên) |
| **Group By** | Home → **Group By** → **Advanced** nếu cần nhiều cột |
| **Conditional Column** | Add Column → **Conditional Column**. Muốn so với ô trống thì gõ chữ `null` vào ô Value. Muốn lấy giá trị từ một cột khác, bấm biểu tượng ABC123 → **Select a column** |
| **Custom Column** | Add Column → **Custom Column**, đặt tên, gõ công thức. Sau đó bấm biểu tượng kiểu dữ liệu ở tiêu đề cột để đặt kiểu |
| **Tắt load** | Chuột phải query → bỏ tick **Enable load** |

---

## Ngày 2 – Hai bảng phụ

### `Ref_League`: 14 giải trong phạm vi

1. Đổi tên query `Ref_League` cũ thành `Ref_League_old`.
2. Trong Power Query: Home → **Enter Data**. Đặt tên bảng `Ref_League`, gõ 4 cột và 14 dòng:

| competition_id | LeagueName | Country | LeagueTier |
|---|---|---|---|
| GB1 | Premier League | England | Top 5 |
| ES1 | LaLiga | Spain | Top 5 |
| IT1 | Serie A | Italy | Top 5 |
| L1 | Bundesliga | Germany | Top 5 |
| FR1 | Ligue 1 | France | Top 5 |
| PO1 | Liga Portugal | Portugal | Selling League |
| NL1 | Eredivisie | Netherlands | Selling League |
| BE1 | Jupiler Pro League | Belgium | Selling League |
| DK1 | Superliga | Denmark | Selling League |
| RU1 | Russian Premier Liga | Russia | Selling League |
| TR1 | Süper Lig | Türkiye | Selling League |
| UKR1 | Ukrainian Premier Liga | Ukraine | Selling League |
| GR1 | Super League 1 | Greece | Selling League |
| SC1 | Scottish Premiership | Scotland | Selling League |

   Mẹo: copy bảng trên từ file này rồi dán thẳng vào ô đầu tiên của hộp thoại Enter Data.
3. **Tắt load**.

**Kiểm tra:** 14 dòng.

### `ClubSeasonLeague`: CLB đá ở giải nào trong từng mùa

Không dùng `clubs.domestic_competition_id`, vì đó là giải **hiện tại**: CLB từng xuống hạng sẽ bị gán sai giải ở các mùa cũ. Thay vào đó, xem CLB đã đá trận VĐQG của giải nào trong mùa đó.

1. Đổi tên query `ClubSeasonLeague` cũ thành `ClubSeasonLeague_old`.
2. **Reference** `club_games` → đổi tên `ClubSeasonLeague`.
3. **Choose Columns**: `game_id`, `club_id`.
4. **Merge** với `games` theo `game_id`, Join Kind **Inner**. **Expand** lấy `season`, `competition_id`, `competition_type`.
5. Lọc `competition_type` chỉ giữ **domestic_league**. Xóa cột `competition_type` và `game_id`.
6. **Group By** (Advanced) theo `club_id`, `season`, `competition_id`; tên cột mới `Matches`, Operation **Count Rows**.
7. Xóa cột `Matches`.
8. **Tắt load**.

**Kiểm tra:** 3.906 dòng. Mỗi CLB mỗi mùa chỉ đá đúng một giải VĐQG (đã kiểm tra trên dữ liệu), nên không cần bước chọn "giải chính".

---

## Ngày 3 – `Transfers_Base`: lọc và các cột đơn giản

1. **Reference** `transfers` → đổi tên `Transfers_Base`.
2. **SeasonYear:** chọn cột `transfer_season` → Add Column → **Extract → First Characters** → `2`. Đổi tên cột mới thành `SeasonYear`, đổi kiểu **Whole Number**. Rồi Transform → **Standard → Add** → `2000`.
   ("25/26" → "25" → 25 → 2025. Thương vụ tháng 1/2026 có mùa "25/26", tức là mùa đang đá.)
3. **Lọc phạm vi:**
   - `SeasonYear`: Number Filters → **Between** → ≥ 2015 và ≤ 2025.
   - `transfer_date`: Date Filters → **Before…** → chọn *is on or before* → 22/11/2026 (ngày tải dữ liệu; bỏ các thương vụ năm 2028, 2030 chưa xảy ra).
   - `to_club_name`: Text Filters → **Does Not Equal** → bấm *Advanced*, thêm 3 dòng nối bằng **And**: does not equal `Without Club` / `Retired` / `Unknown`.
4. **FeeType** – Conditional Column:
   - If `transfer_fee` equals `null` → `Undisclosed`
   - Else If `transfer_fee` equals `0` → `Free`
   - Else → `Paid`
5. **TransferWindow**: chọn `transfer_date` → Add Column → **Date → Month → Month** (ra cột `Month`). Rồi Conditional Column:
   - If `Month` is less than or equal to `2` → `Winter`
   - Else If `Month` equals `12` → `Winter`
   - Else If `Month` is less than or equal to `5` → `Other`
   - Else If `Month` is less than or equal to `9` → `Summer`
   - Else → `Other`

   Xóa cột `Month`.
6. **FeeToValueRatio** – Custom Column, kiểu Decimal Number:
   ```
   if [FeeType] = "Paid" and [market_value_in_eur] <> null and [market_value_in_eur] > 0 then [transfer_fee] / [market_value_in_eur] else null
   ```
   Chỉ tính khi có phí và có định giá; chia cho 0 hoặc ô trống thì vô nghĩa.
7. **OutlierFlag** – Conditional Column:
   - If `FeeType` does not equal `Paid` → `FALSE`
   - Else If `transfer_fee` is greater than or equal to `50000000` → `TRUE`
   - Else → `FALSE`

   Đổi kiểu cột sang **True/False**.
8. **TransferKey**: Add Column → **Index Column → From 1**. Đổi tên thành `TransferKey`.
9. **Tắt load**.

**Kiểm tra nhanh:** 142.115 dòng (xem góc dưới trái Power Query sau khi bật Column profile → *entire data set*).

---

## Ngày 4 – `Loan_Keys` và `Transfers_Clean`

### `Loan_Keys`: thương vụ nào là cho mượn

Dữ liệu không có cột cho mượn. Ý tưởng: một lượt đi **phí 0** mà trong ≤ 400 ngày cầu thủ quay về đúng CLB cũ thì đó là cho mượn. Cả lượt đi và lượt về (nếu lượt về phí 0 hoặc trống) đều được đánh dấu.

1. **Reference** `Transfers_Base` → đổi tên `Loan_Keys`.
2. Lọc `transfer_fee`: Number Filters → **Equals** `0`.
3. **Choose Columns**: `TransferKey`, `player_id`, `from_club_id`, `to_club_id`, `transfer_date`.
4. **Merge** với `Transfers_Base`, Join Kind **Inner**:
   - bảng trên chọn lần lượt `player_id`, `to_club_id`, `from_club_id`
   - bảng dưới chọn lần lượt `player_id`, `from_club_id`, `to_club_id`

   Ý nghĩa: tìm lượt **ngược chiều**, đi từ CLB đã nhận cầu thủ về lại CLB cũ.
5. **Expand** lấy `TransferKey`, `transfer_date`, `transfer_fee`. **Giữ** tick prefix (vì trùng tên cột), rồi đổi tên thành `ReturnKey`, `ReturnDate`, `ReturnFee`.
6. **Custom Column** `Gap` = `Duration.Days([ReturnDate] - [transfer_date])`, kiểu Whole Number (số ngày từ lúc đi đến lúc về). Lọc `Gap`: Number Filters → **Between** → ≥ 1 và ≤ 400.
7. **Conditional Column** `ReturnLoanKey`:
   - If `ReturnFee` equals `null` → chọn **cột** `ReturnKey`
   - Else If `ReturnFee` equals `0` → chọn **cột** `ReturnKey`
   - Else → để trống

   Lượt về chỉ là "hết hạn mượn" khi phí trống hoặc 0. Lượt về có phí là mua đứt (Chiesa, Xavi Simons), không tính.
8. **Choose Columns**: `TransferKey`, `ReturnLoanKey`. Chọn cả hai cột → Transform → **Unpivot Columns**. Xóa cột `Attribute`, đổi tên `Value` thành `TransferKey`.
   Ý nghĩa: gom lượt đi và lượt về vào chung một cột; các ô trống tự bị bỏ.
9. Chọn cột `TransferKey` → Home → **Remove Rows → Remove Duplicates**.
10. **Tắt load**.

**Kiểm tra:** 50.190 dòng.

### `Transfers_Clean`: bảng chuyển nhượng hoàn chỉnh

1. **Reference** `Transfers_Base` → đổi tên `Transfers_Clean`. Query này **giữ** load.
2. **IsLoanLike**:
   - **Merge** với `Loan_Keys` theo `TransferKey`, **Left Outer**. **Expand** lấy `TransferKey` (giữ prefix), đổi tên thành `LoanKey`.
   - Conditional Column `IsLoanLike`: If `LoanKey` equals `null` → `FALSE`; Else → `TRUE`. Đổi kiểu **True/False**. Xóa `LoanKey`.
3. **SellerSeason** (mùa dùng để tra giải của CLB bán):
   - Chọn `SeasonYear` → Add Column → **Standard → Subtract** → `1`. Đổi tên thành `PrevSeason`.
   - Conditional Column `SellerSeason`: If `TransferWindow` equals `Winter` → chọn **cột** `SeasonYear`; Else → chọn **cột** `PrevSeason`. Đổi kiểu Whole Number. Xóa `PrevSeason`.

   Kỳ hè lấy giải CLB bán ở mùa trước (mùa cầu thủ vừa đá cho họ); kỳ đông lấy cùng mùa.
4. **BuyerLeague**: **Merge** với `ClubSeasonLeague` (bảng trên `to_club_id` rồi `SeasonYear`; bảng dưới `club_id` rồi `season`), **Left Outer**. **Expand** `competition_id`, đổi tên thành `BuyerLeague`.
5. **SellerLeague**: **Merge** với `ClubSeasonLeague` (bảng trên `from_club_id` rồi `SellerSeason`; bảng dưới `club_id` rồi `season`), **Left Outer**. **Expand** `competition_id`, đổi tên thành `SellerLeague`.
6. **BuyerTier / SellerTier**: **Merge** với `Ref_League` (`BuyerLeague` ↔ `competition_id`), Left Outer, Expand `LeagueTier`, đổi tên `BuyerTier`. Làm tương tự với `SellerLeague` → `SellerTier`. Chọn cả hai cột → Transform → **Replace Values**: `null` → `Other`.
7. **Tuổi và vị trí**: **Merge** với `players` theo `player_id`, Left Outer. **Expand** `date_of_birth`, `position`. Đổi kiểu `date_of_birth` sang **Date**.
8. **Custom Column** `AgeAtTransfer`, kiểu Whole Number:
   ```
   Number.RoundDown(Duration.Days([transfer_date] - [date_of_birth]) / 365.25)
   ```
   Số ngày từ lúc sinh đến ngày chuyển, chia 365,25 ra số năm, làm tròn xuống.
9. **Conditional Column** `AgeGroup`:
   - If `AgeAtTransfer` equals `null` → `Unknown`
   - Else If `AgeAtTransfer` is less than or equal to `20` → `≤ 20`
   - Else If ≤ `24` → `21–24`
   - Else If ≤ `28` → `25–28`
   - Else → `≥ 29`
    Thêm một Conditional Column `AgeGroupOrder` (≤ 20 → 1, 21–24 → 2, 25–28 → 3, ≥ 29 → 4, còn lại → 5) để biểu đồ xếp nhóm tuổi đúng thứ tự (cột `AgeGroup` → Sort by column → `AgeGroupOrder`).
10. Cột `position` → **Replace Values**: `Missing` → `Unknown`.
11. Xóa các cột `transfer_season`, `SellerSeason`, `date_of_birth`.
12. **Close & Apply**, rồi Ctrl+S, rồi nhắn mình kiểm tra.

### Nếu gặp lỗi

| Thông báo | Nguyên nhân | Cách sửa |
|---|---|---|
| Ô Error trong cột Conditional | So sánh với ô trống chưa được xử lý trước | Kiểm tra điều kiện `equals null` nằm ở **dòng đầu tiên** |
| `We cannot apply operator - to types Date and DateTime` | Một trong hai cột ngày chưa đổi kiểu | Đổi cả hai cột sang **Date** trước bước Custom Column |
| Cột `BuyerLeague` toàn trống | Merge sai thứ tự cột khóa, hoặc khác kiểu | Bấm cột khóa **cùng thứ tự** ở cả hai bảng; `SeasonYear` và `season` cùng Whole Number |
| Expand ra cột tên `TransferKey.1` | Trùng tên cột | Đổi tên cột như hướng dẫn |
| Xem trước rất chậm | Power Query tính lại từ CSV ở mỗi bước | Bình thường; đừng bấm qua lại nhiều bước |

---

## Ngày 5 – Đối chiếu số, dọn bản cũ, chụp ảnh

### Số đối chiếu cho `Transfers_Clean` (tính sẵn bằng Python, giống hệt bản code cũ)

| Kiểm tra | Giá trị đúng |
|---|---|
| Số dòng | **142.115** |
| FeeType | Free **82.284** · Undisclosed **44.186** · Paid **15.645** |
| TransferWindow | Summer **89.589** · Winter **42.099** · Other **10.427** |
| OutlierFlag = TRUE | **158** |
| FeeToValueRatio khác null | **14.870** (trung vị ≈ 0,92) |
| IsLoanLike = TRUE | **50.190** (49.297 Free + 893 Undisclosed, **0 Paid**) |
| BuyerTier, chỉ thương vụ Paid | Top 5 **4.610** · Selling League **3.480** · Other **7.555** |
| SellerTier, chỉ thương vụ Paid | Top 5 **3.414** · Selling League **2.842** · Other **9.389** |
| AgeAtTransfer null | **14** |
| Tổng transfer_fee | **76,04 tỷ €** |

Mình sẽ tự đọc model để so các số này. Khớp hết thì **xóa** các query cũ: `Fact_Transfers`, `Ref_League_old`, `ClubSeasonLeague_old` (chuột phải → Delete).

### Những điều nên biết về số liệu

- **45% thương vụ là cầu thủ ≤ 20 tuổi** (đội trẻ, đội B). Tuổi nhỏ nhất là 5, rõ ràng là dữ liệu học viện. Phần lớn các vụ này có phí 0, nên không ảnh hưởng đến phân tích phí. Khi phân tích tuổi, hãy lọc `FeeType = "Paid"`.
- **Giải mua/bán = "Other" chiếm đa số**: đó là CLB ở giải hạng dưới hoặc giải không được theo dõi. Trang 2 (dòng tiền) vẫn dùng được, chỉ cần hiển thị "Other" như một nhóm.

### Bảng "cột mới + lý do" cho slide feature engineering

| Cột | Cách tính | Lý do |
|---|---|---|
| SeasonYear | 2000 + 2 ký tự đầu của "25/26" | Sắp xếp, lọc, nối với games.season |
| FeeType | trống / 0 / > 0 | Phí trống ≠ chuyển tự do; chỉ phân tích phí trên thương vụ có công bố |
| TransferWindow | Tháng 6–9 Summer, 12–2 Winter | So sánh giá kỳ hè và kỳ đông |
| FeeToValueRatio | phí / market value lúc chuyển | Đo mức "trả đắt" độc lập với quy mô thương vụ |
| OutlierFlag | phí ≥ 50 tr € (P99) | Đánh dấu thay vì xóa; cho phép lọc khi tính trung bình |
| IsLoanLike | Merge bảng với chính nó: quay về CLB cũ ≤ 400 ngày | Dataset không có cờ cho mượn; 35% phí 0 thực chất là cho mượn |
| BuyerLeague / SellerLeague | Merge với ClubSeasonLeague theo (CLB, mùa) | Giải đúng tại thời điểm chuyển, không bị sai do xuống hạng |
| BuyerTier / SellerTier | Merge với Ref_League | Nhóm Top 5 / Selling League / Other cho trang 2–3 |
| AgeAtTransfer, AgeGroup | ngày chuyển − ngày sinh | Phân tích thành công và giá theo tuổi |

Chụp ảnh cho slide: **View → Query Dependencies** (sơ đồ luồng dữ liệu, dùng cho slide "Luồng xử lý"). Nên chụp sau tuần 3 để sơ đồ đầy đủ.

### Checklist cuối tuần 2

- [ ] `Ref_League` (Enter Data) 14 dòng, `ClubSeasonLeague` 3.906 dòng.
- [ ] `Transfers_Base`, `Loan_Keys`, `Transfers_Clean` làm bằng giao diện; `Transfers_Clean` khớp toàn bộ số đối chiếu.
- [ ] Đã xóa `Fact_Transfers`, `Ref_League_old`, `ClubSeasonLeague_old`.
