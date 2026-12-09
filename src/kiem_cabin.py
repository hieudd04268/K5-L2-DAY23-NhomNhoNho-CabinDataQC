"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics, sys
from collections import Counter, defaultdict
import numpy as np
from PIL import Image, ImageDraw

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"].get((clip, frame), []) if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Chỉ bắt dạng Ho_Ten và chữ GPS."""
    bt = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+|GPS|gps")
    for r in L["manifest"]:
        if bt.search(r["file"] + " " + r["ghi_chu"]):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh", "cao", "Ô 2", "DANH TINH")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    O_TICK = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for r in L["manifest"]:
        if r["source"].strip() != "real":          # synthetic: không có người thật, không cần phiếu
            continue
        f, cid, pid = r["file"], r["consent_id"].strip(), r["person_id"].strip()
        if not cid:
            flag("hoso", f, "consent_id", "thieu_phieu", "cao", "Ô 2",
                 f"clip thật {pid} không có consent_id")
            continue
        p = L["phieu"].get(cid)
        if p is None:
            flag("hoso", f, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2",
                 f"{cid} không có trong phieu_dong_y.csv")
            continue
        if p["person_id"].strip() != pid:
            flag("hoso", f, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"{cid} thuộc {p['person_id']} nhưng clip là của {pid}")
            continue
        loi = []
        thieu = [k for k in O_TICK if p.get(k, "").strip() != "1"]
        if thieu:
            loi.append("thiếu tick " + ",".join(thieu))
        if p.get("nguoi_tick", "").strip() != "nguoi_tham_gia":
            loi.append(f"nguoi_tick={p.get('nguoi_tick')} (không tự nguyện)")
        if p.get("trang_thai", "").strip() == "da_rut":
            loi.append(f"đã rút {p.get('ngay_rut', '')}".strip())
        if loi:
            flag("hoso", f, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2",
                 f"{cid}: " + "; ".join(loi))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    nguon = {r["file"]: r["source"].strip() for r in L["manifest"]}
    nguoi_cua = {r["file"]: r["person_id"].strip() for r in L["manifest"]}

    # a1) synthetic không được nằm trong tập test
    for f, split in L["chia_tap"].items():
        if split.strip() == "test" and nguon.get(f, "real") != "real":
            flag("hoso", f, "split", "synth_trong_test", "cao", "Ô 3",
                 "dữ liệu synthetic nằm trong tập test")

    # a2) một người không được có clip ở cả train và test
    tap_cua = defaultdict(lambda: defaultdict(list))   # person_id -> split -> [file]
    for f, split in L["chia_tap"].items():
        pid = nguoi_cua.get(f)
        if pid:
            tap_cua[pid][split.strip()].append(f)
    for pid, theo_tap in sorted(tap_cua.items()):
        if "train" in theo_tap and "test" in theo_tap:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3",
                 f"train={len(theo_tap['train'])} clip, test: {';'.join(sorted(theo_tap['test']))}")

    # b) ma trận phủ: đếm clip THẬT theo (phụ kiện, ánh sáng)
    mt = L["muc_tieu"]
    can = mt["muc_tieu_moi_o"]
    dem = Counter()
    for r in L["manifest"]:
        if r["source"].strip() != "real":
            continue
        nguoi = L["nguoi"].get(r["person_id"].strip())
        if nguoi is None:
            continue
        dem[(nguoi["phu_kien"].strip(), r["light"].strip())] += 1
    for pk in mt["hang"]:
        for light in mt["cot"]:
            n = dem[(pk, light)]
            if n < can:
                flag("hoso", "ma_tran", f"{pk}|{light}", "o_thieu", "tb", "Ô 1",
                     f"{pk} × {light}: {n} clip thật < mục tiêu {can}")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    nhan_su_kien = {
        "eyes_closed": ("eye", "closed"),
        "yawn": ("mouth", "yawn"),
        "phone": ("gaze", "phone"),
    }

    for clip, frames in L["frames"].items():
        for r in frames:
            frame = int(r["frame"])
            for cot, gia_tri in GIA_TRI.items():
                if r.get(cot, "") not in gia_tri:
                    flag("dms", clip, str(frame), "gia_tri_khong_hop_le", "cao", "DMS",
                         f"frame {frame}: {cot}={r.get(cot, '')!r} ngoài tập giá trị")

        # Chia thành các đoạn frame liên tục để không gộp nhầm qua khoảng trống.
        cac_doan = []
        doan = []
        for r in frames:
            frame = int(r["frame"])
            if doan and frame != int(doan[-1]["frame"]) + 1:
                cac_doan.append(doan)
                doan = []
            doan.append(r)
        if doan:
            cac_doan.append(doan)

        events = L["events"].get(clip, [])
        su_kien_hop_le = []
        su_kien_dao = []
        for e in events:
            ten = e["event"].strip()
            start, end = int(e["start"]), int(e["end"])
            if ten not in SU_KIEN:
                flag("dms", clip, f"{start}-{end}", "gia_tri_khong_hop_le", "cao", "DMS",
                     f"dòng {e.get('row', '?')}: event={ten!r} ngoài tập sự kiện")
                continue
            if end < start:
                su_kien_dao.append((ten, end, start))
                continue
            su_kien_hop_le.append((ten, start, end, e))

            if end - start + 1 < SO_FRAME_TOI_THIEU[ten]:
                continue
            cot, nhan = nhan_su_kien[ten]
            trong_doan = [r for r in frames if start <= int(r["frame"]) <= end]
            if not trong_doan:
                continue
            so_khop = sum(r.get(cot, "") == nhan for r in trong_doan)
            sai = (any(r.get("eye") == "open" for r in trong_doan)
                   if ten == "eyes_closed"
                   else so_khop * 2 < len(trong_doan))
            if sai:
                flag("dms", clip, f"{start}-{end}", "su_kien_vs_frame", "cao", "DMS",
                     f"dòng {e.get('row', '?')}: {ten} khớp {so_khop}/{len(trong_doan)} frame {cot}={nhan}")

        for doan in cac_doan:
            for ten, (cot, nhan) in nhan_su_kien.items():
                nguong = SO_FRAME_TOI_THIEU[ten]
                for i, j in runs([r.get(cot, "") == nhan for r in doan]):
                    so_frame = j - i + 1
                    if so_frame < nguong:
                        continue
                    start, end = int(doan[i]["frame"]), int(doan[j]["frame"])
                    co_su_kien = any(
                        event_ten == ten
                        and max(0, min(end, event_end) - max(start, event_start) + 1) * 2 >= so_frame
                        for event_ten, event_start, event_end, _ in su_kien_hop_le
                    )
                    co_su_kien_dao = any(
                        event_ten == ten
                        and max(0, min(end, event_end) - max(start, event_start) + 1) * 2 >= so_frame
                        for event_ten, event_start, event_end in su_kien_dao
                    )
                    if not co_su_kien and not co_su_kien_dao:
                        flag("dms", clip, f"{start}-{end}", "frame_thieu_su_kien", "cao", "DMS",
                             f"{cot}={nhan} liên tục {so_frame} frame, không có sự kiện {ten} phủ ít nhất một nửa")

        for index, (ten, start, end, event) in enumerate(su_kien_hop_le):
            for other_ten, other_start, other_end, other_event in su_kien_hop_le[index + 1:]:
                if ten == other_ten and max(start, other_start) <= min(end, other_end):
                    overlap_start, overlap_end = max(start, other_start), min(end, other_end)
                    flag("dms", clip, f"{overlap_start}-{overlap_end}", "chong_lan", "cao", "DMS",
                         f"dòng {event.get('row', '?')} và {other_event.get('row', '?')}: "
                         f"hai sự kiện {ten} chồng nhau")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    for clip, frames in L["frames"].items():
        ear_theo_mat = {"mattrai": [], "matphai": []}
        for r in frames:
            frame = int(r["frame"])
            diem = diem_dung_duoc(L, clip, frame)
            for mat in ear_theo_mat:
                ear_theo_mat[mat].append(ear_mat(diem, mat))

        for mat, ears in ear_theo_mat.items():
            ear_mo = [ear for r, ear in zip(frames, ears)
                      if r.get("eye") == "open" and ear is not None]
            if not ear_mo:
                raise ValueError(f"{clip}: không tính được EAR tham chiếu cho {mat} ở frame eye=open")

            trung_vi = statistics.median(ear_mo)
            nguong = trung_vi * 0.45
            frame_thap = [
                int(r["frame"])
                for r, ear in zip(frames, ears)
                if r.get("eye") == "open" and ear is not None and ear < nguong
            ]
            for start, end in gop_frame(frame_thap):
                if end - start + 1 >= 5:
                    flag("dms", clip, f"{start}-{end}", "ear_vs_nhan", "cao", "DMS",
                         f"{mat}: EAR < 45% trung vị mắt mở của clip "
                         f"({trung_vi:.4f}; ngưỡng {nguong:.4f})")

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    tat_ca_sk = set(SKELETON)
    for clip, frs in L["frames"].items():
        loi = defaultdict(list)
        for r in frs:
            f = int(r["frame"])
            ps = L["diem"][(clip, f)]
            theo_nhom = defaultdict(list)
            for p in ps:
                theo_nhom[p["group"]].append(p["point_id"])
            if any(len(v) != len(set(v)) for v in theo_nhom.values()):
                loi["trung_point_id"].append(f)
            if tat_ca_sk - {p["skeleton"] for p in ps}:
                loi["thieu_skeleton"].append(f)
            if any(p["occluded"] == "1" and p["outside"] == "1" for p in ps):
                loi["occ_va_out"].append(f)
            d = diem_dung_duoc(L, clip, f)
            for trai, phai in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
                xl = [d[i][0] for i in SKELETON[trai] if i in d]
                xr = [d[i][0] for i in SKELETON[phai] if i in d]
                if xl and xr and statistics.mean(xl) >= statistics.mean(xr):
                    loi["dao_trai_phai"].append(f)
                    break
        for qt, fs in loi.items():
            for s, e in gop_frame(fs):
                flag("dms", clip, f"{s}-{e}", qt, "cao", "Bài 3", f"{qt} ({e - s + 1} frame)")

