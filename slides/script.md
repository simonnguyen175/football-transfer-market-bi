# Script thuyết trình: Chi tiêu tối ưu trong chuyển nhượng cầu thủ cho các câu lạc bộ top

Tổng thời gian khoảng 14–15 phút. Thành viên 1 (TV1): slide 1–11, khoảng 7 phút. Thành viên 2 (TV2): slide 12–19, khoảng 7 phút.
Số liệu lấy từ dashboard khi chưa chọn slicer. Chữ **in đậm** là con số nên nhấn giọng.

---

## TV1

### Slide 1. Trang bìa (~20 giây)
Chúng em xin chào thầy cô và các bạn. Đề tài của nhóm em là **"Chi tiêu tối ưu trong chuyển nhượng cầu thủ cho các câu lạc bộ top"**, phân tích thị trường chuyển nhượng 6 mùa, từ 2020/21 đến 2025/26, bằng Power BI.
Em là [tên], sẽ trình bày bối cảnh, dữ liệu, quy trình ETL, mô hình và 3 trang dashboard đầu. Bạn [tên] sẽ trình bày các trang còn lại và khuyến nghị.

### Slide 2. Bối cảnh (~60 giây)
Trước hết, một câu hỏi: **tiền có mua được thành công không?**
- Chi tiêu chuyển nhượng liên tục phá kỷ lục. Hè 2025, các CLB Premier League chi khoảng **3 tỷ bảng**, vượt kỷ lục 2,36 tỷ của hè 2023.
- Nhưng chi nhiều chưa chắc thắng. Chelsea chi hơn 1 tỷ bảng trong khoảng 2 năm mà mùa 2022/23 chỉ xếp **thứ 12**. Man Utd chi hơn 1 tỷ bảng sau thời Ferguson mà không vô địch Ngoại hạng Anh lần nào.
- Luật tài chính ngày càng chặt: từ mùa 2025/26, UEFA giới hạn chi phí đội hình ở **70% doanh thu**, và Chelsea, Aston Villa, Newcastle đã bị phạt.
- Trong khi đó, những CLB làm tốt đã tuyển người bằng dữ liệu, ví dụ Liverpool dùng dữ liệu để chọn mua Salah năm 2017.

Thách thức đặt ra là chọn đúng người, trả đúng giá trong giới hạn tài chính. Vì vậy cần một hệ thống dữ liệu hỗ trợ quyết định chuyển nhượng, thay vì dựa vào cảm tính.

### Slide 3. Dữ liệu (~40 giây)
Nhóm em dùng bộ dữ liệu Transfermarkt trên Kaggle, gồm 8 bảng CSV: **175 nghìn thương vụ**, 50 nghìn cầu thủ, 656 nghìn lần định giá và 1,9 triệu lượt ra sân.
Phạm vi phân tích là 6 mùa gần nhất, tập trung vào **20 CLB top**: 4 CLB nhiều điểm nhất ở mỗi giải trong Top 5 châu Âu, tính trên cả 6 mùa.
Người dùng báo cáo là **giám đốc thể thao của một CLB top**.

### Slide 4. Bài toán (~40 giây)
Từ đó, bài toán của nhóm là chi tiền chuyển nhượng thế nào cho tối ưu. Bài toán chia thành 3 câu hỏi:
1. **Chọn ai?** Đặc điểm nào của cầu thủ báo trước một thương vụ thành công.
2. **Chi thế nào?** Mức phí, độ tuổi, thời điểm nào thì đáng tiền.
3. **Hè này mua ai?** Danh sách cầu thủ thỏa mọi quy tắc trên.

Nhóm định nghĩa **thành công** là tân binh đá ít nhất 50% số phút VĐQG trong 2 mùa đầu, tức là trở thành trụ cột. Ba chỉ số chính là:
- **Success Rate**: mua trúng hay không.
- **Fee to Value**: trả đắt hay rẻ so với định giá.
- **Points per €m**: tiền có ra điểm không.

### Slide 5. Dữ liệu thô (~30 giây)
Đây là 8 bảng gốc. Bảng chính là transfers, chứa các thương vụ. Ngoài ra có lịch sử định giá, số phút ra sân từng trận, và kết quả trận đấu để tính điểm của CLB mỗi mùa.
Có 2 vấn đề cần lưu ý:
- Chỉ 14 giải có dữ liệu trận đấu đầy đủ.
- Bảng clubs chỉ ghi giải **hiện tại** của CLB, nên giải đấu theo từng mùa phải suy ra từ bảng trận đấu.

