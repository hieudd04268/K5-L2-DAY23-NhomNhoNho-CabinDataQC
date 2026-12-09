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
    def test_todo3_checks_event_mismatch_missing_event_invalid_values_and_overlap(self):
        frames = []
        for frame in range(62):
            frames.append({
                "clip": "test",
                "frame": str(frame),
                "eye": "closed" if frame < 16 else "open",
                "mouth": "yawn" if 32 <= frame < 62 else "closed",
                "head": "invalid" if frame == 0 else "front",
                "gaze": "road",
            })
        events = [
            {"row": "1", "clip": "test", "event": "eyes_closed", "start": "0", "end": "15"},
            {"row": "2", "clip": "test", "event": "eyes_closed", "start": "16", "end": "31"},
            {"row": "3", "clip": "test", "event": "phone", "start": "70", "end": "99"},
            {"row": "4", "clip": "test", "event": "phone", "start": "90", "end": "119"},
        ]
        with patch.object(qc, "FLAGS", []):
            qc.todo3_dms_su_kien_vs_frame({
                "frames": {"test": frames},
                "events": {"test": events},
            })
            flags = qc.FLAGS

        found = {(item["quy_tac"], item["vi_tri"]) for item in flags}
        self.assertIn(("su_kien_vs_frame", "16-31"), found)
        self.assertIn(("frame_thieu_su_kien", "32-61"), found)
        self.assertIn(("gia_tri_khong_hop_le", "0"), found)
        self.assertIn(("chong_lan", "90-99"), found)
        self.assertNotIn(("su_kien_vs_frame", "0-15"), found)

    def test_todo3_uses_half_coverage_and_does_not_join_runs_across_frame_gaps(self):
        frames = []
        for frame in list(range(30)) + list(range(31, 61)):
            frames.append({
                "clip": "test",
                "frame": str(frame),
                "eye": "open",
                "mouth": "yawn" if frame < 15 else "closed",
                "head": "front",
                "gaze": "road",
            })
        events = [{"row": "1", "clip": "test", "event": "yawn", "start": "0", "end": "29"}]
        with patch.object(qc, "FLAGS", []):
            qc.todo3_dms_su_kien_vs_frame({
                "frames": {"test": frames},
                "events": {"test": events},
            })
            flags = qc.FLAGS

        self.assertFalse(any(item["quy_tac"] == "su_kien_vs_frame" for item in flags))
        self.assertFalse(any(item["quy_tac"] == "frame_thieu_su_kien" for item in flags))

    def test_todo3_leaves_short_or_reversed_events_to_basic_event_checker(self):
        frames = [
            {"clip": "test", "frame": str(frame), "eye": "open", "mouth": "closed",
             "head": "front", "gaze": "phone"}
            for frame in range(100, 240)
        ]
        events = [
            {"row": "1", "clip": "test", "event": "eyes_closed", "start": "100", "end": "105"},
            {"row": "2", "clip": "test", "event": "phone", "start": "239", "end": "100"},
        ]
        with patch.object(qc, "FLAGS", []):
            qc.todo3_dms_su_kien_vs_frame({
                "frames": {"test": frames},
                "events": {"test": events},
            })
            flags = qc.FLAGS

        self.assertFalse(any(item["quy_tac"] in {"su_kien_vs_frame", "frame_thieu_su_kien"}
                             for item in flags))

    def test_todo4_uses_per_clip_and_per_eye_open_baselines_and_five_frame_runs(self):
        frames = {}
        points = {}
        for clip, left_baseline, right_baseline in (
            ("wide", 0.5, 0.2),
            ("narrow", 0.2, 0.2),
            ("short", 0.5, 0.2),
        ):
            for frame in range(30):
                frames.setdefault(clip, []).append({
                    "clip": clip, "frame": str(frame), "eye": "open",
                })
                left_ear = 0.1 if clip == "wide" and 10 <= frame < 15 else left_baseline
                right_ear = 0.1 if clip == "wide" and 10 <= frame < 15 else right_baseline
                if clip == "short" and 10 <= frame < 14:
                    left_ear = 0.1
                points[(clip, frame)] = self._ear_points(left_ear, right_ear)

        with patch.object(qc, "FLAGS", []):
            qc.todo4_dms_ear({"frames": frames, "diem": points})
            flags = qc.FLAGS

        self.assertEqual(
            [(item["doi_tuong"], item["vi_tri"], item["chi_tiet"].split(":")[0]) for item in flags],
            [("wide", "10-14", "mattrai")],
        )

    def test_todo4_requires_an_open_eye_ear_baseline(self):
        with self.assertRaisesRegex(ValueError, "không tính được EAR tham chiếu"):
            qc.todo4_dms_ear({
                "frames": {"test": [{"clip": "test", "frame": "0", "eye": "closed"}]},
                "diem": {("test", 0): self._ear_points(0.3, 0.3)},
            })

    def test_todo5_flags_duplicate_point_ids_and_occluded_outside_runs(self):
        points = {}
        for frame in range(40, 50):
            points[("test", frame)] = [
                {"group": "F1", "point_id": "20", "occluded": "0", "outside": "0"},
                {"group": "F1", "point_id": "20", "occluded": "0", "outside": "0"},
                {"group": "F2", "point_id": "20", "occluded": "0", "outside": "0"},
            ]
        for frame in range(300, 311):
            points[("test", frame)] = [
                {"group": "F1", "point_id": "33", "occluded": "1", "outside": "1"},
            ]
        points[("test", 311)] = [
            {"group": "F1", "point_id": "33", "occluded": "1", "outside": "0"},
        ]
        with patch.object(qc, "FLAGS", []):
            qc.todo5_bai3_cau_truc({"diem": points})
            flags = qc.FLAGS

        self.assertEqual(
            {(item["quy_tac"], item["vi_tri"]) for item in flags},
            {("trung_point_id", "40-49"), ("occ_va_out", "300-310")},
        )

    def test_optional_mar_and_scenario_checks(self):
        frames = []
        points = {}
        for frame in range(25):
            frames.append({
                "clip": "test", "frame": str(frame),
                "mouth": "yawn" if 15 <= frame < 25 else "closed",
            })
            value = 0.8 if 2 <= frame < 14 or 15 <= frame < 25 else 0.1
            points[("test", frame)] = self._mar_points(value)
        with patch.object(qc, "FLAGS", []):
            qc.tuychon_dms_mar_kich_ban({
                "frames": {"test": frames},
                "diem": points,
                "manifest": [{"file": "folder/test.mp4", "scenario": "DMS-01"}],
                "kich_ban": {
                    "DMS-01": {"su_kien_ky_vong": "yawn=1;phone=1"},
                },
                "events": {"test": [{"event": "yawn"}]},
            })
            flags = qc.FLAGS

        self.assertEqual(
            [(item["quy_tac"], item["vi_tri"]) for item in flags],
            [("mar_vs_nhan", "2-13"), ("lech_kich_ban", "")],
        )
        self.assertIn("'yawn': 1", flags[1]["chi_tiet"])
        self.assertIn("'phone': 1", flags[1]["chi_tiet"])

    def test_optional_mar_requires_ten_consecutive_frames_and_ignores_missing_points(self):
        frames = [
            {"clip": "test", "frame": str(frame), "mouth": "closed"}
            for frame in range(12)
        ]
        points = {
            ("test", frame): self._mar_points(0.8)
            for frame in list(range(5)) + list(range(6, 11))
        }
        with patch.object(qc, "FLAGS", []):
            qc.tuychon_dms_mar_kich_ban({
                "frames": {"test": frames},
                "diem": points,
                "manifest": [{"file": "test.mp4", "scenario": "DMS-01"}],
                "kich_ban": {"DMS-01": {"su_kien_ky_vong": "-"}},
                "events": {"test": []},
            })
            flags = qc.FLAGS
        self.assertFalse(any(item["quy_tac"] == "mar_vs_nhan" for item in flags))
        self.assertFalse(any(item["quy_tac"] == "lech_kich_ban" for item in flags))

    @staticmethod
    def _mar_points(value):
        return [
            {"point_id": "42", "x": "0", "y": "0", "outside": "0"},
            {"point_id": "46", "x": "10", "y": "0", "outside": "0"},
            {"point_id": "44", "x": "5", "y": "0", "outside": "0"},
            {"point_id": "48", "x": "5", "y": str(value * 10), "outside": "0"},
        ]

    @staticmethod
    def _ear_points(left_ear, right_ear):
        points = []
        for point_ids, ear in (
            ((14, 15, 17, 18, 19, 21), left_ear),
            ((22, 23, 25, 26, 27, 29), right_ear),
        ):
            first, upper_one, upper_two, second, lower_two, lower_one = point_ids
            points.extend([
                {"point_id": str(first), "x": "0", "y": "0", "outside": "0"},
                {"point_id": str(second), "x": "10", "y": "0", "outside": "0"},
                {"point_id": str(upper_one), "x": "2", "y": "0", "outside": "0"},
                {"point_id": str(lower_one), "x": "2", "y": str(ear * 10), "outside": "0"},
                {"point_id": str(upper_two), "x": "8", "y": "0", "outside": "0"},
                {"point_id": str(lower_two), "x": "8", "y": str(ear * 10), "outside": "0"},
            ])
        return points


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


if __name__ == "__main__":
    unittest.main()
