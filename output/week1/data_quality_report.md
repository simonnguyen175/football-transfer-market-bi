# Báo cáo chất lượng dữ liệu – Tuần 1

## 1. Kích thước các bảng

| Bảng | Số dòng | Số cột | RAM (MB) |
|---|---|---|---|
| transfers | 175165 | 10 | 59.8 |
| player_valuations | 656301 | 6 | 129.4 |
| players | 50149 | 26 | 60.0 |
| clubs | 796 | 17 | 0.5 |
| competitions | 65 | 11 | 0.0 |
| appearances | 1894350 | 13 | 589.9 |
| club_games | 177916 | 11 | 44.3 |
| games | 88958 | 23 | 89.3 |

## 2. Tỷ lệ ô trống ở các cột quan trọng

| Bảng | Cột | Số ô trống | % trống |
|---|---|---|---|
| transfers | player_id | 0 | 0.0 |
| transfers | transfer_date | 0 | 0.0 |
| transfers | transfer_season | 0 | 0.0 |
| transfers | from_club_id | 0 | 0.0 |
| transfers | to_club_id | 0 | 0.0 |
| transfers | transfer_fee | 61526 | 35.12 |
| transfers | market_value_in_eur | 68160 | 38.91 |
| player_valuations | player_id | 0 | 0.0 |
| player_valuations | date | 0 | 0.0 |
| player_valuations | market_value_in_eur | 0 | 0.0 |
| player_valuations | current_club_id | 0 | 0.0 |
| player_valuations | player_club_domestic_competition_id | 92973 | 14.17 |
| players | player_id | 0 | 0.0 |
| players | date_of_birth | 49 | 0.1 |
| players | position | 0 | 0.0 |
| players | sub_position | 586 | 1.17 |
| players | contract_expiration_date | 18569 | 37.03 |
| players | market_value_in_eur | 8621 | 17.19 |
| players | current_club_id | 0 | 0.0 |
| clubs | club_id | 0 | 0.0 |
| clubs | name | 0 | 0.0 |
| clubs | domestic_competition_id | 0 | 0.0 |
| competitions | competition_id | 0 | 0.0 |
| competitions | name | 0 | 0.0 |
| competitions | type | 0 | 0.0 |
| competitions | country_name | 12 | 18.46 |
| appearances | player_id | 0 | 0.0 |
| appearances | game_id | 0 | 0.0 |
| appearances | player_club_id | 0 | 0.0 |
| appearances | date | 0 | 0.0 |
| appearances | minutes_played | 0 | 0.0 |
| appearances | goals | 0 | 0.0 |
| appearances | assists | 0 | 0.0 |
| club_games | game_id | 0 | 0.0 |
| club_games | club_id | 0 | 0.0 |
| club_games | own_goals | 0 | 0.0 |
| club_games | opponent_goals | 0 | 0.0 |
| club_games | own_position | 50754 | 28.53 |
| club_games | is_win | 0 | 0.0 |
| games | game_id | 0 | 0.0 |
| games | season | 0 | 0.0 |
| games | competition_id | 0 | 0.0 |
| games | date | 0 | 0.0 |

## 3. Phân loại phí chuyển nhượng (FeeType)

| FeeType | Số thương vụ | % |
|---|---|---|
| Tự do (phí = 0) | 96085 | 54.9 |
| Không công bố (trống) | 61526 | 35.1 |
| Có phí | 17554 | 10.0 |

## 4. Số thương vụ theo mùa × loại phí

| transfer_season | Có phí | Không công bố (trống) | Tự do (phí = 0) |
|---|---|---|---|
| 00/01 | 0 | 27 | 21 |
| 01/02 | 0 | 51 | 49 |
| 02/03 | 3 | 91 | 44 |
| 03/04 | 1 | 117 | 67 |
| 04/05 | 12 | 204 | 128 |
| 05/06 | 16 | 299 | 235 |
| 06/07 | 26 | 438 | 327 |
| 07/08 | 60 | 637 | 473 |
| 08/09 | 69 | 807 | 593 |
| 09/10 | 95 | 1082 | 851 |
| 10/11 | 143 | 1203 | 1191 |
| 11/12 | 213 | 1597 | 1573 |
| 12/13 | 280 | 1909 | 1866 |
| 13/14 | 373 | 2271 | 2404 |
| 14/15 | 460 | 2587 | 3119 |
| 15/16 | 620 | 2918 | 3815 |
| 16/17 | 741 | 3254 | 4500 |
| 17/18 | 936 | 3771 | 5418 |
| 18/19 | 1115 | 4284 | 6362 |
| 19/20 | 1315 | 4477 | 7008 |
| 20/21 | 1095 | 5039 | 7513 |
| 21/22 | 1343 | 4979 | 8723 |
| 22/23 | 1746 | 5083 | 9557 |
| 23/24 | 2083 | 4950 | 10346 |
| 24/25 | 2284 | 4640 | 9762 |
| 25/26 | 2367 | 3911 | 9398 |
| 26/27 | 157 | 846 | 703 |
| 27/28 | 0 | 3 | 10 |
| 93/94 | 0 | 1 | 1 |
| 94/95 | 0 | 3 | 1 |
| 95/96 | 0 | 1 | 3 |
| 96/97 | 0 | 5 | 1 |
| 97/98 | 1 | 5 | 3 |
| 98/99 | 0 | 13 | 11 |
| 99/00 | 0 | 23 | 9 |

