# Phao bảo vệ – ETL và mô hình

Mỗi bước: **làm gì → vì sao → ví dụ**. Học thuộc phần "vì sao"; thầy hỏi lý do nhiều hơn hỏi cú pháp.

---

## 1. Luồng tổng thể (nói trong 30 giây)

> 8 file CSV từ Kaggle → Power Query làm sạch, tạo cột mới → 4 bảng Fact + 5 bảng Dim → mô hình constellation → 8 trang dashboard.
> Bảng gốc và bảng trung gian chỉ dùng trong Power Query, không nạp vào model, để model gọn và nhẹ.

| Nhóm query | Query | Vai trò |
|---|---|---|
| Nguồn | transfers, players, player_valuations, games, club_games, appearances, clubs, competitions | Đọc CSV, không load |
| Bảng tra cứu | Ref_League (Enter Data), ClubSeasonLeague | Tra nhóm giải và giải của CLB theo mùa |
| Trung gian | Transfers_Base, Loan_Keys, Transfers_Clean, Resale_Candidates, Transfer_Resale, Transfer_Success, Club_From, Club_To | Các bước tính toán, không load |
| Fact | Fact_Transfers, Fact_Appearances, Fact_ClubSeason, Fact_Valuations | Nạp vào model |
| Dim | Dim_Date, Dim_Season (DAX), Dim_Club, Dim_Player, Dim_Competition | Nạp vào model |

---

## 2. `Transfers_Base` → `Loan_Keys` → `Transfers_Clean`

Ba query, toàn bộ thao tác giao diện. `Transfers_Base` làm bước 1–5 và đánh số `TransferKey`. `Loan_Keys` làm bước 6. `Transfers_Clean` gắn bước 6–9.

| Bước | Làm gì | Vì sao | Ví dụ |
|---|---|---|---|
| 1. SeasonYear | "25/26" → 2025 | Chuỗi không sắp xếp, không nối được với `games.season` (số) | Thương vụ tháng 1/2026 thuộc mùa 25/26 → 2025 |
| 2. Lọc phạm vi | Giữ mùa 2015/16–2025/26; bỏ ngày sau ngày tải dữ liệu; bỏ "Without Club / Retired / Unknown" | Ngày tương lai là thỏa thuận chưa xảy ra; "Without Club" không phải CLB | Có dòng ngày 30/6/2030. Lọc xong còn 142.115 / 175.165 dòng |
| 3. FeeType | Trống → Undisclosed; 0 → Free; > 0 → Paid | **Trống ≠ 0**: trống là không công bố giá, 0 là chuyển miễn phí. Gộp lại sẽ kéo phí trung bình xuống sai | 44.186 trống, 82.284 bằng 0, 15.645 có phí |
| 4. TransferWindow | Tháng 6–9 Summer; 12–2 Winter; còn lại Other | Để so sánh giá kỳ hè và kỳ đông | 64% hè, 29% đông |
| 5a. FeeToValueRatio | Phí / định giá lúc chuyển | So "trả đắt hay rẻ" không phụ thuộc quy mô; dùng **trung vị** vì lệch phải | Trả 30 tr cho cầu thủ định giá 20 tr → 1,5 |
| 5b. OutlierFlag | Phí ≥ 50 tr € | Đánh dấu, **không xóa**. 50 tr = P99, con số tròn. Không dùng IQR vì IQR cho ngưỡng 16,8 tr, coi cả thương vụ bình thường của Premier League là ngoại lai | 158 thương vụ |
| 6. IsLoanLike | Phí 0 và trong ≤ 400 ngày cầu thủ quay về CLB cũ → cho mượn | Dữ liệu **không có cột cho mượn**; 35% thương vụ phí 0 thực chất là mượn. Không tách ra thì "chuyển tự do" bị thổi phồng | Osimhen Napoli → Galatasaray (0 €) rồi về Napoli |
| 7. BuyerLeague / SellerLeague | Tra giải của CLB **theo đúng mùa** chuyển (Merge với ClubSeasonLeague theo CLB + mùa) | Bảng `clubs` chỉ ghi giải **hiện tại**; CLB từng xuống hạng sẽ bị gán sai giải ở mùa cũ | CLB bán lấy mùa trước (hè) hoặc cùng mùa (đông) |
| 8. Tier | Top 5 / Selling League / Other | Phân tích dòng tiền giữa nhóm giải (trang 2) | |
| 9. Age, AgeGroup, position | Tuổi lúc chuyển = (ngày chuyển − ngày sinh) / 365,25 | Phân tích theo tuổi, vị trí | ≤ 20 / 21–24 / 25–28 / ≥ 29 |

