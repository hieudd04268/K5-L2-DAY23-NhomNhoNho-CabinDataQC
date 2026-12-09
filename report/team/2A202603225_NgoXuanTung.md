# Báo cáo cá nhân · Day 23

- MSSV: `2A202603225`
- Họ và tên: Ngô Xuân Tùng
- Tên nhóm: NhomNhoNho (L2)

## Phần việc và bằng chứng

1. **Viết script QC** trong `src/kiem_cabin.py` và unit test trong `tests/test_qc.py`:
   - **TODO-5 (`todo5_bai3_cau_truc` — Bài 3, Facial Landmark 50)**: kiểm tra `trung_point_id`, `thieu_skeleton`, `occ_va_out`, `dao_trai_phai` (trái/phải tính theo ảnh, gộp đoạn bằng `gop_frame`).
   - **TODO-6 (`todo6_bai2_mat_na` — Bài 2, mặt nạ dây an toàn)**: kiểm tra `thieu_mat_na`, `mat_na_phu_tay` (cổ tay pose `10`/`11` Visible nằm trong polygon `diagonal`), `mat_na_trung` (>30% diện tích mặt nạ nhỏ hơn).
   - **(+) Vị trí Bài 3 (`tuychon_bai3_vi_tri`)**: kiểm tra `diem_ngoai_hop`, `nhay_diem` (>10% bề rộng mặt giữa 2 frame liền kề), `thu_tu_doc` (mức `thap`).
   - **Kiểm thử**: trên lô luyện `luyen/CAB-L01` (`src/cham_report.py`), phần đảm nhiệm bắt đủ 100% lỗi tương ứng và 0 cờ nhầm; `python -m unittest tests/test_qc.py` đạt 9/9 test.
2. **Xác nhận cờ trên lô `lo/CAB-B01`**:
   - Dùng `src/xem.py` mở kiểm chứng 10 cờ thuộc Bài 3, Bài 2 (đủ 3/3 cờ OMS mức `cao` phần seatbelt) và (+) Vị trí Bài 3.
   - Lưu 10 ảnh bằng chứng trong `ket-qua/issue/` và ghi `I-001` đến `I-010` trong `ket-qua/issue_list.csv`: 9 ca `loi_that` (`I-001`–`I-008`, `I-010`) và 1 ca `hop_le` đối chứng (`I-009`).
3. **Kiểm chéo phần B (DMS) của Lê Duy Bảo** (nhánh `feature/bao-dms-todo3-todo4-mar`, commit `725d59b`):
   - **Code & test**: `python -m unittest discover -s tests` đạt `15/15` test; chạy `src/cham_report.py` trên `luyen/CAB-L01` xác nhận `TODO-3` và `TODO-4` bắt đủ 100% lỗi DMS bắt buộc (`ngap_lech`, `nham_khong_su_kien`, `nhan_mat_sai`) với 0 cờ nhầm DMS.
   - **Góp ý kỹ thuật đã xử lý**: phát hiện file typo `ket-qua/report_CAB-B01.cs` và phần code trùng sang `todo5_bai3_cau_truc`; Bảo đã xóa file typo và hoàn nguyên `TODO-5` giúp `src/kiem_cabin.py` và `tests/test_qc.py` auto-merge sạch với nhánh C (`git merge-tree`).
   - **Đối chiếu trực quan cờ DMS (`src/xem.py`)**: xác nhận đồng ý `B-DMS-008` (`cab_1004` f100, hai mắt nhắm hẳn → `loi_that`) và `B-DMS-011` (`cab_1003` f160, mắt mở rõ sau kính, đốm lóa kéo bẹp landmark `mattrai` → `khong_loi`, giữ `eye=open` và chuyển sửa Bài 3); đối chiếu `B-DMS-012` (`cab_1008` f150, miệng há to ngáp trong khi `mouth=closed`) và góp ý Bảo chốt các dòng `can_xem` (`B-DMS-012`–`015`) trước khi gộp `ket-qua/issue_list.csv`.

## Điều rút ra

- **Cờ cần kiểm tay (mẫu hợp lệ đối chứng cho (+) Vị trí Bài 3)**: ca `I-009` (`cab_1006`, frame `122-188`, quy tắc `thu_tu_doc`) bị script gắn cờ vì thứ tự dọc không thỏa `mắt < mũi < miệng`. Khi mở ảnh `ket-qua/issue/cab_1006_f155.png` và đối chiếu `frames.csv`, thấy `head=up` (tài xế ngửa mặt, camera táp-lô nhìn từ dưới lên nên sống mũi nằm ngang/cao hơn mắt) và các điểm landmark bám đúng bộ phận → xác nhận `hop_le`, giữ nguyên dữ liệu và để mức cờ `thap`.
- **Giới hạn quy tắc và khả năng bỏ lọt**:
  - Với `thieu_mat_na`, nếu chỉ so `seat` giữa `person` và `seatbelt` sẽ cờ nhầm ca bị gán sai `seat` dù đã có mặt nạ trong hộp người, hoặc ca che cả hai vai (`belt_khong_can_cu`), nên đã bổ sung điều kiện kiểm tra mặt nạ trong bbox và trạng thái Visible của vai `6`/`7`.
  - Với `mat_na_phu_tay`, script chỉ kiểm tra 2 điểm cổ tay (`10`, `11`); trường hợp ngón tay/cánh tay đè lên dây nhưng điểm cổ tay nằm sát ngoài polygon vẫn có thể bị bỏ lọt, cần kiểm tay mẫu ngoài cờ trên ảnh OMS.