## 5. Phân phối phí (chỉ thương vụ có phí)

| Thống kê | EUR |
|---|---|
| count | 17554.0 |
| mean | 4789462.0 |
| std | 9862304.0 |
| min | 400.0 |
| 50% | 1500000.0 |
| 90% | 12500000.0 |
| 99% | 47735000.0 |
| max | 222000000.0 |

- Q3 + 3×IQR = 16,800,000 € → 1239 thương vụ (quá nhiều vì phí lệch phải mạnh, không nên dùng).
- **P99 = 47,735,000 €** → 176 thương vụ → ngưỡng OutlierFlag đề xuất.

## 6. Thương vụ có phí nhưng thiếu market value lúc chuyển

6.3% → các dòng này không tính được FeeToValueRatio.

## 7. club_id trong transfers không có trong bảng clubs

- from_club_id: 62.6%
- to_club_id: 52.9%

Đây là CLB ngoài các giải được theo dõi (hoặc 'Retired', 'Without Club'). Dim_Club cần thêm dòng 'Khác/Ngoài phạm vi' hoặc tạo Dim_Club từ chính transfers.

## 8. Thương vụ theo giải (để chốt phạm vi giải)

| competition_id | Mua vào (số thương vụ) | Bán ra (số thương vụ) | Bán ra có phí | Top 5 |
|---|---|---|---|---|
| Ngoài phạm vi | 92746 | 109676 | 4864 | False |
| IT1 | 6331 | 5573 | 1126 | True |
| GB1 | 5847 | 4998 | 1008 | True |
| FR1 | 4229 | 3612 | 1029 | True |
| ES1 | 4199 | 3554 | 745 | True |
| ARG1 | 3845 | 2994 | 616 | False |
| PO1 | 3813 | 3215 | 614 | False |
| L1 | 3798 | 3121 | 909 | True |
| TR1 | 3760 | 3003 | 326 | False |
| BRA1 | 3520 | 2897 | 631 | False |
| NL1 | 3176 | 2626 | 584 | False |
| UKR1 | 2913 | 2391 | 218 | False |
| BE1 | 2886 | 2391 | 559 | False |
| RU1 | 2794 | 2209 | 394 | False |
| MLS1 | 2476 | 1616 | 371 | False |
| GR1 | 2403 | 1921 | 223 | False |
| SC1 | 2147 | 1781 | 161 | False |
| JAP1 | 2086 | 1397 | 90 | False |
| COL1 | 2025 | 1588 | 154 | False |
| DK1 | 1946 | 1539 | 403 | False |
| TS1 | 1733 | 1301 | 216 | False |
| MEX1 | 1679 | 1222 | 212 | False |
| PL1 | 1611 | 1134 | 242 | False |
| SER1 | 1549 | 1107 | 243 | False |
| SE1 | 1522 | 1094 | 292 | False |
| SA1 | 1517 | 1039 | 101 | False |
| NO1 | 1442 | 1021 | 287 | False |
| RO1 | 1418 | 1003 | 168 | False |
| KR1 | 1271 | 981 | 221 | False |
| C1 | 1259 | 952 | 213 | False |
| RSK1 | 1225 | 801 | 85 | False |
| A1 | 1159 | 854 | 203 | False |
| AUS1 | 840 | 554 | 46 | False |

Giải xuất khẩu = giải không thuộc Top 5 có nhiều 'Bán ra có phí' (cần ≥ 30 thương vụ mỗi nhóm so sánh).

## 9. Phân bố theo kỳ chuyển nhượng (Hè 6–9, Đông 12–2)

| Kỳ | Số thương vụ |
|---|---|
| Hè | 111979 |
| Đông | 50305 |
| Khác | 12881 |

## 10. player_valuations

- Khoảng thời gian: 2000-01-20 → 2026-06-12
- Số cầu thủ: 41,528
- Trung bình 15.8 lần định giá / cầu thủ

## 11. Vị trí cầu thủ (để chuẩn hóa 4 nhóm)

| position | Số cầu thủ |
|---|---|
| Defender | 15961 |
| Midfield | 14272 |
| Attack | 13502 |
| Goalkeeper | 5828 |
| Missing | 586 |

## 12. appearances

- Khoảng thời gian: 2012-07-03 → 2026-06-28
- Số trận × cầu thủ: 1,894,350; số cầu thủ: 29,531

## 13. Số trận theo mùa (games)

| season | Số trận |
|---|---|
| 2005 | 64 |
| 2007 | 31 |
| 2009 | 64 |
| 2011 | 31 |
| 2012 | 5700 |
| 2013 | 5826 |
| 2014 | 5836 |
| 2015 | 5759 |
| 2016 | 5699 |
| 2017 | 5660 |
| 2018 | 5723 |
| 2019 | 5469 |
| 2020 | 5564 |
| 2021 | 5939 |
| 2022 | 6008 |
| 2023 | 5951 |
| 2024 | 10036 |
| 2025 | 9598 |