### Slide 6. Làm sạch dữ liệu (~45 giây)
Bước làm sạch có 5 việc chính, tất cả làm bằng giao diện Power Query:
- Bỏ các thương vụ có ngày trong tương lai và các "CLB giả" như Without Club, Retired. Số dòng còn lại từ 175 nghìn xuống **142 nghìn**.
- Phân biệt phí **trống** (không công bố) với phí **0** (chuyển tự do). Nếu gộp hai loại này, phí trung bình sẽ sai.
- Dữ liệu không có cột cho mượn, nên nhóm coi thương vụ phí 0 mà cầu thủ quay về CLB cũ trong vòng 400 ngày là cho mượn.
- Giải đấu của CLB được tra theo đúng mùa chuyển nhượng.
- Phí từ 50 triệu euro trở lên chỉ được **đánh dấu** là ngoại lai, không xóa, vì đó là thương vụ thật.

### Slide 7. Biến đổi dữ liệu (~45 giây)
Sau khi làm sạch, nhóm tạo thêm các cột phục vụ phân tích:
- **Fact_Transfers**: loại phí, nhóm tuổi, cờ cho mượn, và quan trọng nhất là **SuccessFlag**, tức có thành trụ cột hay không. Ngoài ra có **PrevSeasonRole**, tức mùa trước cầu thủ đá bao nhiêu phần trăm số phút, và **ValueTrend**, tức giá trị cầu thủ biến động thế nào trong 12 tháng trước khi mua.
- **Fact_Appearances**: tỉ lệ số phút trên tổng số phút CLB thi đấu.
- **Fact_ClubSeason**: điểm VĐQG mỗi mùa.
- **Dim_Player**: Player Score, dùng để xếp hạng cầu thủ ở trang Tìm cầu thủ.
- **Dim_Club**: cột ClubGroup đánh dấu 20 CLB top.

### Slide 8. Mô hình dữ liệu (~40 giây)
Mô hình là dạng **constellation**: 4 bảng Fact dùng chung 5 bảng Dim là Player, Club, Competition, Season và Date.
- Fact_Transfers: mỗi dòng là một thương vụ.
- Fact_Appearances: cầu thủ × CLB × mùa.
- Fact_ClubSeason: kết quả của CLB mỗi mùa.
- Fact_Valuations: lịch sử định giá.

Điểm đặc biệt: Fact_Transfers nối với Dim_Club **2 lần**, một cho CLB mua (đang hoạt động) và một cho CLB bán (không hoạt động, gọi bằng USERELATIONSHIP khi cần). Toàn bộ **23 measure** DAX nằm trong bảng _Measures, chia thư mục theo trang.

### Slide 9. Trang 1: Tổng quan thị trường (~45 giây)
Trang 1 nhìn toàn thị trường.
- Chi tiêu tăng **2,5 lần**, từ 4,8 tỷ euro mùa 2020/21 lên 12,1 tỷ mùa 2025/26.
- Phí trung vị chỉ 1,3 triệu nhưng tổng chi là **50,7 tỷ**, tức vài thương vụ khủng chi phối cả thị trường.
- Bảng dòng tiền cho thấy các CLB Top 5 chi ròng 6,8 tỷ, và **44%** tiền chỉ quay vòng giữa các CLB Top 5 với nhau.
- Chelsea chi nhiều nhất, **2,07 tỷ**.

Kết luận của trang này: tiền ngày càng nhiều, nên một thương vụ hỏng ngày càng đắt.

### Slide 10. Trang 2: Mua ở đâu, khi nào (~45 giây)
Từ trang 2 trở đi, nhóm chỉ xét 20 CLB top.
- Trung bình CLB top trả đúng định giá, tỉ lệ phí trên định giá là 1,02. Nhưng chỉ **23,4%** tân binh thành trụ cột.
- Mua từ Bundesliga: trả 0,88 lần định giá mà **49,2%** thành công. Mua từ Bồ Đào Nha phải trả tới 1,34 lần.
- Định giá cầu thủ đạt đỉnh ở 26–29 tuổi rồi giảm mạnh sau 30.
- Mua kỳ hè thành công 24,7%, kỳ đông chỉ **17,0%**.

