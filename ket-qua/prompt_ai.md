\## Người D – Doãn Thị Phương Thảo (2A202603255)



\### 1. Công cụ AI sử dụng



ChatGPT – hỗ trợ xây dựng hàm `todo7\_bai4\_pose(L)` và script kiểm thử tự động `test\_pose.py`.



\### 2. Prompt sử dụng



Viết code Python hoàn thiện TODO-7 trong file `src/kiem\_cabin.py` của Lab Day 23 – Cabin Data QC, dựa trên quy chuẩn Pose 17 điểm và cấu trúc dữ liệu có sẵn.



Yêu cầu:

\- Phát hiện person không có skeleton.

\- Phát hiện điểm vừa có occluded=1 vừa có outside=1.

\- Phát hiện skeleton có dưới 6 điểm Visible, còn mốc đầu nhưng thiếu UNCERTAIN\_SCOPE.

\- Kiểm tra trái/phải theo ảnh: x(7) < x(6) và x(13) < x(12).

\- Không kiểm tra đảo trái/phải cổ tay vì khoanh tay là trường hợp hợp lệ.

\- Không thay đổi các TODO khác và không chỉnh sửa dữ liệu gốc.

\- Tạo 5 ca sai và 5 ca đúng để kiểm thử tự động.



\### 3. Kiểm thử 5 ca sai



| STT | Ca kiểm thử | Cờ mong muốn | Cờ thực tế | Kết quả |

|---|---|---|---|---|

| 1 | Thiếu skeleton | thieu\_pose | thieu\_pose | PASS |

| 2 | Occluded và Outside cùng bằng 1 | pose\_occ\_out | pose\_occ\_out | PASS |

| 3 | Thiếu UNCERTAIN\_SCOPE | pose\_thieu\_scope | pose\_thieu\_scope | PASS |

| 4 | Đảo trái/phải hai vai | pose\_dao\_lr | pose\_dao\_lr | PASS |

| 5 | Đảo trái/phải hai hông | pose\_dao\_lr | pose\_dao\_lr | PASS |



\### 4. Kiểm thử 5 ca đúng



| STT | Ca kiểm thử | Mong muốn | Thực tế | Kết quả |

|---|---|---|---|---|

| 1 | Skeleton đầy đủ 17 điểm hợp lệ | Không cờ | Không cờ | PASS |

| 2 | Điểm Occluded hợp lệ | Không cờ | Không cờ | PASS |

| 3 | Ít điểm Visible nhưng có UNCERTAIN\_SCOPE | Không cờ | Không cờ | PASS |

| 4 | Người khoanh tay | Không cờ | Không cờ | PASS |

| 5 | Điểm Outside hợp lệ | Không cờ | Không cờ | PASS |



Kết quả kiểm thử giả lập: 10/10 PASS.



\### 5. Kết quả trên lô luyện CAB-L01



| Chỉ số | Baseline | Sau TODO-7 |

|---|---:|---:|

| Tổng số cờ | 30 | 32 |

| Cờ đúng | 8 | 10 |

| Cờ nhầm | 22 | 22 |

| Precision | 26,7% | 31,2% |

| Recall | 30,8% | 38,5% |



Hai lỗi Pose được phát hiện chính xác:

\- CAB-L01-023: ảnh 10, ann=54, pose\_dao\_lr.

\- CAB-L01-025: ảnh 12, ann=69, pose\_thieu\_scope.



\### 6. Đánh giá và kiểm soát kết quả AI



Code do AI hỗ trợ đã được kiểm tra cú pháp, đối chiếu với đáp án lô luyện và kiểm thử trên 10 tình huống giả lập. TODO-7 phát hiện đủ 2/2 lỗi Pose trong lô luyện, không phát sinh thêm cờ nhầm.



Chưa phát hiện sai sót trong phạm vi các ca đã kiểm thử. Tuy nhiên, kết quả này không đảm bảo công cụ chính xác tuyệt đối trên lô dữ liệu mới. Các cờ QC vẫn cần được người kiểm xác nhận trước khi đưa ra kết luận.



Không chỉnh sửa dữ liệu gốc và không cung cấp ảnh khuôn mặt cho AI.



\### 7. Bằng chứng



\- src/kiem\_cabin.py

\- test\_pose.py

\- ket-qua/test\_pose\_result.txt

\- r\_luyen\_pose.csv