**Câu hỏi khó về bước 6:**
- *"Lượt về có phí thì sao?"* Không đánh dấu là mượn. Kiểu "hết mượn rồi mua đứt" (Chiesa: Fiorentina → Juventus 44,6 tr ngay hôm sau) là thương vụ thật, phải giữ trong phân tích phí.
- *"Phí mượn đâu?"* Dữ liệu không ghi phí mượn (mọi lượt mượn đều ghi 0). Đây là một **hạn chế**: tổng chi tiêu thấp hơn thực tế một chút.
- *"Làm bước này thế nào?"* (query `Loan_Keys`) Lấy các lượt đi phí 0, **Merge bảng với chính nó** để tìm lượt ngược chiều (CLB nhận → CLB cũ), giữ cặp có khoảng cách 1–400 ngày. Lượt đi chắc chắn là mượn; lượt về là mượn nếu phí trống hoặc 0. **Unpivot** để gom hai cột khóa thành một danh sách, bỏ trùng, rồi Merge ngược vào bảng chính.

---

## 3. Các bảng tuần 3

### Fact_ClubSeason (3.906 dòng = CLB × mùa)
- **Làm gì:** nối `club_games` với `games` để biết mùa và giải, chỉ giữ trận VĐQG, rồi Group By đếm trận, thắng, hòa, bàn thắng, bàn thua. Điểm = thắng × 3 + hòa.
- **Vì sao:** trang 4 cần điểm của CLB để tính "điểm trên mỗi triệu € net spend". Chỉ lấy trận VĐQG vì cúp có số trận khác nhau giữa các CLB.
- **Ví dụ kiểm chứng:** Man City 2023/24: 38 trận, 91 điểm. Khớp bảng xếp hạng thật.

### Fact_Appearances (96.093 dòng = cầu thủ × CLB × mùa)
- **Làm gì:** gộp 1,9 triệu dòng (mỗi trận một dòng) theo cầu thủ, CLB, mùa. Tính `MinutesShare` = phút đã đá / (số trận của CLB × 90).
- **Vì sao gộp:** dashboard chỉ cần số liệu theo mùa, nên gộp giúp model nhẹ hơn 20 lần.
- **Vì sao dùng tỷ lệ mà không dùng số phút:** các giải có số trận khác nhau (Bundesliga 34, Premier League 38).

### Fact_Valuations (524.251 dòng)
- **Làm gì:** lịch sử định giá từ 2015, thêm tuổi tại thời điểm định giá.
- **Vì sao:** trang 6 vẽ giá trị theo tuổi, tìm tuổi đạt đỉnh.

### ResaleProfit (5.109 thương vụ tính được)
- **Làm gì:** với mỗi thương vụ mua có phí, tìm **lần đầu tiên** cầu thủ rời CLB đó (không tính cho mượn đi). Lãi = phí bán − phí mua.
- **Cách làm:** nối bảng chuyển nhượng với chính nó (CLB mua lần này = CLB bán lần sau), Group By lấy lần sớm nhất, Merge lại để lấy phí của lần đó.
- **Vì sao chỉ 5.109:** cần **cả hai** phí đều công bố (từ điển chỉ số). Nhiều cầu thủ chưa bị bán, hoặc ra đi tự do.

