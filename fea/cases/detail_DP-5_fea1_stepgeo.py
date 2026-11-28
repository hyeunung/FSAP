# -*- coding: utf-8 -*-
"""DP-5 해석부 수정 1회차(v2.32.1): 다시 내보낸 하중 부품 STEP 3개(체인 팔 t5 · 대차판 · 관 브래킷 팔 1)에서
상자 · 원통(구멍 · 릴리프 구석 R) · 평면 자리를 읽고, 나머지 5개(덮개 · 받침 · 아이들러 축 · 사이 고리 · 팔 2)는 파일이 첫 회차와 같은지(sha256) 본다.
CAD 안 씀(E-18 "손계산의 단면은 가정하지 말고 측정 자료의 최소 단면으로"). 읽는 법은 detail_DP-5_stepgeo.py와 같다.
전(v2.32.0): fea/results/detail_DP-5_stepgeo.json 의 값   후(v2.32.1): tools/out/detail/DP-5/stepout/<품번>.step
실행: python -X utf8 -B fea/cases/detail_DP-5_fea1_stepgeo.py -> fea/results/detail_DP-5_fea1_stepgeo.json"""
import re, json, os, hashlib
ROOT = "C:/Users/hyeun/OneDrive/Documents/workspace/FSAP"
NEW = ROOT + "/tools/out/detail/DP-5/stepout"
src = open(ROOT + "/fea/cases/detail_DP-3_stepgeo.py", encoding="utf-8").read()
head = src.split("\nR = {}\n")[0]                       # parse · holes · count 함수부만
ns = {}
exec(compile(head, "detail_DP-3_stepgeo.py(함수부)", "exec"), ns)
holes = ns["holes"]
src5 = open(ROOT + "/fea/cases/detail_DP-5_stepgeo.py", encoding="utf-8").read()
ns5 = {"re": re}
exec(compile("import re\n" + src5[src5.index("def planes(p):"):src5.index("def sha(p)")], "detail_DP-5_stepgeo.py(planes)", "exec"), ns5)
planes = ns5["planes"]


def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]


PREV = json.load(open(ROOT + "/fea/results/detail_DP-5_stepgeo.json", encoding="utf-8"))
CHANGED = ["P_M03_CHAIN_ARM", "P_M03_CAR_PLATE", "P_M08_TUBE_BRKT_ARM_1"]
SAME = ["P_M03_GCOV_SM", "P_M03_GCOV_RBRKT_SM", "P_M03_IDLER_SHAFT", "P_M03_IDLER_SPACER", "P_M08_TUBE_BRKT_ARM_2"]
R = {"_same_as_round0": {}}
for name in SAME:
    p = NEW + "/" + name + ".step"
    same = sha(p) == PREV[name]["sha256_16"] and os.path.getsize(p) == PREV[name]["bytes"]
    R["_same_as_round0"][name] = {"sha256_16": sha(p), "bytes": os.path.getsize(p), "same": same}
    print(name, "첫 회차 STEP과 같음" if same else "!!! 다름", sha(p))
for name in CHANGED:
    p = NEW + "/" + name + ".step"
    h = holes(p)
    R[name] = {"file": p.replace(ROOT + "/", ""), "sha256_16": sha(p), "bytes": os.path.getsize(p), "new": h, "planes_new": planes(p),
               "old": PREV[name]["new"], "planes_old": PREV[name]["planes_new"], "old_sha256_16": PREV[name]["sha256_16"]}
    cyl = h["cyl"]
    print(name, "상자", h["bbox"], "크기", h["size"], "원통", len(cyl), "sha", R[name]["sha256_16"], "(전", PREV[name]["sha256_16"] + ")")
    if name == "P_M03_CAR_PLATE":
        grp = {}
        for c in cyl: grp.setdefault((c["axis"], c["r"]), []).append(c)
        for k, v in sorted(grp.items()):
            print("   원통", k, "x", len(v), [(c["center"], c.get("from"), c.get("to")) for c in v][:8])
    else:
        for c in cyl: print("   원통", c)
    pl = {}
    for a, v in R[name]["planes_new"]: pl.setdefault(a, []).append(v)
    for a in "XYZ": print("   평면", a, pl.get(a, [])[:40])
    po = {}
    for a, v in R[name]["planes_old"]: po.setdefault(a, []).append(v)
    for a in "XYZ":
        if po.get(a) != pl.get(a): print("   전 평면", a, po.get(a, [])[:40])
json.dump(R, open(ROOT + "/fea/results/detail_DP-5_fea1_stepgeo.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
