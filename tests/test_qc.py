"""Tests for the Day 23 grading and viewer regressions."""

import csv
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import cham_report as grade
import kiem_cabin as qc
import xem


class GradingTest(unittest.TestCase):
    def setUp(self):
        self.truth = [
            {"ma": "a", "phan": "dms", "doi_tuong": "test", "vi_tri": "12-16",
             "loai": "nhan_mat_sai", "la_loi": "1", "mo_ta": "test"},
            {"ma": "b", "phan": "dms", "doi_tuong": "test", "vi_tri": "13-18",
             "loai": "trung_point_id", "la_loi": "1", "mo_ta": "test"},
        ]

    def flag(self, rule, position="14"):
        return {"phan": "dms", "doi_tuong": "test", "vi_tri": position, "quy_tac": rule}

    def test_overlapping_location_does_not_match_other_type(self):
        result = grade.cham([self.flag("unknown")], self.truth)
        self.assertFalse(result[2])
        self.assertEqual(result[5][grade.BAT_BUOC], 1)
        result = grade.cham([self.flag("ear_vs_nhan")], self.truth)
        self.assertEqual(result[4][grade.BAT_BUOC], 1)

    def test_duplicate_and_clip_warning_do_not_increase_recall(self):
        result = grade.cham([self.flag("ear_vs_nhan"), self.flag("ear_vs_nhan"), self.flag("ear_vs_nhan", "")],
                            self.truth)
        self.assertEqual(result[4][grade.BAT_BUOC], 1)
        self.assertEqual(result[5][grade.BAT_BUOC], 1)
        self.assertEqual(result[-1], 1)

    def test_optional_false_positive_does_not_lower_required_precision(self):
        result = grade.cham([self.flag("ear_vs_nhan"), {"phan": "oms", "doi_tuong": "99", "vi_tri": "ann=99", "quy_tac": "ghe_tre_khong_tre"},
                             self.flag("mar_vs_nhan", "99")], self.truth)
        self.assertEqual(result[5][grade.BAT_BUOC], 0)
        self.assertEqual(result[5][grade.DIEM_CONG], 2)

    def test_csv_bom_and_invalid_position(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "report.csv"
            with file.open("w", encoding="utf-8-sig", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=sorted(grade.COT_REPORT))
                writer.writeheader()
                writer.writerow(self.flag("ear_vs_nhan"))
            self.assertEqual(grade.doc_bang(file, grade.COT_REPORT), [self.flag("ear_vs_nhan")])
            file.write_text("phan,doi_tuong,vi_tri,quy_tac\ndms,test,bad,ear_vs_nhan\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "khoảng a-b"):
                grade.doc_bang(file, grade.COT_REPORT)

    def test_report_comparison_ignores_order_and_preserves_counts_and_evidence(self):
        a = {**self.flag("ear_vs_nhan"), "muc": "cao", "bai": "Day 23", "chi_tiet": "a"}
        b = {**a, "vi_tri": "16"}
        self.assertEqual(grade.doi_chieu_report([a, b], [b, a]), (0, 0))
        self.assertEqual(grade.doi_chieu_report([a, b], [a, a]), (1, 1))
        self.assertEqual(grade.doi_chieu_report([a], [{**a, "muc": "tb"}]), (1, 1))

    def test_thresholds_are_closed_at_lower_bound(self):
        for recall, precision, points in ((.85, .75, 40), (.7, .6, 28), (.5, .4, 15), (.499, .399, 0)):
            self.assertEqual(grade.diem_script(recall, precision), points)


class StudentToolsTest(unittest.TestCase):
    def test_missing_age_can_be_reported_alongside_duplicate_seat(self):
        with patch.object(qc, "FLAGS", []):
            qc.oms_bai1_co_ban({"ten_lop": {1: "person"}, "anh": {1: [
                {"id": 1, "category_id": 1, "attributes": {"seat": "S1", "belt": "fastened"}},
                {"id": 2, "category_id": 1, "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
            ]}})
            self.assertEqual({flag["quy_tac"] for flag in qc.FLAGS}, {"thieu_thuoc_tinh", "trung_ghe"})

    def test_ffmpeg_no_output_is_an_error(self):
        with patch.dict(sys.modules, {"cv2": None}), patch.object(
            xem.subprocess, "run", return_value=SimpleNamespace(returncode=0, stdout=b"", stderr=b"")
        ):
            with self.assertRaisesRegex(ValueError, "Không đọc được frame 9999"):
                xem.doc_frame("test.mp4", 9999)

    def test_todo5_todo6_and_bai3_bonus(self):
        # TODO-5: trung_point_id, thieu_skeleton, occ_va_out, dao_trai_phai
        pts = [
            {"group": "F1", "skeleton": "mattrai", "point_id": "14", "x": "200", "y": "50", "occluded": "0", "outside": "0"},
            {"group": "F1", "skeleton": "mattrai", "point_id": "14", "x": "205", "y": "50", "occluded": "1", "outside": "1"},
            {"group": "F1", "skeleton": "matphai", "point_id": "22", "x": "100", "y": "50", "occluded": "0", "outside": "0"},
        ]
        L5 = {"frames": {"c1": [{"frame": "0"}]}, "diem": {("c1", 0): pts}}
        with patch.object(qc, "FLAGS", []):
            qc.todo5_bai3_cau_truc(L5)
            self.assertEqual(
                {f["quy_tac"] for f in qc.FLAGS},
                {"trung_point_id", "thieu_skeleton", "occ_va_out", "dao_trai_phai"},
            )

        # TODO-6: thieu_mat_na, mat_na_phu_tay, mat_na_trung
        L6 = {
            "ten_lop": {1: "person", 4: "seatbelt"},
            "coco": {"images": [{"id": 1, "width": 100, "height": 100}]},
            "anh": {1: [
                {"id": 10, "category_id": 1, "bbox": [0, 0, 40, 40], "attributes": {"seat": "S1", "belt": "fastened"}},
                {"id": 11, "category_id": 1, "bbox": [50, 0, 40, 40], "attributes": {"seat": "S2", "belt": "fastened"}},
                {"id": 20, "category_id": 4, "bbox": [50, 0, 40, 40], "segmentation": [[50, 0, 90, 0, 90, 40, 50, 40]],
                 "attributes": {"part": "diagonal", "seat": "S2"}},
                {"id": 21, "category_id": 4, "bbox": [55, 5, 35, 35], "segmentation": [[55, 5, 90, 5, 90, 40, 55, 40]],
                 "attributes": {"part": "lap", "seat": "S2"}},
            ]},
            "pose": {11: {10: {"x": "60", "y": "20", "occluded": "0", "outside": "0"}}},
        }
        with patch.object(qc, "FLAGS", []):
            qc.todo6_bai2_mat_na(L6)
            self.assertEqual(
                {f["quy_tac"] for f in qc.FLAGS},
                {"thieu_mat_na", "mat_na_phu_tay", "mat_na_trung"},
            )


if __name__ == "__main__":
    unittest.main()
