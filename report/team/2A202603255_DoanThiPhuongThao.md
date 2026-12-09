\# Báo cáo cá nhân · Day 23



\- MSSV: 2A202603255

\- Họ và tên: Doãn Thị Phương Thảo

\- Tên nhóm: NhomNhoNho

\- Vai trò: Người D – Bài 4 và báo cáo



\## Phần việc và bằng chứng



\### 1. Xây dựng công cụ kiểm tra Pose QC



Hoàn thành hàm `todo7\_bai4\_pose(L)` trong `src/kiem\_cabin.py`, bao gồm bốn quy tắc:



\- Phát hiện person không có skeleton.

\- Phát hiện điểm đồng thời có occluded=1 và outside=1.

\- Phát hiện skeleton dưới 6 điểm Visible, còn mốc đầu nhưng thiếu UNCERTAIN\_SCOPE.

\- Phát hiện đảo trái/phải của vai và hông theo quy ước tọa độ ảnh, không áp dụng cho cổ tay.



Kết quả trên lô luyện CAB-L01:



| Chỉ số | Baseline | Sau TODO-7 |

|---|---:|---:|

| Tổng số cờ | 30 | 32 |

| Cờ đúng | 8 | 10 |

| Cờ nhầm | 22 | 22 |

| Precision | 26,7% | 31,2% |

| Recall | 30,8% | 38,5% |



Phát hiện đúng 2/2 lỗi Pose trong đáp án, không phát sinh thêm cờ nhầm.



\### 2. Kiểm thử công cụ AI hỗ trợ



Xây dựng 5 ca sai và 5 ca đúng bằng dữ liệu giả lập. Kết quả:



\- 5/5 ca sai được phát hiện.

\- 5/5 ca đúng không bị cảnh báo.

\- Tổng cộng: 10/10 PASS.



Bằng chứng:



\- `test\_pose.py`

\- `ket-qua/test\_pose\_result.txt`

\- `ket-qua/prompt\_ai.md`

\- `r\_luyen\_pose.csv`



\### 3. Kiểm tra dữ liệu lô CAB-B01



Đối chiếu tọa độ, trạng thái điểm và thuộc tính annotation, ghi nhận 5 lỗi cấu trúc nhãn:



| Issue | Image ID | Annotation | Quy tắc |

|---|---:|---|---|

| D-001 | 23 | ann=160 | pose\_dao\_lr |

| D-002 | 26 | ann=180 | pose\_occ\_out |

| D-003 | 28 | ann=194 | pose\_thieu\_scope |

| D-004 | 31 | ann=206 | thieu\_pose |

| D-005 | 12 | ann=85 | thieu\_thuoc\_tinh |



Bằng chứng: `ket-qua/issue\_list\_thao.csv`.



\### 4. Kiểm tra chéo người A



Review TODO-1 và TODO-2 tại commit af7fa20, sử dụng Git Worktree để kiểm thử độc lập.



Kết quả:



\- Precision: 94,1%.

\- Recall: 61,5%.

\- Điểm script: 25/40.

\- Phát hiện đầy đủ các lỗi hồ sơ bắt buộc trong đáp án lô luyện.

\- Loại bỏ 21 cờ nhầm liên quan đến dữ liệu synthetic.



Còn một cờ nhầm liên quan đến từ GPS trong ghi chú và 8 cờ trùng theo cách tính của công cụ chấm.



Bằng chứng:



\- `ket-qua/review\_D\_to\_A.md`

\- `ket-qua/review\_a\_result.csv`

\- `ket-qua/review\_a\_score.txt`



\### 5. Quản lý phiên bản và báo cáo



Thực hiện phát triển trên nhánh `feature/thao-pose-qc`, commit và push code, kết quả kiểm thử, danh sách issue và báo cáo kiểm tra chéo.



Tham gia chuẩn bị số liệu và khung báo cáo nhóm Ô 4. Kết quả cuối cùng sẽ được cập nhật sau khi nhóm tích hợp đầy đủ các TODO.



\## Điều rút ra



Qua bài lab, em nhận thấy cờ QC tự động là một câu hỏi cần được xác minh, không phải kết luận tuyệt đối về chất lượng nhãn.



Ví dụ, issue D-002 tại ảnh 26, annotation 180 có điểm 14 đồng thời mang trạng thái occluded=1 và outside=1. Script phát hiện được mâu thuẫn này, nhưng không thể tự xác định trạng thái nào phản ánh đúng hình ảnh thực tế. Người kiểm cần đối chiếu ảnh và vị trí điểm để quyết định sửa thành Occluded hoặc Outside.



Ngoài ra, một skeleton có thể hợp lệ về cấu trúc và thứ tự điểm nhưng vẫn sai vị trí khớp trên cơ thể. Đây là loại lỗi mà công cụ hiện tại có thể bỏ lọt.



Do đó, cần kết hợp QC tự động với kiểm tra thủ công, kiểm tra mẫu ngoài cờ và kiểm thử trên cả dữ liệu đúng lẫn dữ liệu sai trước khi đưa ra quyết định Release, Hold hoặc Rework.

