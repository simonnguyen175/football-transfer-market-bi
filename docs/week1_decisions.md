# Tuần 1 – Kết quả khảo sát và đề xuất chốt

> Dữ liệu tải ngày 2026-11-22 (xem `data/raw/DOWNLOADED_ON.txt`). Số liệu chi tiết: `output/week1/data_quality_report.md`.
> Trạng thái: **ĐÃ CHỐT** (nhóm duyệt ngày 2026-11-22).

## 1. Con số chính (dùng cho slide "Dữ liệu")

| Bảng | Số dòng | Ghi chú |
|---|---|---|
| transfers | 175.165 | 1993–2028; 35% phí trống, 55% phí = 0, chỉ **10% có phí** |
| player_valuations | 656.301 | 41.528 cầu thủ, trung bình 15,8 lần định giá/người |
| players | 50.149 | 37% thiếu hạn hợp đồng, 0,1% thiếu ngày sinh |
| appearances | 1.894.350 | 2012-07 → 2026-06, nặng nhất (≈ 200 MB) |
| club_games / games | 177.916 / 88.958 | |
| clubs / competitions | 796 / 65 | |

Trong phạm vi 2015/16–2025/26: **145.353 thương vụ**, trong đó 15.645 có phí, 82.402 phí = 0, 47.306 phí trống.

## 2. Phát hiện quan trọng → quyết định đề xuất

### 2.1. Chỉ 14 giải có đủ dữ liệu trận đấu từ 2012, 17 giải còn lại chỉ có từ 2024

`games` có 31 giải VĐQG, nhưng 17 giải (Brazil, Argentina, MLS, Saudi…) chỉ có mùa 2024–2025. Nghĩa là với các giải này **không tính được** phút thi đấu, tỷ lệ thành công hay thứ hạng CLB cho các mùa trước 2024.

**Đề xuất phạm vi = 14 giải có lịch sử đầy đủ:**

| LeagueTier | competition_id | Bán ra có phí (15/16–25/26) |
|---|---|---|
| Top 5 | GB1, ES1, IT1, L1, FR1 | 537–832 mỗi giải |
| Giải xuất khẩu | PO1, NL1, BE1, DK1, RU1, TR1, UKR1, GR1, SC1 | 129–497 mỗi giải (tất cả ≥ 30 ✔) |
| Khác | mọi CLB/giải còn lại | giữ lại để tính dòng tiền, không phân tích sâu |

→ Mỗi giải đều vượt ngưỡng mẫu tối thiểu 30, nên có thể so sánh **từng giải** chứ không cần gộp.

### 2.2. Không dùng `clubs.domestic_competition_id` để xác định giải lúc chuyển

- Cột này là giải **hiện tại** của CLB (CLB xuống hạng thì giải bị sai cho các mùa cũ).
- 53–63% club_id trong transfers không có trong bảng `clubs` (CLB ở giải không được theo dõi).

**Đề xuất:** dựng bảng **Club × Mùa → Giải** từ `club_games` Merge `games` (lọc `competition_type = domestic_league`, Group By club_id + season, lấy giải CLB đá nhiều trận nhất). Sau đó:
- Giải CLB mua = giải của CLB mua **ở mùa chuyển đến**.
- Giải CLB bán = giải của CLB bán **ở mùa trước đó** (kỳ hè); với kỳ đông thì lấy **cùng mùa**, vì CLB bán đang đá mùa đó (bổ sung khi viết ETL tuần 2).
- Không khớp → LeagueTier = "Khác".

Thử nghiệm: xác định được giải mua cho 62% và giải bán cho 44% thương vụ có phí. Phần còn lại đúng là CLB ngoài 31 giải được theo dõi.
Đây là một bước Merge + Group By "đắt giá" để đưa lên slide ETL.

### 2.3. Phí = 0 lẫn rất nhiều cho mượn và hết hạn cho mượn

Dataset **không có cột đánh dấu cho mượn**. Trong 82.402 thương vụ phí = 0, có **28.506 (35%)** quay về CLB cũ trong vòng 400 ngày, đúng dấu hiệu của cho mượn.