def _ve_mat_na(ann, w, h):
    im = Image.new("1", (w, h), 0)
    ve = ImageDraw.Draw(im)
    for poly in ann.get("segmentation") or []:
        if len(poly) >= 6:
            ve.polygon(poly, fill=1)
    return np.asarray(im, dtype=bool)

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    ten = L["ten_lop"]
    kt = {im["id"]: (im["width"], im["height"]) for im in L["coco"]["images"]}
    for img, anns in L["anh"].items():
        w, h = kt[img]
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        belts = [a for a in anns if ten[a["category_id"]] == "seatbelt"]
        diags = [b for b in belts if b.get("attributes", {}).get("part") == "diagonal"]
        ghe_co_day = {b.get("attributes", {}).get("seat") for b in diags}

        for p in persons:
            at = p.get("attributes", {})
            if at.get("belt") != "fastened":
                continue
            px, py, pw, ph = p["bbox"]
            co_day_trong_hop = any(
                px <= b["bbox"][0] + b["bbox"][2] / 2 <= px + pw
                and py <= b["bbox"][1] + b["bbox"][3] / 2 <= py + ph
                for b in diags
            )
            pose = L["pose"].get(p["id"], {})
            # Nếu cả hai vai đều bị che thì không thể vẽ dây chéo (đó là lỗi belt_khong_can_cu)
            vai_co = [pose[k] for k in (6, 7) if k in pose]
            ca_hai_vai_che = len(vai_co) == 2 and all(r["occluded"] != "0" or r["outside"] != "0" for r in vai_co)
            if at.get("seat") not in ghe_co_day and not co_day_trong_hop and not ca_hai_vai_che:
                flag("oms", img, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                     f"ghế {at.get('seat')}: belt=fastened nhưng thiếu mặt nạ diagonal")

        masks = {b["id"]: _ve_mat_na(b, w, h) for b in belts}
        areas = {bid: int(m.sum()) for bid, m in masks.items()}

        da_co_tay = set()
        for p in persons:
            pose = L["pose"].get(p["id"], {})
            for pt in (10, 11):
                r = pose.get(pt)
                if not r or r["x"] == "" or r["occluded"] != "0" or r["outside"] != "0":
                    continue
                x, y = int(round(float(r["x"]))), int(round(float(r["y"])))
                if not (0 <= x < w and 0 <= y < h):
                    continue
                for b in diags:
                    if masks[b["id"]][y, x] and (b["id"], p["id"]) not in da_co_tay:
                        da_co_tay.add((b["id"], p["id"]))
                        flag("oms", img, f"ann={b['id']};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                             f"cổ tay {pt} Visible nằm trong mặt nạ dây chéo {b['id']}")

        for i, b1 in enumerate(belts):
            for b2 in belts[i + 1:]:
                m = min(areas[b1["id"]], areas[b2["id"]])
                if m > 0:
                    giao = int((masks[b1["id"]] & masks[b2["id"]]).sum())
                    if giao > 0.3 * m:
                        flag("oms", img, f"ann={b1['id']};{b2['id']}", "mat_na_trung", "cao", "Bài 2",
                             f"trùng {giao}/{m} px ({giao / m:.0%})")

def todo7_bai4_pose(L):
    """TODO-7: Kiem tra chat luong pose 17 diem."""
    ten = L["ten_lop"]

    def visible(p):
        return (
            p.get("occluded") == "0"
            and p.get("outside") == "0"
            and p.get("x") not in ("", None)
            and p.get("y") not in ("", None)
        )

    for img, anns in L["anh"].items():
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue

            aid = a["id"]
            vi_tri = f"ann={aid}"
            pose = L["pose"].get(aid, {})

            # 1. Kiem tra thieu skeleton
            if not pose:
                flag(
                    "oms", img, vi_tri,
                    "thieu_pose", "cao", "Bài 4",
                    "Person khong co skeleton"
                )
                continue

            # 2. Kiem tra occluded va outside
            bad = [
                pid for pid, p in pose.items()
                if p.get("occluded") == "1"
                and p.get("outside") == "1"
            ]

            if bad:
                flag(
                    "oms", img, vi_tri,
                    "pose_occ_out", "cao", "Bài 4",
                    f"Diem mau thuan: {bad}"
                )

            # 3. Kiem tra UNCERTAIN_SCOPE
            n_visible = sum(
                visible(p) for p in pose.values()
            )

            has_head = any(
                pid in pose and visible(pose[pid])
                for pid in MOC_DAU
            )

            has_scope = any(
                p.get("scope", "").strip()
                == "UNCERTAIN_SCOPE"
                for p in pose.values()
            )

            if (
                n_visible < NGUONG_POSE_VISIBLE
                and has_head
                and not has_scope
            ):
                flag(
                    "oms", img, vi_tri,
                    "pose_thieu_scope", "cao", "Bài 4",
                    f"Chi {n_visible}/17 diem Visible, "
                    "thieu UNCERTAIN_SCOPE"
                )

            # 4. Kiem tra dao trai/phai
            bad_pairs = []

            for right, left in [(6, 7), (12, 13)]:
                if right not in pose or left not in pose:
                    continue

                pr = pose[right]
                pl = pose[left]

                if not visible(pr) or not visible(pl):
                    continue

                if float(pl["x"]) >= float(pr["x"]):
                    bad_pairs.append(f"{right}-{left}")

            if bad_pairs:
                flag(
                    "oms", img, vi_tri,
                    "pose_dao_lr", "cao", "Bài 4",
                    "Dao trai/phai: " + ", ".join(bad_pairs)
                )


# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    pass

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    nguong_mar = 0.6
    kich_ban_theo_clip = {}
    for r in L["manifest"]:
        ten_file = os.path.basename(r["file"].strip())
        if not ten_file.lower().endswith(".mp4"):
            continue
        clip = os.path.splitext(ten_file)[0]
        scenario = r["scenario"].strip()
        if scenario not in L["kich_ban"]:
            raise ValueError(f"{clip}: scenario {scenario!r} không có trong kich_ban.csv")
        kich_ban_theo_clip[clip] = scenario

    for clip, frames in L["frames"].items():
        frame_mar_cao = []
        for r in frames:
            frame = int(r["frame"])
            value = mar(diem_dung_duoc(L, clip, frame))
            if value is not None and value >= nguong_mar and r.get("mouth") != "yawn":
                frame_mar_cao.append(frame)
        for start, end in gop_frame(frame_mar_cao):
            if end - start + 1 >= 10:
                flag("dms", clip, f"{start}-{end}", "mar_vs_nhan", "tb", "DMS",
                     f"MAR >= {nguong_mar:.1f} liên tục {end - start + 1} frame nhưng mouth != yawn")

        scenario = kich_ban_theo_clip.get(clip)
        if scenario is None:
            raise ValueError(f"{clip}: không tìm thấy dòng manifest video để đối chiếu kịch bản")
        expected_text = L["kich_ban"][scenario]["su_kien_ky_vong"].strip()
        expected = Counter()
        if expected_text != "-":
            try:
                for item in expected_text.split(";"):
                    event, count = item.strip().split("=", 1)
                    expected[event.strip()] += int(count.strip())
            except (ValueError, TypeError) as error:
                raise ValueError(
                    f"{scenario}: su_kien_ky_vong không hợp lệ: {expected_text!r}"
                ) from error

        actual = Counter(e["event"].strip() for e in L["events"].get(clip, []))
        if actual != expected:
            flag("dms", clip, "", "lech_kich_ban", "tb", "DMS",
                 f"{scenario}: kỳ vọng {dict(expected) or '-'}, đã gán {dict(actual) or '-'}")

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    pass

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    mat_ids = SKELETON["mattrai"] + SKELETON["matphai"]
    mui_ids = SKELETON["songmui"]
    mieng_ids = SKELETON["moingoai"] + SKELETON["moitrong"]

    for clip, frs in L["frames"].items():
        ngoai, nhay, doc = [], [], []
        prev_f, prev_d, prev_loi_khac = None, None, False
        for r in frs:
            f = int(r["frame"])
            x1, y1, x2, y2 = float(r["face_x1"]), float(r["face_y1"]), float(r["face_x2"]), float(r["face_y2"])
            w = x2 - x1
            d = diem_dung_duoc(L, clip, f)

            la_ngoai = any(x < x1 or x > x2 or y < y1 or y > y2 for x, y in d.values())
            if la_ngoai:
                ngoai.append(f)

            la_dao = any(
                (xl := [d[i][0] for i in SKELETON[t] if i in d])
                and (xr := [d[i][0] for i in SKELETON[p] if i in d])
                and statistics.mean(xl) >= statistics.mean(xr)
                for t, p in (("mattrai", "matphai"), ("longmaytrai", "longmayphai"))
            )
            loi_khac = la_ngoai or la_dao

            if prev_d is not None and f == prev_f + 1 and w > 0 and not loi_khac and not prev_loi_khac:
                for ids in SKELETON.values():
                    chung = [i for i in ids if i in d and i in prev_d]
                    if chung:
                        cx = statistics.mean(d[i][0] for i in chung)
                        cy = statistics.mean(d[i][1] for i in chung)
                        px = statistics.mean(prev_d[i][0] for i in chung)
                        py = statistics.mean(prev_d[i][1] for i in chung)
                        if math.hypot(cx - px, cy - py) > 0.1 * w:
                            nhay.append(f)
                            break

            ym = [d[i][1] for i in mat_ids if i in d]
            yn = [d[i][1] for i in mui_ids if i in d]
            ymi = [d[i][1] for i in mieng_ids if i in d]
            if ym and yn and ymi and not (statistics.mean(ym) < statistics.mean(yn) < statistics.mean(ymi)):
                doc.append(f)

            prev_f, prev_d, prev_loi_khac = f, d, loi_khac

        for qt, muc, fs in (("diem_ngoai_hop", "tb", ngoai), ("nhay_diem", "tb", nhay), ("thu_tu_doc", "thap", doc)):
            for s, e in gop_frame(fs):
                flag("dms", clip, f"{s}-{e}", qt, muc, "Bài 3 (+)", f"{qt} ({e - s + 1} frame)")

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    try:  # console Windows (cp1252) không in được tiếng Việt
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    L = nap_lo(a.lo)
    # hoso_thieu_phieu_co_ban đã được thay bằng todo1_hoso_phieu (TODO-1)
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
