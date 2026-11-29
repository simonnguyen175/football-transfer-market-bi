# Phân công chi tiết – Football Transfer Market Intelligence

> Bản sao local của doc: https://claude.ai/artifact/3L35XLx4k9RufgAiEvAP5f (đồng bộ ngày 2026-11-15, rev 39).
> Doc trên claude.ai là bản gốc; sửa ở đó rồi sync lại file này.

## Tổng quan

Nhóm 2 người cùng làm toàn bộ project trong 8 tuần, chỉ chia phần khi thuyết trình. Đầu ra là 7 trang dashboard và 1 trang khuyến nghị. Nộp gồm: file Power BI, dataset và slide PDF.

Theo barem, project chỉ dùng kiến thức bài thực hành bị chặn ở 5 điểm. Có dashboard mà thiếu khuyến nghị hợp lý bị chặn ở 7 điểm. Vì vậy hai trọng tâm để vượt mốc là: ETL bằng M phức tạp hơn bài thực hành, và 4–5 khuyến nghị có số liệu chứng minh. Học máy là điểm cộng nhưng tạm gác lại; trang 7 dùng điểm chấm cầu thủ tính bằng DAX.

Cách làm việc chung:

- **Cùng làm, không chia việc cố định.** Ai rảnh nhận việc tiếp theo trong Danh sách công việc và tick khi xong.
- **Một file .pbix gốc.** Chỉ một người sửa file tại một thời điểm; người kia làm trên bản sao rồi ghép lại, hoặc dùng định dạng PBIP + Git.
- **Chia phần ở khâu thuyết trình.** Mỗi người nắm sâu phần mình trình bày nhưng vẫn phải trả lời được câu hỏi về toàn bài.

## Tiến độ theo tuần

Dự án chạy 8 tuần với 4 mốc; mốc then chốt là mô hình dữ liệu xong vào cuối tuần 3, vì mọi trang dashboard đều dựa vào nó.

Nếu mốc tuần 3 trễ, làm trước trang 1–3 trên mô hình tạm rồi ghép sau (xem mục Rủi ro). Lịch chấm đi theo danh sách lớp, nên đếm ngược 8 tuần từ ngày nhóm được chấm.

## Danh sách công việc

Có 6 giai đoạn, làm theo thứ tự; việc trong cùng giai đoạn làm song song được.

### 1. Khảo sát và chốt định nghĩa (tuần 1)

