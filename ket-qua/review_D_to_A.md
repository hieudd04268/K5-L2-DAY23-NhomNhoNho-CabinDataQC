\# Kiểm tra chéo D → A – Day 23



\- Người kiểm tra: Doãn Thị Phương Thảo

\- MSSV: 2A202603255

\- Người được kiểm tra: Người A – Nhóm trưởng

\- Phạm vi: TODO-1 và TODO-2

\- Commit được kiểm tra: af7fa20

\- Ngày kiểm tra: 09/12/2026

\- Lô kiểm thử: CAB-L01



\## 1. Phương pháp kiểm tra



Đọc code TODO-1 và TODO-2 trên origin/main. Tạo Git Worktree riêng để chạy kiểm thử độc lập, không thay đổi code của người A và không ảnh hưởng đến nhánh cá nhân.



\## 2. Kết quả



| Chỉ số | Baseline | Sau cải tiến |

|---|---:|---:|

| Tổng số cờ | 30 | 25 |

| Cờ đúng riêng biệt | 8 | 16 |

| Cờ trùng | 0 | 8 |

| Cờ nhầm | 22 | 1 |

| Precision | 26,7% | 94,1% |

| Recall | 30,8% | 61,5% |

| Điểm script | 0/40 | 25/40 |



\## 3. Kiểm tra các quy tắc



\- Phiếu đã rút: 1/1.

\- Phiếu thiếu mục: 1/1.

\- Thiếu phiếu: 1/1.

\- Synthetic trong tập test: 2/2.

\- Rò rỉ người giữa train và test: 1/1.

\- Ô ma trận thiếu dữ liệu: 3/3.

\- Đã bỏ lời gọi hàm hoso\_thieu\_phieu\_co\_ban trong main().

\- Đã loại bỏ 21 cờ nhầm liên quan đến dữ liệu synthetic.



\## 4. Nhận xét



TODO-1 và TODO-2 đã đáp ứng các quy tắc chính trên lô luyện. Mã phieu\_khong\_hop\_le vẫn được công cụ chấm nhận diện đúng đối với trường hợp phiếu đã rút và phiếu thiếu mục.



Có 8 cờ trùng liên quan đến việc báo lỗi theo từng file. Còn một cờ nhầm do ghi chú có chữ GPS nhưng không chứa tọa độ.



Recall tổng thể chưa đạt 80% do phiên bản kiểm thử chưa tích hợp các TODO của thành viên B, C và D.



\## 5. Kết luận



PASS – Chấp nhận TODO-1 và TODO-2 trên phạm vi kiểm thử CAB-L01.



Đề xuất tích hợp code của các thành viên và kiểm thử lại toàn bộ hệ thống trước khi đưa ra quyết định lô chính thức.



\## 6. Bằng chứng



\- ket-qua/review\_a\_result.csv

\- ket-qua/review\_a\_score.txt

\- Commit af7fa20

