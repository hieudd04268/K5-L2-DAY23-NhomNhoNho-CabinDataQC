# Báo cáo cá nhân · Day 23

- MSSV: 2A202603327
- Họ và tên: Đinh Đức Hiếu
- Tên nhóm: NhomNhoNho (trưởng nhóm, người A)

## Phần việc và bằng chứng

- **TODO-1, kiểm phiếu đồng ý** (`todo1_hoso_phieu` trong `src/kiem_cabin.py`): chỉ xét clip `source=real`. Phân biệt bốn mã: `thieu_phieu`, `phieu_khong_ton_tai`, `phieu_sai_nguoi`, `phieu_khong_hop_le` (thiếu ô tick, `nguoi_tick` không phải người tham gia, phiếu `da_rut`). Đã bỏ `hoso_thieu_phieu_co_ban` khỏi `main()`.
- **TODO-2, chia tập và ma trận phủ** (`todo2_hoso_chia_tap_ma_tran`): `synth_trong_test`, `ro_ri_nguoi` (báo theo `person_id`), `o_thieu` (đếm clip thật theo phụ kiện × ánh sáng, duyệt đủ 15 ô kể cả ô 0 clip).
- Kết quả trên CAB-L01: tất cả lỗi hồ sơ bắt buộc của TODO-1/2 đều được bắt (thiếu phiếu, đã rút, thiếu mục, synth trong test 2/2, rò rỉ người, ô thiếu 3/3), không có cờ nhầm từ hai hàm này.
- **Tích hợp**: merge ba nhánh TODO-3…7 vào `main`. Sau merge phát hiện `main()` bị mất lời gọi `todo5_bai3_cau_truc` và `todo6_bai2_mat_na` (recall rơi còn 80,8%). Đã sửa lại, bản tích hợp đạt precision 96,3%, recall 100% trên CAB-L01. Chạy lại `ket-qua/report_CAB-B01.csv` (64 cờ).
- **Xác nhận cờ**: A-HOSO-001…008 (bảng + khóa dòng + cột), A-OMS-001 (ảnh 3, #18 gán S5 nhưng nằm trong vùng S4) và A-OMS-002 (ảnh 9, #51 cỡ người lớn ở ghế lái bị gán `child`). Gộp issue list cả nhóm (40 dòng, đủ 10 cờ OMS mức cao).
- **Ô 4**: điền số liệu từ report tái tạo, kiểm mẫu ngoài cờ 3 ảnh OMS, chốt quyết định Rework.

## Điều rút ra

Cờ `trung_ghe` ở ảnh 3 (`ann=15;18`) đúng là có lỗi, nhưng **sửa khác chỗ** so với gợi ý của tên quy tắc: hai box không phải "trùng ghế" thật. Box #18 nằm trong vùng S4 của `so_do_ghe.json`, và dây #19/#20 của cùng người cũng ghi S4, nên chỉ cần sửa `seat` của #18 thành S4 và giữ nguyên #15. Nếu xoá một box theo cờ, ta sẽ làm mất một người thật.

Lỗi có thể bỏ lọt: khi kiểm 3 ảnh OMS không bị cờ, mình thấy 2 lỗi ở trẻ em: trẻ trong child_seat S4 bị ghi S5 (ảnh 15), và child_seat S3 có trẻ nhưng thiếu box person (ảnh 36). Script hiện chưa có quy tắc OMS nâng cao cho ghế trẻ em, nên nhóm ghi rủi ro này trong Ô 4. Việc tiếp theo là cài `ghe_tre_lech` / `ghe_tre_khong_tre` và kiểm thêm ít nhất 10 ảnh ngoài cờ.