**Đề xuất:**
- Thêm cột `IsLoanLike`: thương vụ phí = 0 mà cầu thủ quay về CLB gốc trong ≤ 400 ngày. Lượt về chỉ được đánh dấu khi **phí lượt về cũng = 0 hoặc trống**. Cột này cũng là một bước Merge transfers với chính nó, tốt cho điểm ETL.
- Lý do của điều kiện trên (kiểm tra 2026-11-22): có 2.010 lượt về **có phí** (tổng 8,6 tỷ €), phần lớn diễn ra ≤ 7 ngày sau một dòng phí 0. Đây là mẫu "hết hạn mượn → mua đứt", ví dụ Chiesa (Juventus → Fiorentina 0 € ngày 30/6/2022, rồi Fiorentina → Juventus 44,6 tr € ngày 1/7/2022) hay Xavi Simons (Leipzig → PSG 0 €, rồi PSG → Leipzig 50 tr € ngày hôm sau). Dòng phí 0 là "End of loan", nên đánh dấu là đúng; còn lượt mua đứt là thương vụ thật, phải giữ trong phân tích phí.
- **Dataset không ghi phí mượn.** 28.499 lượt cho mượn đều ghi phí 0, kể cả các vụ báo chí đưa tin có phí mượn (ví dụ Lukaku sang Inter 2022). Chỉ có 386 lượt có phí mà sau đó cầu thủ quay về CLB cũ, và các lượt này gần như toàn là kiểu **mua đứt rồi cho mượn lại ngay** (Pulisic, Saliba, Pedri, Mamardashvili). Vì vậy dòng có phí luôn được coi là mua đứt. → Ghi vào phần **Hạn chế**: tổng chi tiêu thấp hơn thực tế một chút vì thiếu phí mượn.
- Chưa đối chiếu được trên transfermarkt.com (web quá tải, chặn truy cập tự động). Các ví dụ khớp mẫu cho mượn rõ ràng: Osimhen (Napoli ⇄ Galatasaray 2024/25), Lukaku (Chelsea ⇄ Inter 2022/23), Cancelo (Man City ⇄ Bayern 1–6/2023).
- Phân tích **phí** chỉ dùng thương vụ có phí (như đã chốt).
- Phân tích **tự do** chỉ dùng phí = 0 và `IsLoanLike = false`.

### 2.4. Dòng cần loại bỏ

| Điều kiện | Số dòng (toàn bộ) | Lý do |
|---|---|---|
| `transfer_date` > ngày tải dữ liệu | vài trăm (có cả năm 2028, 2030) | Thương vụ tương lai hoặc thỏa thuận trước, chưa xảy ra |
| `to_club_name` ∈ {Without Club, Retired, Unknown} | ≈ 4.200 | Không phải thương vụ giữa hai CLB |
| `transfer_season` ngoài 15/16–25/26 | ≈ 29.800 | Ngoài phạm vi; mùa 26/27 mới bắt đầu, chưa đủ dữ liệu |

Đội trẻ và đội B (U19, U21, "Benfica B"…): **giữ lại** nhưng gắn cờ `IsYouthMove`. Các thương vụ này thường có phí = 0, nên ít ảnh hưởng đến phân tích phí.

### 2.5. Ngưỡng ngoại lai: dùng ≥ 50 triệu € (P99), không dùng IQR

Phí lệch phải rất mạnh (trung vị 1,5 tr €, lớn nhất 222 tr €). Quy tắc Q3 + 3×IQR cho ngưỡng 16,8 tr €, gắn cờ tới 7% thương vụ, nghĩa là coi cả các vụ mua bình thường của Premier League là ngoại lai.
**Đề xuất:** `OutlierFlag = transfer_fee ≥ 50.000.000` (đúng bằng P99, 158 thương vụ trong phạm vi). Con số tròn, dễ giải thích khi bảo vệ.

### 2.6. Khung thời gian cho "thương vụ thành công"

- `appearances` có đến hết mùa 2025/26, nên thương vụ đến **mùa 2024/25 trở về trước** có đủ 2 mùa để xét.
- Mẫu cho chỉ số thành công = 2015/16–2024/25, **chỉ với CLB mua thuộc 14 giải** (vì cần số phút của CLB).
- Thương vụ mùa 2025/26 vẫn dùng cho phân tích phí, dòng tiền, nhưng không xét thành công.

### 2.7. Các quy ước đã kiểm chứng bằng dữ liệu

- **Mùa:** thương vụ tháng 1/2026 có `transfer_season = 25/26`, tức là mùa đang đá. Vậy chỉ cần `SeasonYear = 2000 + 2 ký tự đầu`.
- **Kỳ chuyển nhượng:** Hè 64%, Đông 29%, Khác 7% → quy tắc tháng 6–9 / 12–2 hợp lý.
- **Vị trí:** đã có sẵn 4 nhóm (Defender, Midfield, Attack, Goalkeeper); loại 586 cầu thủ "Missing".
- **Tiền tệ:** tất cả là EUR.
- **own_position** trong club_games trống 28,5% (trận cúp) → thứ hạng chỉ lấy từ trận VĐQG.
- **Hạn hợp đồng** trống 37% → điểm cộng "hợp đồng < 18 tháng" chỉ áp dụng khi có dữ liệu; ghi rõ trong phần hạn chế.

## 3. Những gì cần người làm (không tự động được)

- [ ] Mở 5–10 dòng phí = 0 có `IsLoanLike` trên transfermarkt.com để xác nhận đúng là cho mượn.
- [ ] Chụp màn hình Column profile của `transfers` trong Power Query (cho slide "Dữ liệu").
- [ ] Họp duyệt các đề xuất 2.1–2.6, sửa từ điển chỉ số trong doc theo kết quả.
- [ ] Vẽ wireframe 8 trang (gợi ý trong WEEK1.md).
