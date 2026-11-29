# Tuần 7 – Bối cảnh và khuyến nghị

Chốt ngày 2026-11-29:
- **Mục đích:** phân tích thị trường chuyển nhượng **mùa 2020/21–2025/26**, rồi đưa ra khuyến nghị cho **CLB lớn ở giải Top 5**.
- **Người dùng:** giám đốc thể thao của một CLB top, ngân sách hè tối đa **€100 triệu**.

Số liệu tính bằng [scripts/week7_top_clubs.py](scripts/week7_top_clubs.py). Ngày 2026-11-29 đã đối chiếu bằng DAX trên model thật và **khớp 100%**.

## Bối cảnh và bài toán (dùng cho slide 1)

- **Phạm vi:** 6 mùa gần nhất, 2020/21–2025/26, khoảng 92 nghìn thương vụ. Dữ liệu 2015–2019 vẫn giữ trong model, nhưng báo cáo lọc từ 2020 vì thị trường trước đó đã quá khác.
- **Vấn đề:** 20 CLB top chi **€13,2 tỷ** cho 591 thương vụ có phí. Thế nhưng chỉ **23,4%** tân binh đá được ≥ 50% số phút trong 2 mùa đầu, gần bằng mức chung của thị trường (20,5%).
- **Câu hỏi:** với €100tr thì nên chia tiền thế nào, mua từ giải nào, mua cầu thủ tuổi nào, nhắm cụ thể ai, và đánh giá hiệu quả chi tiêu ra sao.
- **Định nghĩa "CLB top":** ở mỗi giải Top 5, lấy 4 CLB có nhiều điểm VĐQG nhất 2020–2025, tức 4 suất Champions League. Tổng cộng 20 CLB:

| Giải | CLB |
|---|---|
| Premier League | Man City, Arsenal, Liverpool, Man Utd |
| LaLiga | Real Madrid, Barcelona, Atlético, Villarreal |
| Serie A | Inter, Napoli, AC Milan, Juventus |
| Bundesliga | Bayern Munich, Dortmund, Leverkusen, Leipzig |
| Ligue 1 | PSG, Monaco, Lille, Marseille |

## 5 khuyến nghị (trang 6)

| # | Khuyến nghị | Con số | Kiểm tra trên dashboard |
|---|---|---|---|
| 1 | Dồn €100tr vào 1–2 cầu thủ trụ cột giá €30–100tr, không rải ra nhiều cầu thủ rẻ | Tỷ lệ đá chính: €30–60tr 50,0%; €60–100tr 60,7%; dưới €10tr 18,9% | Trang 4, biểu đồ "Success rate by fee paid" |
| 2 | Ưu tiên tuyển trạch ở Bundesliga | Cầu thủ Bundesliga: CLB top trả 0,88 lần định giá, 49,2% thành công. Premier League: 1,04 lần, 34,1% | Trang 2, rê chuột lên cột giải |
| 3 | Mua cầu thủ 25–28 tuổi cho đội hình chính | 37,0% thành công, so với 10,5% của cầu thủ ≤ 20 tuổi | Trang 4, biểu đồ tuổi |
| 4 | Đánh giá chi tiêu bằng điểm trên mỗi triệu €, không phải bằng số tiền chi | Real Madrid: 513 điểm, chi ròng €190,4tr, 1,05 điểm/€tr. Man Utd: 380 điểm, chi ròng €862,0tr, 0,32 điểm/€tr | Trang 3, bảng CLB |
| 5 | Danh sách hè này: Christoph Baumgartner (Leipzig, 27 tuổi, €40tr) và Adrien Truffert (Bournemouth, 25 tuổi, €30tr) | Hạng 1 tiền vệ và hạng 1 hậu vệ ở nhóm 25–28 tuổi, giá €30–100tr. Tổng định giá €70tr; CLB top trả khoảng 1,05 lần định giá ở mức €30–60tr nên tốn khoảng €74tr | Trang 5, slicer Age = 25–28; trang 4, rê chuột cột €30–60m |

Năm khuyến nghị khớp nhau. Hai cầu thủ ở khuyến nghị 5 đều 25–28 tuổi (khớp khuyến nghị 3), đều thuộc nhóm giá €30–60tr (khớp khuyến nghị 1), và Baumgartner đến từ Bundesliga (khớp khuyến nghị 2).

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

**Báo cáo:**

- **Bộ lọc toàn báo cáo:** `SeasonYear ≥ 2020`, xem ở khung Filters, mục "Filters on all pages".
- **Biểu đồ định giá theo tuổi (trang 2)** lọc riêng `Year ≥ 2020`. Lý do: bảng định giá nối với Dim_Date chứ không nối với Dim_Season, nên không ăn theo bộ lọc mùa.
- **Trang 2, 3, 4:** bộ lọc trang `ClubGroup = Top club`.
- **Trang 2:** biểu đồ giải chỉ hiện 7 giải (Top 5 + Bồ Đào Nha + Hà Lan).
- **Trang 4:** biểu đồ đổi sang "theo mức phí".
- **Trang 5:** bộ lọc trang giá trị €30–100tr.

## Câu hỏi thầy dễ hỏi

- **"Sao bỏ 2015–2019?"** Thị trường thay đổi nhiều: giá tăng mạnh, rồi COVID. Số liệu 6 mùa gần nhất phản ánh đúng hơn điều CLB sẽ gặp hè này. Dữ liệu cũ vẫn còn trong model, bỏ bộ lọc là xem được.
- **"Thương vụ 2025/26 tính thành công kiểu gì?"** Chưa tính được, vì cần đủ 2 mùa thi đấu. Tỷ lệ thành công chỉ dựa trên thương vụ có mùa đầu tiên từ 2020/21 đến 2024/25.
- **"Cầu thủ đắt thành công hơn có phải vì CLB mua họ để đá chính?"** Đúng, đây là tương quan. Thông điệp là: tiền lớn nên dồn vào cầu thủ mà CLB thực sự định cho đá chính.
- **"Bundesliga cao vì CLB Đức mua lẫn nhau?"** Không. Riêng các CLB top không thuộc Đức mua từ Bundesliga cũng thành công 47,4% (38 thương vụ), so với 26,2% khi mua từ Premier League.
- **"Sao danh sách CLB top lại nhập tay?"** Danh sách được tính từ dữ liệu theo quy tắc rõ ràng. Nhập bằng Enter Data giúp ai cũng kiểm tra được.
- **Hạn chế:**
  - Nhóm €60–100tr chỉ có 28 thương vụ, ít hơn ngưỡng 30, nên con số 60,7% cần đọc thận trọng.
  - Định giá là ước tính của Transfermarkt.
  - Không có dữ liệu lương.
  - Điểm cầu thủ thiên về cầu thủ tấn công.

## Bạn làm

1. **Ctrl+S rồi đóng Power BI**, nhắn mình. Mình sẽ áp phần còn lại: bộ lọc 2020, danh sách CLB top mới, chữ trang 6.
2. Mở lại → **Refresh** (vì danh sách CLB top đổi) → Ctrl+S.