### SuccessFlag (16.017 thương vụ xét được, 22,5% thành công)
- **Định nghĩa:** trung bình tỷ lệ phút thi đấu trong **2 mùa trọn vẹn đầu tiên** ≥ 50%, tức là đá chính.
- **Xét những thương vụ nào:** CLB mua thuộc 14 giải (cần số trận của CLB), không phải cho mượn, và có đủ 2 mùa dữ liệu (mùa đầu ≤ 2024/25).
- **Mùa trọn vẹn đầu tiên:** mua từ tháng 10 trở đi thì tính từ mùa sau, để thương vụ kỳ đông không bị thiệt vì chỉ đá nửa mùa.
- **Vì sao bỏ vế "hoặc định giá tăng" trong kế hoạch ban đầu:** cầu thủ trẻ gần như luôn tăng giá dù ít đá (7.555 thương vụ tăng giá so với 4.163 được đá thường xuyên). Thêm vế này thì "thành công" mất ý nghĩa. Mức tăng giá vẫn được phân tích riêng ở trang 6.
- **Kết quả để dùng cho khuyến nghị:** có phí 30,6%, tự do 22,5%, không công bố 10,5%.

### Các bảng Dim
- **Dim_Club** lấy từ cả hai phía của transfers (17.553 CLB), vì bảng `clubs` chỉ có 796 CLB ở giải được theo dõi.
- **Dim_Date, Dim_Season** tạo bằng DAX (CALENDAR, GENERATESERIES), vì chỉ là dãy ngày/mùa, không có nguồn CSV.
- **Dim_Player[ContractMonthsLeft]** tính tại ngày tải dữ liệu; 37% cầu thủ không có hạn hợp đồng (ghi vào hạn chế).

---

## 4. Mô hình

- **Vì sao constellation:** có 4 bảng Fact khác nhau về hạt (thương vụ; cầu thủ × mùa; CLB × mùa; lần định giá), dùng chung Dim cầu thủ, CLB, mùa, giải. Gộp thành một bảng sẽ lặp dữ liệu và sai khi cộng.
- **Vì sao 2 quan hệ tới Dim_Club:** một thương vụ có 2 CLB. Quan hệ CLB mua để active; CLB bán để inactive và bật bằng `USERELATIONSHIP` trong measure "Tổng thu bán". Power BI không cho 2 quan hệ active giữa cùng hai bảng vì sẽ mơ hồ khi lọc.
- Tương tự cho Dim_Competition: giải mua (active) và giải bán (inactive).

---

## 5. DAX (chi tiết trong WEEK4.md)

- **USERELATIONSHIP dùng ở đâu:** `Total Income` (bật quan hệ CLB bán + giải bán để tính tiền thu) và `Fee to Value by Seller League` (xem tỷ lệ phí/định giá theo giải bán). Mặc định mọi measure tính theo phía **mua**.
- **Vì sao dùng trung vị (MEDIAN):** phí chuyển nhượng lệch phải rất mạnh (trung vị 1,5 tr €, lớn nhất 222 tr €); trung bình bị vài thương vụ khủng kéo lên.
- **Net Spend chỉ tính CLB có điểm:** CLB ngoài 14 giải không có dữ liệu điểm, nên không so được hiệu quả.
- **Points chỉ lấy mùa 2015–2025:** cùng khung thời gian với dữ liệu chuyển nhượng.
- **Player Score là cột tính, Position Rank là measure:** điểm cố định theo mùa 2025/26 nên tính một lần lúc refresh; hạng thay đổi theo bộ lọc (tuổi, ngân sách) nên phải là measure.
- **Trọng số 50/30/20:** do nhóm chọn – được đá chính quan trọng nhất (gắn với định nghĩa thành công), sau đó là đóng góp bàn thắng, cuối cùng là cơ hội hợp đồng sắp hết.

## 6. Câu hỏi thường gặp

| Câu hỏi | Trả lời ngắn |
|---|---|
| Sao không xóa outlier? | Xóa thì mất các thương vụ thật (Neymar 222 tr). Đánh dấu để visual tự chọn lọc hay không |
| Sao chỉ 14 giải? | Chỉ 14 giải có dữ liệu trận đấu từ 2012; 17 giải còn lại chỉ có từ 2024, không tính được phút thi đấu và thành tích cho các mùa trước |
| Sao bắt đầu từ 2015/16? | Đủ 10 mùa để thấy xu hướng, và dữ liệu trận đấu (có từ 2012) phủ đủ các mùa này |
| Market value có tin được không? | Là ước tính của Transfermarkt, không phải giá thật. Ghi vào hạn chế |
| Dữ liệu tải khi nào? | 22/11/2026 (file `data/raw/DOWNLOADED_ON.txt`) |
