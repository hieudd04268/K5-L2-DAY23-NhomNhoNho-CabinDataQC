## Người D – Doãn Thị Phương Thảo (2A202603255)

### 1. Công cụ AI sử dụng

ChatGPT – hỗ trợ xây dựng hàm `todo7_bai4_pose(L)` và script kiểm thử tự động `test_pose.py`.

### 2. Prompt sử dụng

Viết code Python hoàn thiện TODO-7 trong file `src/kiem_cabin.py` của Lab Day 23 – Cabin Data QC, dựa trên quy chuẩn Pose 17 điểm và cấu trúc dữ liệu có sẵn.

Yêu cầu:

- Phát hiện person không có skeleton.

- Phát hiện điểm vừa có occluded=1 vừa có outside=1.

- Phát hiện skeleton có dưới 6 điểm Visible, còn mốc đầu nhưng thiếu UNCERTAIN_SCOPE.

- Kiểm tra trái/phải theo ảnh: x(7) < x(6) và x(13) < x(12).

- Không kiểm tra đảo trái/phải cổ tay vì khoanh tay là trường hợp hợp lệ.

- Không thay đổi các TODO khác và không chỉnh sửa dữ liệu gốc.

- Tạo 5 ca sai và 5 ca đúng để kiểm thử tự động.

#### Prompt trình bày theo mẫu 4 phần (`mau/prompt_ai.md`)

Cùng các yêu cầu ở trên, xếp lại theo bốn phần của mẫu:

1. **Dữ liệu vào**
   - `oms/pose_points.csv`: cột `image_id, person_ann_id, point, x, y, occluded, outside, scope`; `point` đánh số 1–17; `occluded`/`outside` là `0`/`1`; `scope` trống hoặc `UNCERTAIN_SCOPE`.
   - `oms/instances_default.json` (COCO 1.0): annotation lớp `person`, nối với pose qua `person_ann_id = annotation.id`.
   - Toạ độ pixel trên ảnh camera trần. Trong script đã nạp sẵn: `L["anh"]` (image_id → annotation), `L["pose"]` (person_ann_id → {point: dòng}).
2. **Quy tắc** (chép từ guideline Bài 4 · Day22-OMS, không để AI đoán)
   - Mỗi box `person` phải có skeleton → nếu không: `thieu_pose`.
   - Một điểm không được đồng thời `occluded=1` và `outside=1` → `pose_occ_out`.
   - Visible = `occluded=0`, `outside=0`, có x, y. Nếu số điểm Visible < 6 (`NGUONG_POSE_VISIBLE`), còn ít nhất một mốc đầu 1–5 Visible, mà không có `scope=UNCERTAIN_SCOPE` → `pose_thieu_scope`.
   - L = trái ảnh = số lẻ. Vai 6/7 và hông 12/13 lấy theo vị trí trên ảnh: cờ `pose_dao_lr` khi x(7) ≥ x(6) hoặc x(13) ≥ x(12) và cả hai điểm của cặp đều Visible.
   - Không cờ khuỷu/cổ tay bắt chéo: khi khoanh tay, cổ tay đi theo vai cùng tay nên x có thể đảo, vẫn hợp lệ.
3. **Kết quả ra**: gọi `flag("oms", image_id, "ann=<person_ann_id>", <quy_tac>, "cao", "Bài 4", <chi_tiet>)`, ghi vào `ket-qua/report_CAB-B01.csv` với cột `phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet`.
4. **Ràng buộc**: chỉ thư viện chuẩn và hằng số trong `cabin_chuan.py` (`MOC_DAU`, `NGUONG_POSE_VISIBLE`); chỉ viết trong `todo7_bai4_pose(L)`, không sửa TODO khác; không đọc ảnh, không sửa dữ liệu gốc; không dán ảnh người vào AI; kèm 5 ca sai (phải ra đủ 5 cờ) và 5 ca đúng (phải ra 0 cờ).

### 3. Kiểm thử 5 ca sai

| STT | Ca kiểm thử | Cờ mong muốn | Cờ thực tế | Kết quả |

|---|---|---|---|---|

| 1 | Thiếu skeleton | thieu_pose | thieu_pose | PASS |

| 2 | Occluded và Outside cùng bằng 1 | pose_occ_out | pose_occ_out | PASS |

| 3 | Thiếu UNCERTAIN_SCOPE | pose_thieu_scope | pose_thieu_scope | PASS |

| 4 | Đảo trái/phải hai vai | pose_dao_lr | pose_dao_lr | PASS |

| 5 | Đảo trái/phải hai hông | pose_dao_lr | pose_dao_lr | PASS |

### 4. Kiểm thử 5 ca đúng

| STT | Ca kiểm thử | Mong muốn | Thực tế | Kết quả |

|---|---|---|---|---|

| 1 | Skeleton đầy đủ 17 điểm hợp lệ | Không cờ | Không cờ | PASS |

| 2 | Điểm Occluded hợp lệ | Không cờ | Không cờ | PASS |

| 3 | Ít điểm Visible nhưng có UNCERTAIN_SCOPE | Không cờ | Không cờ | PASS |

| 4 | Người khoanh tay | Không cờ | Không cờ | PASS |

| 5 | Điểm Outside hợp lệ | Không cờ | Không cờ | PASS |

Kết quả kiểm thử giả lập: 10/10 PASS.

### 5. Kết quả trên lô luyện CAB-L01

| Chỉ số | Baseline | Sau TODO-7 |

|---|---:|---:|

| Tổng số cờ | 30 | 32 |

| Cờ đúng | 8 | 10 |

| Cờ nhầm | 22 | 22 |

| Precision | 26,7% | 31,2% |

| Recall | 30,8% | 38,5% |

Hai lỗi Pose được phát hiện chính xác:

- CAB-L01-023: ảnh 10, ann=54, pose_dao_lr.

- CAB-L01-025: ảnh 12, ann=69, pose_thieu_scope.

### 6. Đánh giá và kiểm soát kết quả AI

Code do AI hỗ trợ đã được kiểm tra cú pháp, đối chiếu với đáp án lô luyện và kiểm thử trên 10 tình huống giả lập. TODO-7 phát hiện đủ 2/2 lỗi Pose trong lô luyện, không phát sinh thêm cờ nhầm.

Chưa phát hiện sai sót trong phạm vi các ca đã kiểm thử. Tuy nhiên, kết quả này không đảm bảo công cụ chính xác tuyệt đối trên lô dữ liệu mới. Các cờ QC vẫn cần được người kiểm xác nhận trước khi đưa ra kết luận.

Không chỉnh sửa dữ liệu gốc và không cung cấp ảnh khuôn mặt cho AI.

### 7. Bằng chứng

- src/kiem_cabin.py

- test_pose.py

- ket-qua/test_pose_result.txt

- r_luyen_pose.csv

