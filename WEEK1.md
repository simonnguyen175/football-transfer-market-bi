# Tuần 1 – Khảo sát dữ liệu và chốt định nghĩa

**Mục tiêu cuối tuần:** cả nhóm hiểu dữ liệu đủ để không phải đổi ý ở tuần 2–3. Cụ thể có 5 sản phẩm:

| # | Sản phẩm | File |
|---|---|---|
| 1 | Dataset gốc đã tải, đặt đúng thư mục | `data/raw/*.csv` |
| 2 | Báo cáo chất lượng dữ liệu | `output/week1/data_quality_report.md` |
| 3 | Danh sách giải trong phạm vi | mục "Phạm vi" trong `PLAN.md` |
| 4 | Từ điển chỉ số đã chốt ngưỡng | mục "Từ điển chỉ số" trong doc/PLAN.md |
| 5 | Phác thảo 8 trang dashboard | `docs/wireframe.pptx` (hoặc ảnh vẽ tay) |

Việc 1–2 làm trước (ngày 1–2). Việc 3, 4, 5 làm song song (ngày 3–5): một người lo 3 + 4, người kia lo 5, rồi đổi chéo để review.

---

## Ngày 1 – Chuẩn bị môi trường và tải dữ liệu

### 1.1. Cấu trúc thư mục (cả hai dùng giống nhau)

```
Project/
├── data/
│   └── raw/            ← CSV gốc từ Kaggle (không sửa tay)
├── scripts/
│   └── profile_data.py ← script khảo sát (đã có)
├── output/week1/       ← kết quả khảo sát (script tự tạo)
├── docs/               ← wireframe, ảnh chụp cho slide
├── pbi/                ← file Power BI (.pbix hoặc thư mục PBIP)
├── PLAN.md
└── WEEK1.md
```

Đặt cả thư mục lên chỗ chung (Google Drive/OneDrive hoặc Git). **Chốt luôn hôm nay:** dùng `.pbix` + một người giữ file gốc, hay PBIP + Git. Nếu cả hai chưa quen Git thì chọn `.pbix`, đỡ mất thời gian.

### 1.2. Cài công cụ

- **Power BI Desktop** bản mới nhất (Microsoft Store), giao diện tiếng Anh để tên hàm DAX/M khớp tài liệu.
- **Python + pandas** (chỉ để chạy script khảo sát; không cần cho bài nộp).

### 1.3. Tải dataset

1. Vào https://www.kaggle.com/datasets/davidcariboo/player-scores → đăng nhập → **Download** (file zip vài trăm MB).
2. Giải nén vào `data/raw/`. Bảng cần dùng: `transfers`, `player_valuations`, `players`, `clubs`, `competitions`, `appearances`, `club_games`, `games`.
3. Các bảng `game_events`, `game_lineups`, `countries`, `national_teams` **không dùng**, xóa khỏi `data/raw/` để file nộp nhẹ hơn.
4. Ghi lại **ngày tải** và **phiên bản dataset** (Kaggle có ghi "Version N"). Dataset cập nhật hàng tuần, nên số liệu hai người phải lấy từ cùng một bản. Chỉ một người tải rồi chia sẻ, đừng mỗi người tải một lần.

---

## Ngày 2 – Chạy khảo sát và đọc kết quả

### 2.1. Chạy script

```powershell
cd D:\Study\Uni\BI\Project
python scripts/profile_data.py
```

Mở `output/week1/data_quality_report.md`. Báo cáo có 13 mục; mỗi mục dẫn đến một quyết định:

| Mục trong báo cáo | Câu hỏi cần trả lời | Ghi quyết định vào |
|---|---|---|
| 1. Kích thước bảng | Bảng nào nặng (appearances thường > 1 triệu dòng)? | Rủi ro "file chậm" → gộp appearances theo mùa ngay trong M |
| 2. Tỷ lệ trống | Cột nào trống > 20%? | Slide "Dữ liệu": ghi rõ cách xử lý từng cột |
| 3. FeeType | Bao nhiêu % thương vụ có phí thật? | Từ điển: "Thương vụ có phí" |
| 4. Mùa × loại phí | Mùa nào quá ít dữ liệu? | Chốt khoảng mùa (mặc định 2015/16–2025/26) |
| 5. Phân phối phí | Ngưỡng ngoại lai là bao nhiêu? | ETL: OutlierFlag |
| 6. Thiếu market value | Bao nhiêu thương vụ không tính được tỷ lệ phí/định giá? | Ghi chú trên trang 3 |
| 7. club_id lạ | % CLB không có trong bảng `clubs` | Mô hình: Dim_Club cần dòng "Ngoài phạm vi" |
| 8. Thương vụ theo giải | Giải nào bán nhiều có phí? | Phạm vi giải (ngày 3) |
| 9. Kỳ chuyển nhượng | Tỷ lệ hè/đông/khác | Từ điển: "Kỳ chuyển nhượng" |
| 10–13. Bảng khác | Khoảng thời gian có khớp với transfers không? | Chốt khoảng mùa chung |

