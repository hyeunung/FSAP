# -*- coding: utf-8 -*-
"""DP-6 해석부: 바뀐 하중 부품 STEP 17개(HMI 판 · 받침판 · LC 받침 2 · 받이 L 2 · 귀판 2 · 사이 블록 · 고리 · 팔 블록 · 핀 P ·
완충 브래킷 2 · 패드 2 · 윗 멈춤 블록)와 그대로인 이웃(T형 L P_M07_LBRKT_PX_PZ · H형 L 2)에서 상자 · 원통(구멍 · 굽힘 R) · 평면 자리를 읽는다.
CAD 안 씀(E-18 "손계산의 단면은 가정하지 말고 측정 자료의 최소 단면으로"). 읽는 법은 detail_DP-3_stepgeo.py(parse · holes)와 detail_DP-5_stepgeo.py(planes)와 같다.
전(v2.30.6 스냅샷): tools/out/detail/stepout/<품번>.step   후(v2.33.1): tools/out/detail/DP-6/stepout/<품번>.step
실행: python -X utf8 -B fea/cases/detail_DP-6_stepgeo.py -> fea/results/detail_DP-6_stepgeo.json"""
import re, json, os, hashlib
ROOT = "C:/Users/hyeun/OneDrive/Documents/workspace/FSAP"
NEW = ROOT + "/tools/out/detail/DP-6/stepout"
SNAP = ROOT + "/tools/out/detail/stepout"
src = open(ROOT + "/fea/cases/detail_DP-3_stepgeo.py", encoding="utf-8").read()
head = src.split("\nR = {}\n")[0]                       # parse · holes · count 함수부만
ns = {}
exec(compile(head, "detail_DP-3_stepgeo.py(함수부)", "exec"), ns)
holes, parse = ns["holes"], ns["parse"]


def planes(p):
    """평면 자리(축에 나란한 것만): 축 · 좌표."""
    t = open(p, encoding="utf-8", errors="ignore").read()
    t = re.sub(r"\s*\n\s*", "", t)
    ents = dict(re.findall(r"#(\d+)\s*=\s*([^;]*);", t))
    pts, dirs = {}, {}
    for k, v in ents.items():
        m = re.match(r"CARTESIAN_POINT\s*\('[^']*',\s*\(([^)]*)\)\)", v)
        if m: pts[k] = tuple(float(x) for x in m.group(1).split(",")); continue
        m = re.match(r"DIRECTION\s*\('[^']*',\s*\(([^)]*)\)\)", v)
        if m: dirs[k] = tuple(float(x) for x in m.group(1).split(","))
    out = set()
    for v in ents.values():
        m = re.match(r"PLANE\s*\('[^']*',\s*#(\d+)\)", v)
        if not m: continue
        a = re.match(r"AXIS2_PLACEMENT_3D\s*\('[^']*',\s*#(\d+),\s*#(\d+)", ents[m.group(1)])
        o, d = pts[a.group(1)], dirs[a.group(2)]
        ai = max(range(3), key=lambda i: abs(d[i]))
        if abs(abs(d[ai]) - 1) < 1e-6: out.add(("XYZ"[ai], round(o[ai], 3)))
    return sorted(out)


def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]


CHANGED = ["P_M08_HMI_PLATE_SM", "P_M08_HMI_MOUNT_ML", "P_M08_LC_BRKT_FR_SM_1", "P_M08_LC_BRKT_FR_SM_2", "P_RX12C2_LBRK_COL_U", "P_RX12C2_LBRK_COL_L",
           "P_RX12C1_GS_LUG_O", "P_RX12C1_GS_SPC_BLK", "P_RXDC02_GS_SPACER_PO", "P_RX12C1_GS_LUG", "P_RX12C1_GS_ARM_BLK", "P_RX12C1_GS_PIN_P",
           "P_RX12C1_BUMP_BRKT_A", "P_RX12C1_BUMP_BRKT_B", "P_RX12C1_BUMP_PAD_A", "P_RX12C1_BUMP_PAD_B", "P_RX12C1_UPSTOP_BLK"]
SAME = {"P_M07_LBRKT_PX_PZ": [SNAP + "/P_M07_LBRKT_PX_PZ.step", ROOT + "/tools/out/mech_M07-K1/stepout/P_M07_LBRKT_PX_PZ.step"],
        "P_M08_LBRK_H1_SM": [SNAP + "/P_M08_LBRK_H1_SM.step"], "P_M08_LBRK_H2_SM": [SNAP + "/P_M08_LBRK_H2_SM.step"]}
R = {}
for name in CHANGED + list(SAME):
    if name in CHANGED:
        new = NEW + "/" + name + ".step"; old = SNAP + "/" + name + ".step"
    else:
        new = next((p for p in SAME[name] if os.path.exists(p)), None); old = None
        if new is None: R[name] = {"missing": SAME[name]}; print(name, "STEP 없음"); continue
    h = holes(new)
    R[name] = {"file": new.replace(ROOT + "/", ""), "sha256_16": sha(new), "bytes": os.path.getsize(new), "new": h, "planes_new": planes(new)}
    if old and os.path.exists(old):
        R[name]["old"] = holes(old); R[name]["planes_old"] = planes(old); R[name]["old_file"] = old.replace(ROOT + "/", "")
    print(name, "상자", h["bbox"], "크기", h["size"], "원통", len(h["cyl"]))
    for c in h["cyl"]: print("   원통", c["axis"], "r", c["r"], "가운데", c["center"], c["from"], "~", c["to"])
    pl = {}
    for a, v in R[name]["planes_new"]: pl.setdefault(a, []).append(v)
    for a in "XYZ": print("   평면", a, pl.get(a, [])[:30])
    if "old" in R[name]:
        print("   전 상자", R[name]["old"]["bbox"], "전 원통 수", len(R[name]["old"]["cyl"]))
json.dump(R, open(ROOT + "/fea/results/detail_DP-6_stepgeo.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
