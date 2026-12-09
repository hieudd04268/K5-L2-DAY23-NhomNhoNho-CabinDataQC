# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Doãn Thị Phương Thảo (nháp), Đinh Đức Hiếu (tổng hợp số liệu sau tích hợp)   Nhóm: NhomNhoNho   Ngày: 09/12/2026
Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

Report: `ket-qua/report_CAB-B01.csv`, sinh bởi `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` trên bản script đã tích hợp đủ TODO-1…7.

## 1. Máy quét gì

| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest, 15 ô ma trận | 27 | 24 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2880 frame | 27 | 20 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn | 10 | 10 |
| **Tổng** | | **64** | **54** |

Chi tiết theo quy tắc:
- Hồ sơ: `phieu_khong_hop_le` 14 (C021 đã rút, C026 thiếu tick `rut_lai`, C045 do `nhan_vien` tick), `danh_tinh` 3, `synth_trong_test` 3, `o_thieu` 3, `thieu_phieu` 2, `phieu_sai_nguoi` 1, `ro_ri_nguoi` 1.
- DMS: `gia_tri_khong_hop_le` 5, `ear_vs_nhan` 3, `su_kien_vs_frame` 3, `lech_kich_ban` 3, `frame_thieu_su_kien` 2, `chong_lan` 1, `end_nho_hon_start` 1, `su_kien_qua_ngan` 1, `mar_vs_nhan` 1, Bài 3: `dao_trai_phai`, `trung_point_id`, `thieu_skeleton`, `occ_va_out`, `diem_ngoai_hop`, `nhay_diem`, `thu_tu_doc` mỗi loại 1.
- OMS: `trung_ghe`, `tre_ghe_lai`, `thieu_thuoc_tinh`, `thieu_mat_na`, `mat_na_trung`, `mat_na_phu_tay`, `pose_dao_lr`, `pose_occ_out`, `pose_thieu_scope`, `thieu_pose` mỗi loại 1.

Kiểm script trên lô luyện CAB-L01 (`cham_report.py`):

| Phiên bản | Precision bắt buộc | Recall bắt buộc |
|---|---|---|
| Bản gốc | 26,7% | 30,8% |
| + TODO-1, TODO-2 | 94,1% | 61,5% (16/26) |
| Đủ TODO-1…7 (bản nộp) | 96,3% | 100% (26/26) |

## 2. Người xem gì

- Đã mở ảnh/video/bảng: **40 cờ** (`ket-qua/issue_list.csv`). Cách chọn: **tất cả 10 cờ OMS mức cao**, mỗi loại quy tắc DMS và Bài 3 ít nhất 1 cờ (22 cờ DMS), hồ sơ chọn 1 đại diện cho mỗi lỗi phiếu/chia tập/ma trận (8 cờ).
- Trong số đã mở: **38 lỗi thật, 2 hợp lệ** (I-009 `thu_tu_doc` mặt ngửa; B-DMS-011 EAR thấp do kính) → precision ước lượng = 38/40 = **95%**.
- Ca "cờ đúng nhưng sửa khác chỗ": B-DMS-013…015 (`lech_kich_ban`) là lỗi thật, nhưng gốc nằm ở event (thiếu event 230-277, event quá ngắn, hai event chồng lấn: B-DMS-005, 002, 009/010), nên sửa `events.csv` chứ không sửa kịch bản. B-DMS-012 (`cab_1008` f150) đã được hai người (Lê Duy Bảo, Ngô Xuân Tùng) đối chiếu video: miệng há to 48 frame nhưng `mouth=closed/talk` → ngáp bị bỏ sót.
- Mẫu kiểm tay ngoài cờ (ảnh KHÔNG bị cờ): 3 ảnh OMS (6, 15, 36), thấy **2 lỗi**:
  - ảnh 15, `ann=107`: trẻ ngồi trong child_seat #106 ở S4 nhưng `seat=S5` (`ket-qua/issue/ngoai_co_oms_15.png`);
  - ảnh 36: child_seat #237 ở S3 có trẻ nhìn thấy nhưng không có box person (`ket-qua/issue/ngoai_co_oms_36.png`);
  - ảnh 6: hợp lệ.
  → Mẫu nhỏ nhưng cho thấy lỗi lọt ở OMS **cao** (2/3 ảnh mẫu), tập trung ở trẻ em và ghế trẻ em.

## 3. Rủi ro đã biết (nói thật phần còn lọt)

- Loại lỗi script không thấy được:
  - Quy tắc OMS nâng cao (seat theo hông, trẻ nằm trong child_seat nhưng khác seat, child_seat thiếu nhãn trẻ, belt thiếu căn cứ) **chưa cài** (`tuychon_oms_nang_cao` còn trống) → đúng loại lỗi đã thấy ở mẫu ngoài cờ.
  - Box lỏng, landmark sai vị trí giải phẫu, mặt nạ không bám sát dây nhưng cấu trúc nhãn hợp lệ; đối tượng thiếu hẳn nhãn (không có annotation để so).
  - Danh tính nâng cao (biển số, mẫu tên khác `Ho_Ten`) chưa có quy tắc.
- Quy tắc còn báo nhầm:
  - `danh_tinh` bắt cả chữ "GPS" không có toạ độ (trên CAB-L01 là 1 cờ nhầm) → sửa bằng regex toạ độ số.
  - `ear_vs_nhan` nhạy với người đeo kính (B-DMS-011) dù đã dùng ngưỡng theo clip.
  - `lech_kich_ban` chỉ là cờ sàng lọc (không có trong đáp án bắt buộc), phải mở video.

## 4. Quyết định lô: Release / Hold / Rework

- Quyết định: **REWORK** (riêng các clip vướng phiếu: HOLD/xoá, không gửi khách).
- Lý do (dẫn mã issue):
  - Pháp lý/đồng ý: P021 đã rút phiếu nhưng 5 clip còn trong lô (A-HOSO-002); phiếu C045 do nhân viên tick (A-HOSO-003), C026 thiếu mục (A-HOSO-004), clip thiếu phiếu (A-HOSO-001), phiếu sai người (A-HOSO-005).
  - Chia tập: synthetic trong test (A-HOSO-006), P002 rò rỉ train/test (A-HOSO-007); ma trận thiếu 3 ô khẩu trang (A-HOSO-008).
  - Nhãn DMS sai sự kiện/nhãn mắt/miệng (B-DMS-001…010, B-DMS-012…015), Bài 3 sai cấu trúc điểm (I-001…004, I-008, I-010).
  - Nhãn OMS sai ở cả 10 cờ mức cao (A-OMS-001, A-OMS-002, I-005…007, D-001…005) và lỗi lọt ở mẫu ngoài cờ (ảnh 15, 36).
- Việc phải xong trước khi gửi khách:
  1. Xoá clip + nhãn của P021, ghi log; tạm giữ clip của P026, P035, P039, P045 tới khi có phiếu hợp lệ; sửa consent_id của cab_2094.
  2. Chuyển syn_0001…0003 về train, đưa mọi clip của P002 về một tập; lên kế hoạch thu thêm clip cho 3 ô ma trận thiếu.
  3. Gửi lại nhãn DMS, Bài 3, OMS theo `issue_list.csv` cho người gán nhãn (38 lỗi thật).
  4. Cài quy tắc OMS nâng cao, chạy lại script và kiểm thêm mẫu ngoài cờ (≥10 ảnh OMS) trước khi xét Release.
