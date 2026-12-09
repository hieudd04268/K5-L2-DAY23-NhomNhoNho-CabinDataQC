# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)



Người lập: Doãn Thị Phương Thảo



Nhóm: NhomNhoNho



Ngày: 09/12/2026



Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra



\## 1. Máy quét gì



| Phần | Số mục quét | Số cờ | Cờ mức cao |

|---|---|---|---|

| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest | Chờ tích hợp | Chờ tích hợp |

| DMS (frame, sự kiện, Bài 3) | 8 clip / 2880 frame | Chờ tích hợp | Chờ tích hợp |

| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn | Chờ tích hợp | Chờ tích hợp |



\### Kết quả phát triển công cụ QC



\- Baseline: Precision 26,7%; Recall 30,8%.

\- TODO-1 và TODO-2: Precision 94,1%; Recall 61,5%.

\- TODO-7: Phát hiện đúng 2/2 lỗi Pose trên CAB-L01, kiểm thử giả lập 10/10 PASS.

\- Kết quả tích hợp toàn bộ 7 TODO: Chưa xác nhận.



\## 2. Người xem gì



\- Người D đã đối chiếu dữ liệu của 5 cờ OMS mức cao, gồm 4 cờ Pose và 1 cờ thiếu thuộc tính person.

\- Danh sách bằng chứng: ket-qua/issue\_list\_thao.csv.

\- Các issue: D-001, D-002, D-003, D-004, D-005.

\- Tổng số cờ được cả nhóm kiểm tay: Chờ tổng hợp.

\- Số lỗi thật và số ca hợp lệ: Chờ tổng hợp.

\- Precision ước lượng: Chưa tính.

\- Mẫu kiểm tay ngoài cờ: Chưa có kết quả tổng hợp.



\## 3. Rủi ro đã biết (nói thật phần còn lọt)



\- Script có thể bỏ lọt các bounding box lỏng, điểm landmark sai vị trí giải phẫu hoặc mask không bám sát vật thể mặc dù cấu trúc nhãn hợp lệ.

\- Trường hợp thiếu hoàn toàn đối tượng có thể không được phát hiện nếu không có annotation để đối chiếu.

\- Quy tắc kiểm tra danh tính cơ bản từng tạo cờ nhầm khi ghi chú chứa chữ GPS nhưng không có tọa độ.

\- Cần kiểm tra trực quan để phân biệt Occluded và Outside, đồng thời xác nhận các cờ liên quan đến chất lượng hình học.

\- Kết quả kiểm thử giả lập và lô luyện không đảm bảo độ chính xác tuyệt đối trên lô chính thức.



\## 4. Quyết định lô: Release / Hold / Rework



\- Quyết định tạm thời: HOLD.

\- Lý do: Chưa tích hợp và kiểm thử toàn bộ 7 TODO; đã ghi nhận các lỗi cấu trúc nhãn OMS cần xử lý, gồm D-001 đến D-005.

\- Việc phải xong trước khi gửi khách:

&#x20; 1. Tích hợp đầy đủ các quy tắc QC.

&#x20; 2. Kiểm thử trên CAB-L01 và đánh giá Precision, Recall.

&#x20; 3. Chạy QC toàn bộ CAB-B01.

&#x20; 4. Xác nhận tất cả cờ OMS mức cao và tối thiểu 20 cờ của cả nhóm.

&#x20; 5. Kiểm tra mẫu ngoài cờ để đánh giá nguy cơ bỏ lọt lỗi.

&#x20; 6. Tổng hợp issue\_list.csv và xác định phương án xử lý.

&#x20; 7. Kiểm tra lại chất lượng sau xử lý trước khi quyết định Release.



Quyết định cuối cùng sẽ được cập nhật sau khi hoàn thành kiểm tra toàn bộ lô.

