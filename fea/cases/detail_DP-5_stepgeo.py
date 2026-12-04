# -*- coding: utf-8 -*-
"""DP-5 해석부: 바뀐 하중 부품 STEP 8개(덮개 · 받침 · 대차판 · 체인 팔 · 아이들러 축 · 사이 고리 · 관 브래킷 팔 2)와
재질만 바뀐 P_M08_TUBE_CLAMP_CAR, 그대로인 이웃(P_M03_IDLER_BRKT · P_M03_IDLER_WASHER_O)에서 상자 · 원통(구멍 · 굽힘 R) · 평면 자리를 읽는다.
CAD 안 씀(E-18 "손계산의 단면은 가정하지 말고 측정 자료의 최소 단면으로"). 읽는 법은 detail_DP-3_stepgeo.py(parse · holes)와 detail_DP-4_stepgeo.py(planes)와 같다.
전(v2.30.6 스냅샷): tools/out/detail/stepout/<품번>.step   후(v2.32.0): tools/out/detail/DP-5/stepout/<품번>.step
실행: python -X utf8 -B fea/cases/detail_DP-5_stepgeo.py -> fea/results/detail_DP-5_stepgeo.json"""
import re, json, os, hashlib
ROOT = "C:/Users/hyeun/OneDrive/Documents/workspace/FSAP"
NEW = ROOT + "/tools/out/detail/DP-5/stepout"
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


CHANGED = ["P_M03_GCOV_SM", "P_M03_GCOV_RBRKT_SM", "P_M03_CAR_PLATE", "P_M03_CHAIN_ARM", "P_M03_IDLER_SHAFT", "P_M03_IDLER_SPACER",
           "P_M08_TUBE_BRKT_ARM_1", "P_M08_TUBE_BRKT_ARM_2"]
SAME = ["P_M08_TUBE_CLAMP_CAR", "P_M03_IDLER_BRKT", "P_M03_IDLER_WASHER_O"]      # 형상 그대로(스냅샷 STEP)
R = {}
for name in CHANGED + SAME:
    new = (NEW if name in CHANGED else SNAP) + "/" + name + ".step"
    old = SNAP + "/" + name + ".step" if name in CHANGED else None
    h = holes(new)
    R[name] = {"file": new.replace(ROOT + "/", ""), "sha256_16": sha(new), "bytes": os.path.getsize(new), "new": h, "planes_new": planes(new)}
    if old and os.path.exists(old):
        R[name]["old"] = holes(old); R[name]["planes_old"] = planes(old); R[name]["old_file"] = old.replace(ROOT + "/", "")
    cyl = h["cyl"]
    print(name, "상자", h["bbox"], "크기", h["size"], "원통", len(cyl))
    big = name in ("P_M03_GCOV_SM", "P_M03_GCOV_RBRKT_SM", "P_M03_CAR_PLATE")
    if big:      # 원통이 많은 것은 (축, 반지름)별 개수와 자리 범위만 화면에
        grp = {}
        for c in cyl: grp.setdefault((c["axis"], c["r"]), []).append(c["center"])
        for k, v in sorted(grp.items()):
            a = sorted(set(round(x[0], 2) for x in v)); b = sorted(set(round(x[1], 2) for x in v))
            print("   원통", k, "x", len(v), "자리1", a[:12], "자리2", b[:12])
    else:
        for c in cyl: print("   원통", c)
    pl = {}
    for a, v in R[name]["planes_new"]: pl.setdefault(a, []).append(v)
    for a in "XYZ": print("   평면", a, pl.get(a, [])[:40])
    if "old" in R[name]:
        print("   전 상자", R[name]["old"]["bbox"], "전 원통 수", len(R[name]["old"]["cyl"]))
json.dump(R, open(ROOT + "/fea/results/detail_DP-5_stepgeo.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