### 2.2. Tự mở trong Power BI (để quen tay, cũng là ảnh cho slide)

Get Data → Text/CSV → `transfers.csv` → **Transform Data**. Bật **View → Column quality / Column distribution / Column profile** và đổi "Column profiling based on top 1000 rows" thành **entire data set** (góc dưới trái). Chụp màn hình cột `transfer_fee` cho slide "Dữ liệu".

### 2.3. Các điểm cần soi kỹ bằng mắt

- **Phí 0 và phí trống:** mở vài dòng mỗi loại, đối chiếu trên transfermarkt.com xem phí 0 có đúng là chuyển tự do không, hay lẫn cả cho mượn và hết hạn cho mượn. Nếu lẫn, cần thêm quy tắc lọc (ví dụ bỏ các dòng đi/đến cùng một cặp CLB trong vòng 1 năm).
- **CLB đặc biệt:** `to_club_name` kiểu "Retired", "Without Club", "Career break". Đây không phải thương vụ thật, cần loại ra.
- **Mùa:** `transfer_season` dạng "23/24". Kiểm tra thương vụ tháng 1 thuộc mùa nào (mùa đang đá, tức 23/24 với tháng 1/2024).
- **Tiền tệ:** đều là EUR, không cần quy đổi. Ghi rõ điều này trên slide.

---

## Ngày 3–4 – Chốt phạm vi và từ điển chỉ số

### 3.1. Phạm vi giải

- **Top 5 (cố định):** `GB1` (Premier League), `ES1` (LaLiga), `IT1` (Serie A), `L1` (Bundesliga), `FR1` (Ligue 1).
- **Giải xuất khẩu:** lấy từ mục 8 của báo cáo. Chọn các giải ngoài Top 5 có **≥ 30 thương vụ bán ra có phí** trong khoảng mùa đã chốt. Ứng viên thường gặp: `PO1` (Bồ Đào Nha), `NL1` (Hà Lan), `BE1` (Bỉ), `TR1`, `SC1`, `GR1`, `DK1`, `RU1`, `UKR1`. **Lấy theo số liệu thật, không theo danh sách này.**
- Các giải còn lại gộp vào nhóm **"Khác"**, không bỏ đi, vì vẫn cần để tính dòng tiền.
- Ghi kết quả thành một bảng nhỏ: `competition_id | Tên giải | LeagueTier (Top 5 / Xuất khẩu / Khác)`. Bảng này sẽ thành cột LeagueTier ở tuần 2.

### 3.2. Từ điển chỉ số: chốt từng dòng

Đi lần lượt từng dòng trong bảng "Từ điển chỉ số" của PLAN.md. Với mỗi dòng phải trả lời được: **lấy từ cột nào, ở bảng nào, xử lý trường hợp thiếu ra sao.** Những chỗ dễ bị mơ hồ nhất:

| Chỉ số | Điểm cần chốt thêm |
|---|---|
| Thương vụ thành công | "Số phút của CLB" = số trận CLB đá trong mùa × 90 (đếm từ `club_games` + `games`). Chỉ tính giải VĐQG hay cả cúp? → khuyên **chỉ VĐQG** cho đơn giản. "2 mùa đầu" = mùa đến + mùa kế tiếp. Thương vụ mùa 2024/25 trở đi chưa đủ 2 mùa → **loại khỏi mẫu**, ghi rõ. |
| Market value tăng sau 2 mùa | So giá trị gần nhất trước ngày chuyển với giá trị gần nhất sau 2 năm, cả hai lấy từ `player_valuations`. |
| Lãi bán lại | Lần bán kế tiếp = thương vụ tiếp theo của cùng `player_id` có `from_club_id` = CLB đã mua. Bỏ qua nếu một trong hai phí trống hoặc bằng 0. |
| Tuổi lúc chuyển | `transfer_date − date_of_birth`, làm tròn xuống. Nhóm tuổi: ≤ 20, 21–24, 25–28, ≥ 29. |
| Vị trí | Dùng cột `position` sẵn có (Goalkeeper / Defender / Midfield / Attack); bỏ "Missing". |
| Net spend | Chỉ tính thương vụ có phí. Gán mùa theo `transfer_season`. |
| Ngoại lai | Dùng ngưỡng ở mục 5 báo cáo (Q3 + 3×IQR) hoặc một con số tròn (ví dụ > 80 triệu €). Chọn một ngưỡng và giải thích lý do. |
| Bị định giá thấp | Ngưỡng 30% là tạm; giữ nguyên đến tuần 5 rồi xem danh sách ra có hợp lý không. |