- [ ] Tải bộ transfermarkt-datasets từ Kaggle (https://www.kaggle.com/datasets/davidcariboo/player-scores); ghi số dòng, số cột của 7 bảng: transfers, player_valuations, players, clubs, competitions, appearances, club_games.
- [ ] Lập bảng chất lượng dữ liệu: tỷ lệ trống của transfer_fee, market_value, date_of_birth, contract_expiration_date.
- [ ] Chốt danh sách giải trong phạm vi: 5 giải hàng đầu và các giải xuất khẩu.
- [ ] Chốt từ điển chỉ số (mục Từ điển chỉ số và quy ước).
- [ ] Phác thảo bố cục 8 trang dashboard: mỗi trang ghi câu hỏi trả lời, thẻ KPI, visual chính.

### 2. ETL bằng M (tuần 2–3)

- [ ] Lọc giai đoạn 2015/16–2025/26 và các giải trong phạm vi.
- [ ] Chuẩn hóa mùa: "25/26" thành SeasonYear = 2025.
- [ ] TransferWindow: hè (tháng 6–9), đông (tháng 12–2), khác.
- [ ] FeeType: Có phí / Tự do (phí = 0) / Không công bố (phí trống).
- [ ] FeeToValueRatio = phí / market value lúc chuyển; OutlierFlag cho thương vụ siêu đắt (đánh dấu, không xóa).
- [ ] LeagueTier cho giải bán và giải mua; Position chuẩn hóa 4 nhóm.
- [ ] AgeAtTransfer, AgeGroup, ContractMonthsLeft.
- [ ] Bảng phút thi đấu cầu thủ × CLB × mùa: Group By bảng appearances.
- [ ] SuccessFlag: Merge với phút thi đấu 2 mùa sau khi đến.
- [ ] ResaleProfit: Merge bảng transfers với chính nó theo player_id để tìm lần bán kế tiếp.
- [ ] Fact_ClubSeason từ club_games: điểm, bàn thắng, bàn thua, thứ hạng.
- [ ] Chụp ảnh các bước Applied Steps quan trọng cho slide.

### 3. Mô hình dữ liệu (tuần 3)

- [ ] Fact: Fact_Transfers, Fact_Valuations, Fact_Appearances, Fact_ClubSeason.
- [ ] Dim dùng chung: Dim_Player, Dim_Club, Dim_Competition, Dim_Date, Dim_Season.
- [ ] Fact_Transfers nối 2 lần tới Dim_Club: CLB mua (active), CLB bán (inactive, dùng USERELATIONSHIP).
- [ ] Bảng _Measures, ẩn cột khóa; chụp sơ đồ mô hình.

### 4. DAX và dashboard (tuần 4–6)

- [ ] Measure thị trường: Tổng chi, Tổng thu, Số thương vụ, Phí trung vị, Tỷ lệ phí/định giá, Tăng trưởng chi tiêu so với mùa trước.
- [ ] Measure hiệu quả: Net Spend, Điểm trên mỗi triệu € net spend, Tỷ lệ thành công, Lãi bán lại trung bình, % tân binh đá chính, Tuổi đạt đỉnh giá trị.
- [ ] Trang 1 Tổng quan thị trường.
- [ ] Trang 2 Dòng tiền giữa các giải.
- [ ] Trang 3 Chợ giá rẻ & thời điểm mua.
- [ ] Trang 4 Hiệu quả CLB.
- [ ] Trang 5 Thương vụ thành công.
- [ ] Trang 6 Vòng đời giá trị.
- [ ] Trang 7 Tìm cầu thủ: slicer ngân sách, vị trí, tuổi; bảng xếp hạng theo điểm chấm ở giai đoạn 5.
- [ ] Đối chiếu chéo: chọn 3–5 thương vụ cụ thể, dò tay với dữ liệu gốc.

### 5. Điểm chấm cầu thủ bằng DAX (tuần 5–6)

- [ ] Giá trị chuẩn = trung vị market value của nhóm cùng tuổi, vị trí, nhóm giải.
- [ ] Chênh lệch định giá = giá trị chuẩn / giá trị hiện tại (lớn hơn 1 là đang rẻ).
- [ ] Điểm tổng hợp = chênh lệch định giá + tỷ lệ phút thi đấu + (bàn thắng + kiến tạo)/90 + điểm cộng nếu hợp đồng còn dưới 18 tháng; trọng số do nhóm chọn và giải thích trên slide.
- [ ] Xếp hạng riêng theo từng vị trí, vì thống kê thiên về cầu thủ tấn công.

### 6. Khuyến nghị, slide, bảo vệ (tuần 7–8)

- [ ] Trang 8 Khuyến nghị và slide (mục Khuyến nghị và tập bảo vệ).
- [ ] Đi hết checklist ở mục Sản phẩm nộp trước khi nộp.

## Khuyến nghị và tập bảo vệ

Trang khuyến nghị là phần quyết định vượt mốc 7 điểm; trong slide của cả hai project mẫu đều không có trang này.

- [ ] Liệt kê 8–10 khuyến nghị ứng viên từ trang 1–7; chọn 4–5 cái có số liệu mạnh nhất.
- [ ] Mỗi khuyến nghị theo khung: hành động cụ thể + con số chứng minh + trang dashboard chứa con số đó.
- [ ] Ví dụ khung: "Ưu tiên mua cầu thủ 21–24 tuổi từ giải X trong kỳ hè, vì nhóm này có tỷ lệ thành công Y% và chỉ trả Z lần định giá."
- [ ] Ít nhất 1 khuyến nghị dùng danh sách mục tiêu ở trang 7 Tìm cầu thủ.
- [ ] Trên Power BI, dùng bookmark hoặc nút điều hướng để từ mỗi khuyến nghị nhảy sang trang chứng minh.
- [ ] Chạy thử toàn bài ít nhất 2 lần, bấm giờ.
- [ ] Mỗi người đặt 5 câu hỏi về phần người kia trình bày và trả lời thử.
- [ ] Chuẩn bị sẵn câu trả lời: vì sao chọn constellation, vì sao phí trống khác phí 0, USERELATIONSHIP dùng ở đâu, trọng số điểm chấm cầu thủ lấy từ đâu.

## Phân chia phần thuyết trình

Thành viên 1 trình bày bài toán và phần dữ liệu; Thành viên 2 trình bày phân tích, điểm chấm cầu thủ và khuyến nghị. Thời lượng giả định 15 phút, mỗi người khoảng 7,5 phút.

| # | Slide | Người trình bày | Thời lượng (phút) |
|---|---|---|---|
| 1 | Bối cảnh và bài toán | Thành viên 1 | 1,5 |
| 2 | Dữ liệu và phạm vi | Thành viên 1 | 1 |
| 3 | Luồng xử lý (nguồn → Power Query → mô hình → dashboard) | Thành viên 1 | 0,5 |
| 4 | ETL và feature engineering: mỗi cột mới kèm cách tính và lý do | Thành viên 1 | 2 |
| 5 | Mô hình constellation | Thành viên 1 | 1 |
| 6 | Dashboard trang 1–3: thị trường, dòng tiền, chợ giá rẻ | Thành viên 1 | 1,5 |
| 7 | Các measure DAX chính kèm công thức | Thành viên 2 | 1 |
| 8 | Dashboard trang 4–6: hiệu quả CLB, thương vụ thành công, vòng đời giá trị | Thành viên 2 | 2 |
| 9 | Trang 7 Tìm cầu thủ và điểm chấm cầu thủ | Thành viên 2 | 2 |
| 10 | Khuyến nghị | Thành viên 2 | 2 |
| 11 | Hạn chế và kết luận | Thành viên 2 | 0,5 |

Khi hỏi đáp, ai trình bày phần nào trả lời trước phần đó, người kia bổ sung.

## Từ điển chỉ số và quy ước

Các định nghĩa dưới đây phải chốt xong trong tuần 1; ngưỡng là đề xuất ban đầu, nhóm có thể sửa nhưng phải sửa ở đây trước.

| Chỉ số | Định nghĩa |
|---|---|
| Thương vụ có phí | transfer_fee > 0; phí trống = không công bố, loại khỏi phân tích phí |
| Tỷ lệ phí/định giá | Phí / market value tại thời điểm chuyển; dùng trung vị, không dùng trung bình |
| Kỳ chuyển nhượng | Hè: tháng 6–9; Đông: tháng 12–2 |
| Chợ giá rẻ | Giải nguồn có tỷ lệ phí/định giá trung vị thấp hơn mặt bằng và tỷ lệ thành công cao hơn mặt bằng |
| Thương vụ thành công | Cầu thủ chơi ≥ 50% số phút của CLB trong 2 mùa đầu, hoặc market value tăng sau 2 mùa |
| Lãi bán lại | Phí bán ra − phí mua vào; chỉ tính khi cả hai phí đều công bố |
| Net spend | Tổng chi mua − tổng thu bán của một CLB trong mùa |
| Ngưỡng mẫu tối thiểu | Một nhóm cần ≥ 30 thương vụ mới đưa vào so sánh |
| Bị định giá thấp | Giá trị chuẩn của nhóm cùng tuổi, vị trí, nhóm giải cao hơn market value hiện tại từ 30% trở lên |

Quy ước làm việc chung:

- **Tiền tệ:** EUR, hiển thị đơn vị triệu € trên mọi visual.
- **Tên measure:** tiếng Việt, đặt trong bảng _Measures, chia thư mục theo trang (ví dụ "1. Tổng quan").
- **Tên bảng:** tiền tố Fact_ và Dim_; cột tự tạo viết kiểu PascalCase (AgeAtTransfer).
- **File Power BI:** một người giữ file gốc; người kia làm trên bản sao rồi ghép vào, hoặc dùng định dạng PBIP + Git. Không bao giờ hai người cùng sửa một file .pbix.
- **Đối chiếu số liệu:** họp ngắn 2 lần/tuần; cùng một chỉ số xuất hiện ở hai trang thì phải ra cùng một con số.
- **Giao diện:** cùng một theme màu, cùng vị trí slicer và thẻ KPI trên mọi trang.

## Sản phẩm nộp và tiêu chí hoàn thành

Nộp 3 thứ theo yêu cầu: file project, dataset, slide PDF hoặc PowerPoint. Trước khi nộp, cả hai cùng đi hết danh sách này.

- [ ] File .pbix mở được trên máy khác, không lỗi đường dẫn nguồn (đổi nguồn sang thư mục tương đối hoặc tham số).
- [ ] Thư mục dataset gồm các file CSV gốc đã dùng.
- [ ] Power Query có từ 10 bước biến đổi trở lên ngoài lọc và đổi kiểu, có Merge và Group By.
- [ ] Mô hình constellation có ít nhất 3 bảng fact dùng chung dimension, có một quan hệ inactive dùng qua USERELATIONSHIP.
- [ ] Có ít nhất 20 measure DAX, mỗi measure đều được dùng trên một trang.
- [ ] Đủ 8 trang dashboard, mỗi trang có tiêu đề là câu hỏi nó trả lời.
- [ ] 4–5 khuyến nghị, mỗi cái có con số và tên trang chứng minh.
- [ ] Slide có ảnh mô hình, ảnh các bước ETL, công thức DAX chính, ảnh từng trang dashboard.
- [ ] Slide có mục hạn chế: market value là ước tính, không có dữ liệu lương, thống kê thiên về cầu thủ tấn công.

## Rủi ro và cách xử lý

Rủi ro lớn nhất là trễ mô hình ở tuần 3, vì mọi phần DAX và dashboard phụ thuộc vào nó.

| Rủi ro | Dấu hiệu | Cách xử lý |
|---|---|---|
| Mô hình trễ quá tuần 3 | Chưa có quan hệ chạy được vào cuối tuần 3 | Làm trước trang 1–3 trên mô hình tạm, ghép lại sau |
| Dữ liệu phí trống quá nhiều ở một số giải | Dưới 30 thương vụ có phí trong một nhóm | Gộp giải vào nhóm lớn hơn, ghi rõ trên slide |
| Bảng lãi bán lại quá ít dòng | Ít cầu thủ có cả phí mua và phí bán | Thêm chỉ số thay thế: thay đổi market value sau 2 mùa |
| File .pbix chậm hoặc nặng | Làm mới dữ liệu quá vài phút | Bỏ cột không dùng, gộp appearances theo mùa ngay trong M |
| Hai trang ra hai con số khác nhau | Cùng chỉ số, khác kết quả | Sửa theo từ điển chỉ số, không sửa tại visual |
| Khuyến nghị chung chung | Không gắn được con số cụ thể | Bỏ khuyến nghị đó, chỉ giữ cái có số liệu |
| Lịch chấm sớm hơn dự kiến | Nhóm nằm đầu danh sách lớp | Lùi các mốc ở mục Tiến độ cho khớp; có thể đổi lượt chấm nếu nhóm khác đồng ý |
| Điểm chấm cầu thủ bị lệch | Top danh sách toàn tiền đạo, hậu vệ và thủ môn điểm thấp bất thường | Xếp hạng riêng theo từng vị trí; nêu hạn chế trên slide |
