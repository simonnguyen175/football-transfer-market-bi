# Tuần 4–6 – DAX và dashboard (bản rút gọn)

Chốt ngày 2026-11-29: **6 trang, 19 measure, tên measure tiếng Anh** (measure thứ 19 `Success Rate by Seller League` thêm ở tuần 7 cho khuyến nghị 3). Mọi measure nằm trong bảng `_Measures`, chia thư mục theo trang. Model và 6 trang đã được tạo sẵn trong file; phần việc còn lại là kiểm tra, chỉnh giao diện và viết khuyến nghị.

## 6 trang

Mỗi trang cùng một khuôn: tiêu đề + câu hỏi ở trên, slicer bên trái, 3 thẻ KPI, 2 biểu đồ.

| Trang | Câu hỏi | KPI | Biểu đồ |
|---|---|---|---|
| 1. Market Overview | Thị trường lớn cỡ nào, tiền chảy đi đâu? | Total Spend, Paid Deals, Median Fee | Chi tiêu theo mùa; Ma trận nhóm giải bán → mua |
| 2. Where and When to Buy | Giải nào bán rẻ, giá trị cầu thủ đạt đỉnh ở tuổi nào? | Median Fee to Value, Success Rate, Paid Deals | Phí/định giá theo giải bán; Giá trị trung vị theo tuổi |
| 3. Club Efficiency | CLB nào biến tiền thành điểm? | Net Spend, Points, Points per €m | Scatter net spend – điểm; Bảng CLB |
| 4. Deal Success | Loại thương vụ nào thành công? | Success Rate, Median Resale Profit, Eligible Deals | Tỷ lệ thành công theo nhóm tuổi; theo loại phí |
| 5. Player Finder | Nên nhắm cầu thủ nào? | Players, Median Current Value, Expiring Contracts | Bảng xếp hạng cầu thủ |
| 6. Recommendations | Nên làm gì? | – | 5 ô khuyến nghị (1 ô nháp, 4 ô viết ở tuần 7) |

## 19 measure

| Thư mục | Measure | Công thức (tóm tắt) | Ý nghĩa |
|---|---|---|---|
| 1. Market | Total Spend | `SUM(transfer_fee)` | Tổng tiền chi (theo CLB/giải **mua**) |
| | Deals | `COUNTROWS(Fact_Transfers)` | Số thương vụ |
| | Paid Deals | `CALCULATE([Deals], FeeType = "Paid")` | Số thương vụ có phí |
| | Median Fee | `MEDIAN(transfer_fee)` chỉ thương vụ có phí | Phí điển hình; dùng trung vị vì phí lệch phải |
| 2. Where and When | Median Fee to Value | `MEDIAN(FeeToValueRatio)` | > 1 là trả cao hơn định giá |
| | Fee to Value by Seller League | như trên + `USERELATIONSHIP(SellerLeague)` | Xem theo **giải bán** thay vì giải mua |
| | Success Rate by Seller League | `[Success Rate]` + `USERELATIONSHIP(SellerLeague)` | Tỷ lệ thành công theo **giải bán** (tooltip biểu đồ trang 2) |
| | Median Market Value | `MEDIAN(Fact_Valuations[MarketValue])` | Giá trị điển hình, vẽ theo tuổi |
| 3. Clubs | Total Income | `CALCULATE([Total Spend], USERELATIONSHIP(from_club_id), USERELATIONSHIP(SellerLeague))` | Tiền **thu** khi bán: bật 2 quan hệ inactive |
| | Points | `SUM(Points)`, chỉ mùa 2015–2025 | Điểm VĐQG, cùng khung thời gian với chuyển nhượng |
| | Net Spend | `[Total Spend] - [Total Income]` (chỉ CLB có điểm) | Chi ròng; âm là CLB bán nhiều hơn mua |
| | Points per €m | `DIVIDE([Points], [Total Spend] / 1e6)` | Điểm trên mỗi triệu € chi |
| 4. Deal Success | Eligible Deals | `CALCULATE([Deals], NOT ISBLANK(SuccessFlag))` | Số thương vụ xét được thành công |
| | Success Rate | thành công / Eligible Deals | % cầu thủ đá ≥ 50% số phút 2 mùa đầu |
| | Median Resale Profit | `MEDIAN(ResaleProfit)` | Lãi điển hình khi bán lại |
| 5. Player Finder | Players | số cầu thủ có điểm | Cỡ danh sách sau khi lọc |
| | Median Current Value | trung vị giá trị hiện tại | Mặt bằng giá của danh sách |
| | Expiring Contracts | cầu thủ còn 0–17 tháng hợp đồng | Mua rẻ hoặc chiêu mộ tự do |
| | Position Rank | `RANKX` trong cùng vị trí, theo danh sách đang lọc (`ALLSELECTED ( Dim_Player )`, sửa 2026-12-05, xem WEEK7.md) | Hạng của cầu thủ trong vị trí đó |

## Điểm cầu thủ (`Dim_Player[Player Score]`, cột tính bằng DAX)

```
Player Score = 50 × tỷ lệ phút mùa 2025/26
             + 30 × (bàn thắng + kiến tạo) / 90 phút   (tối đa 1)
             + 20 nếu hợp đồng còn dưới 18 tháng
             (chỉ tính cầu thủ đá ≥ 900 phút VĐQG)
```

- **Vì sao trọng số 50/30/20:** được đá chính quan trọng nhất (đã chứng minh qua tỷ lệ thành công); đóng góp bàn thắng thứ hai; hợp đồng sắp hết là cơ hội giá rẻ.
- **Vì sao xếp hạng theo vị trí:** điểm thiên về cầu thủ tấn công (hậu vệ, thủ môn ít bàn thắng) → `Position Rank` chỉ so với người cùng vị trí.
- Số liệu phụ trợ (`LastSeasonMinutes`, `LastSeasonGoals`…) được gộp trong Power Query (query `Player_LastSeason`).

## Bạn làm

1. Mở `Football_Market_Analyze.pbip` → **Refresh** (5–10 phút) → **Ctrl+S**, giữ Power BI mở, nhắn mình kiểm tra số.
2. Xem qua 6 trang. Thấy chỗ nào lệch, chữ bị cắt, biểu đồ trống → chụp màn hình gửi mình.
3. Chỉnh giao diện theo ý (màu, theme: View → Themes) – không cần đụng DAX.

## Số đối chiếu (Python, cùng logic)

| Measure | Toàn bộ dữ liệu |
|---|---|
| Total Spend / Deals / Paid Deals | €76,04 tỷ / 142.115 / 15.645 |
| Median Fee | €1.500.000 |
| Median Fee to Value | 0,92 |
| Success Rate | 22,5% (Paid 30,6%, Free 22,5%, Undisclosed 10,5%) |
| Median Resale Profit | €500.000 |
| Points (2015–2025) | 140.395 |
| Chelsea: Total Spend / Total Income / Net Spend / Points | €2.719,9tr / €1.272,0tr / €1.447,9tr / 720 |
| Benfica | €691,5tr / €1.326,0tr / –€634,5tr / 892 |
| Players / Expiring Contracts / Median Current Value | 3.628 / 990 / €3.500.000 |
| Top Player Score | Attack: Jhon Córdoba 91,0 · Midfield: Bruno Fernandes 91,3 · Defender: Dimarco 84,5 · GK: Leno 70,0 |
