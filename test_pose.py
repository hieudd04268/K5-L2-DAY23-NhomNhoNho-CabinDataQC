import sys
from copy import deepcopy

sys.path.insert(0, "src")
from kiem_cabin import todo7_bai4_pose, FLAGS

def tao_pose():
    return {
        i: {
            "x": "300" if i % 2 == 0 else "100",
            "y": str(100 + i * 10),
            "occluded": "0",
            "outside": "0",
            "scope": ""
        }
        for i in range(1, 18)
    }

def kiem_thu(ten, pose, expected):
    FLAGS.clear()
    L = {
        "ten_lop": {1: "person"},
        "anh": {1: [{"id": 100, "category_id": 1}]},
        "pose": {100: deepcopy(pose)}
    }

    todo7_bai4_pose(L)

    actual = sorted(f["quy_tac"] for f in FLAGS)
    ok = actual == sorted(expected)

    print(f"{'PASS' if ok else 'FAIL'} | {ten}")
    print(f"  Expected: {expected}")
    print(f"  Actual:   {actual}")
    return ok

tests = []

# 5 CA SAI

tests.append(("SAI 1 - Thieu skeleton", {}, ["thieu_pose"]))

p = tao_pose()
p[10]["occluded"] = "1"
p[10]["outside"] = "1"
tests.append(("SAI 2 - Occluded va Outside", p, ["pose_occ_out"]))

p = tao_pose()
for i in range(6, 18):
    p[i]["occluded"] = "1"
tests.append(("SAI 3 - Thieu scope", p, ["pose_thieu_scope"]))

p = tao_pose()
p[6]["x"], p[7]["x"] = p[7]["x"], p[6]["x"]
tests.append(("SAI 4 - Dao vai", p, ["pose_dao_lr"]))

p = tao_pose()
p[12]["x"], p[13]["x"] = p[13]["x"], p[12]["x"]
tests.append(("SAI 5 - Dao hong", p, ["pose_dao_lr"]))

# 5 CA DUNG

tests.append(("DUNG 1 - Day du 17 diem", tao_pose(), []))

p = tao_pose()
p[10]["occluded"] = "1"
tests.append(("DUNG 2 - Occluded hop le", p, []))

p = tao_pose()
for i in range(1, 18):
    p[i]["scope"] = "UNCERTAIN_SCOPE"
for i in range(6, 18):
    p[i]["occluded"] = "1"
tests.append(("DUNG 3 - Co UNCERTAIN_SCOPE", p, []))

p = tao_pose()
p[10]["x"], p[11]["x"] = p[11]["x"], p[10]["x"]
tests.append(("DUNG 4 - Khoanh tay", p, []))

p = tao_pose()
p[17]["outside"] = "1"
p[17]["x"] = ""
p[17]["y"] = ""
tests.append(("DUNG 5 - Outside hop le", p, []))

passed = sum(kiem_thu(*t) for t in tests)

print("=" * 50)
print(f"KET QUA: {passed}/{len(tests)} PASS")
print("=" * 50)

sys.exit(0 if passed == len(tests) else 1)