Vậy nên mua kỳ hè, ưu tiên giải quen thuộc và độ tuổi 25–28.

### Slide 11. Trang 3: Hiệu quả chi tiêu của CLB (~45 giây)
Trang 3 so sánh chi ròng với điểm VĐQG.
- Trung bình 20 CLB top được **0,7 điểm cho mỗi triệu euro** chi ròng.
- Real Madrid, Barcelona, Inter đạt khoảng 510 điểm mà chi ròng không quá 190 triệu.
- Ngược lại, Man Utd chi ròng 862 triệu, **gấp 4,5 lần** Real Madrid, nhưng ít hơn **133 điểm**.
- Lille, Villarreal, Monaco bán nhiều hơn mua mà vẫn trụ trong top 4.

Vậy chi nhiều không đảm bảo nhiều điểm. Câu hỏi là chi thế nào cho đúng, và phần tiếp theo bạn [tên TV2] sẽ trả lời.

---

## TV2

### Slide 12. Trang 4: Chọn cầu thủ (~60 giây)
Em xin trình bày tiếp. Trang 4 trả lời câu hỏi **chọn ai**.
- Yếu tố mạnh nhất là số phút mùa trước. Cầu thủ đá từ 75% số phút trở lên thì **49,7%** thành trụ cột; đá dưới 25% thì chỉ **10,4%**.
- Mua từ cùng giải: 39,2%; từ giải khác: 19,9%. Cầu thủ đã quen giải thích nghi nhanh hơn.
- Độ tuổi 25–28 thành công 37,0% và chỉ trả 0,89 lần định giá. Cầu thủ dưới 20 tuổi phải trả 1,36 lần mà chỉ 10,5%.
- Với tiền đạo và tiền vệ, cầu thủ ghi bàn nhiều mà không đá chính chỉ thành công 17,0%. Vì vậy cần xem số phút trước rồi mới xem bàn thắng.

Từ đây có 4 khuyến nghị A1–A4: chọn người đang đá chính, đã quen giải, 25–28 tuổi.

### Slide 13. Trang 5: Chi tiền (~60 giây)
Trang 5 trả lời câu hỏi **chi thế nào**.
- Có tới **51,3%** tiền được trả cho cầu thủ không thành trụ cột.
- Theo mức phí: 30–60 triệu thì 50% thành công, 60–100 triệu thì **60,7%**, còn dưới 10 triệu chỉ 18,9%. Mua rẻ nhiều chưa chắc tiết kiệm.
- Giá trị cầu thủ sau 2 năm so với phí đã trả: cầu thủ trẻ 1,18 lần, tức tăng giá; cầu thủ từ 29 tuổi chỉ còn **0,69** lần.
- Cầu thủ vừa tăng giá gấp đôi bị trả cao hơn định giá 25%. Đó là trả cho "cơn sốt".
- Tân binh đá dưới 25% mùa đầu thì chỉ **7,9%** đá chính ở mùa thứ 2.

Từ đây có các khuyến nghị B5–B8: dồn tiền cho vài trụ cột, không trả cho cơn sốt, và cắt lỗ sau mùa đầu.

### Slide 14. Trang 6: Tìm cầu thủ (~45 giây)
Trang 6 trả lời câu hỏi **hè này mua ai**. Trang lọc sẵn cầu thủ định giá 30–100 triệu, đúng mức phí mua trúng nhiều nhất ở trang 5, và còn **313 cầu thủ**.
Mỗi cầu thủ có một **Player Score** gồm 3 phần: 50 điểm theo tỉ lệ số phút, 30 điểm theo bàn thắng và kiến tạo mỗi 90 phút, và 20 điểm nếu hợp đồng còn dưới 18 tháng, vì khi đó có thể mua rẻ hơn. Điểm này được xếp hạng trong từng vị trí.
Áp các quy tắc ở trang 4 và 5 (25–28 tuổi, đá từ 75% số phút, giá không tăng quá nóng), danh sách còn **Angelo Stiller** và **Micky van de Ven**. Đây là khuyến nghị C9.