Ghi mọi quyết định vào doc (claude.ai) để cả hai cùng thấy, rồi nhắn mình "sync lại" để cập nhật PLAN.md.

---

## Ngày 3–5 (song song) – Phác thảo 8 trang dashboard

Mỗi trang vẽ trên một slide PowerPoint (hình chữ nhật thay cho visual là đủ). Mỗi trang cần ghi **câu hỏi trả lời → thẻ KPI → visual chính → slicer**. Gợi ý ban đầu:

| Trang | Câu hỏi | Thẻ KPI | Visual chính | Slicer |
|---|---|---|---|---|
| 1. Tổng quan thị trường | Thị trường lớn thế nào, tăng nhanh ra sao? | Tổng chi, Số thương vụ, Phí trung vị, % tăng so với mùa trước | Cột chồng chi tiêu theo mùa × LeagueTier; đường phí trung vị theo mùa | Mùa, Giải |
| 2. Dòng tiền giữa các giải | Tiền chảy từ đâu sang đâu? | Giải mua ròng lớn nhất, Giải bán ròng lớn nhất | Ma trận giải bán × giải mua; cột net spend theo giải; (tùy chọn) Sankey | Mùa |
| 3. Chợ giá rẻ & thời điểm mua | Mua ở đâu, lúc nào thì rẻ? | Tỷ lệ phí/định giá trung vị: hè vs đông | Scatter giải nguồn (x = tỷ lệ phí/định giá, y = tỷ lệ thành công, size = số thương vụ); cột hè/đông | Nhóm tuổi, Vị trí |
| 4. Hiệu quả CLB | Chi nhiều có thắng nhiều? | Điểm / triệu € net spend | Scatter CLB (x = net spend, y = điểm); bảng top/bottom CLB | Giải, Mùa |
| 5. Thương vụ thành công | Loại thương vụ nào hay thành công? | Tỷ lệ thành công, Lãi bán lại trung vị | Cột tỷ lệ thành công theo nhóm tuổi / giải nguồn / mức phí | Vị trí |
| 6. Vòng đời giá trị | Giá trị đỉnh ở tuổi nào, khi nào nên bán? | Tuổi đỉnh trung vị theo vị trí | Đường market value trung vị theo tuổi, mỗi vị trí một đường | Vị trí, LeagueTier |
| 7. Tìm cầu thủ | Nên mua ai với ngân sách X? | Số cầu thủ thỏa điều kiện | Bảng xếp hạng theo điểm chấm; scatter giá trị vs điểm | Ngân sách, Vị trí, Tuổi |
| 8. Khuyến nghị | Nên làm gì? | – | 4–5 thẻ khuyến nghị, mỗi thẻ có nút sang trang chứng minh | – |

Quy ước bố cục chung: tiêu đề trang ở trên cùng (viết dạng câu hỏi), hàng thẻ KPI ngay dưới, slicer cột trái, visual chính ở giữa. Chọn luôn **một theme màu** (View → Themes) để dùng cho cả 8 trang.

---

## Ngày 5 – Buổi họp chốt tuần (45–60 phút)

Chương trình:

1. **(10′)** Đi qua báo cáo chất lượng dữ liệu, thống nhất 3–5 con số sẽ đưa lên slide "Dữ liệu".
2. **(15′)** Đọc to từng dòng từ điển chỉ số. Ai còn thấy mơ hồ thì sửa ngay.
3. **(10′)** Chốt danh sách giải và khoảng mùa.
4. **(15′)** Duyệt wireframe: mỗi trang có trả lời đúng câu hỏi không, có visual nào chưa có measure tương ứng không.
5. **(5′)** Chia việc ETL tuần 2 (ai nhận bảng nào), tick các mục đã xong trong doc.

### Checklist trước khi sang tuần 2

- [ ] `data/raw/` có đủ 8 CSV; ghi phiên bản dataset và ngày tải.
- [ ] Có `output/week1/data_quality_report.md`; đã chụp màn hình Column profile cho slide.
- [ ] Đã quyết định cách xử lý: phí 0, phí trống, cho mượn, CLB "Retired/Without Club", club_id lạ.
- [ ] Có bảng `competition_id → LeagueTier`.
- [ ] Từ điển chỉ số: mọi dòng đều có cột nguồn + cách xử lý thiếu dữ liệu + ngưỡng.
- [ ] Wireframe 8 trang, mỗi trang có câu hỏi + KPI + visual + slicer.
- [ ] Đã chọn `.pbix` hay PBIP + Git.