### Slide 15. Trang 7: Khuyến nghị trên dashboard (~30 giây)
Trang 7 là trang tổng hợp cho giám đốc thể thao. 20 CLB top đã chi 13,2 tỷ euro, và mỗi trụ cột tốn trung bình **65,1 triệu**.
Trang có 9 khuyến nghị chia 3 nhóm. Mỗi khuyến nghị có một dòng số liệu và ghi rõ trang gốc để kiểm tra lại.

### Slide 16. 9 khuyến nghị (~45 giây)
Tóm lại, 9 khuyến nghị gồm:
- **Nhóm A, chọn ai:** mua người đang đá chính, ưu tiên người quen giải, chọn 25–28 tuổi, và xem số phút trước bàn thắng.
- **Nhóm B, chi thế nào:** dồn tiền cho mức 30–100 triệu, chỉ trả cao cho cầu thủ trẻ, không trả cho cơn sốt, và cắt lỗ sau mùa đầu.
- **Nhóm C, hè này mua ai:** lập shortlist qua mọi quy tắc, và theo dõi Points per €m mỗi mùa.

Các khuyến nghị này xuất phát từ nhận định trên báo chí, nhưng mỗi khuyến nghị đều đã được kiểm chứng trên dữ liệu.

### Slide 17. Kết luận (~45 giây)
Từ 9 khuyến nghị, nhóm đúc kết 5 điều:
1. **Tiền không tự mua được thành công.** Chelsea chi nhiều nhất nhưng chỉ đứng thứ 5 Premier League; khác biệt nằm ở cách chi.
2. **Mua điều đã được chứng minh, không mua kỳ vọng:** cầu thủ đang đá chính, đã quen giải, độ tuổi chín.
3. **Tập trung thay vì dàn trải:** vài thương vụ đúng tầm giá tốt hơn nhiều thương vụ nhỏ.
4. **Chuyển nhượng không kết thúc khi ký hợp đồng:** cần theo dõi và cắt lỗ sớm.
5. **Dữ liệu biến cảm tính thành quy tắc:** dashboard giúp kiểm chứng, lập shortlist và đo hiệu quả từng mùa.

### Slide 18. Câu chốt (~20 giây)
Nói ngắn gọn, chi tiêu tối ưu là chi **đúng người, đúng nơi, đúng lúc, đúng giá**.
Những thương vụ thỏa cả 3 điều kiện (đang đá chính, 21–28 tuổi, mua kỳ hè) có **45,6%** thành trụ cột. Các thương vụ còn lại chỉ **17,6%**, kém 2,6 lần.

### Slide 19. Cảm ơn (~10 giây)
Phần trình bày của nhóm em đến đây là hết. Cảm ơn thầy cô và các bạn đã lắng nghe. Nhóm em rất mong nhận được câu hỏi và góp ý.

---

## Câu hỏi có thể gặp

| Câu hỏi | Trả lời ngắn |
|---|---|
| Vì sao "thành công" là đá ≥ 50% số phút? | Số phút đo trực tiếp việc cầu thủ có được dùng hay không, và có sẵn cho mọi vị trí. Bàn thắng thì không công bằng cho hậu vệ, thủ môn. |
| Vì sao chọn 4 CLB mỗi giải? | Top 4 xấp xỉ suất dự Champions League; tính trên tổng điểm 6 mùa để ổn định, không phụ thuộc một mùa. |
| Phí 0 có phải là chuyển tự do không? | Không hẳn. Dữ liệu trộn cả cho mượn, nên nhóm dùng quy tắc quay về CLB cũ trong 400 ngày để nhận diện cho mượn. |
| Vì sao không xóa ngoại lai? | Các thương vụ trên 50 triệu là thật và chính là đối tượng phân tích; chỉ đánh dấu để có thể lọc khi cần. |
| Vì sao không dùng machine learning? | Mục tiêu là khuyến nghị dễ giải thích cho giám đốc thể thao; mỗi quy tắc gắn với một con số trên dashboard. |
| Hạn chế? | Dữ liệu Transfermarkt là định giá cộng đồng; không có lương cầu thủ; chỉ chứng minh mối liên hệ, không chứng minh nhân quả; nhóm phí trên 100 triệu quá ít thương vụ để kết luận. |
