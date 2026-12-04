# -*- coding: utf-8 -*-
"""REG 해석부(v2.33.3): 바뀐 하중 부품 STEP 2개(관 미끄럼 안내 P_M08_TUBE_BRKT_U6 · 블록 P_RX19_BLOCK_밀링)의 상자 · 원통 · 평면 자리.
CAD 안 씀(E-18 "손계산의 단면은 가정하지 말고 측정 자료의 최소 단면으로"). 읽는 법은 detail_DP-4_stepgeo.py와 같다(그 파일의 함수부를 그대로 쓴다).
전: 안내 = tools/out/detail/stepout/P_M08_TUBE_BRKT_U6.step(스냅샷 v2.30.6 — v2.33.2까지 형상 그대로),
    블록 = tools/out/detail/DP-4/v1/stepout/RX19_BLOCK.step(v2.31.3 — 그 뒤 v2.33.2까지 블록 형상 변경 없음, 부피로 대조)
후: tools/out/detail/REG/stepout/*.step(v2.33.3 저장 직전에 내보낸 것)
실행: python -X utf8 -B fea/cases/detail_REG_stepgeo.py -> fea/results/detail_REG_stepgeo.json"""
import json, os
ROOT = "C:/Users/hyeun/OneDrive/Documents/workspace/FSAP"
src = open(ROOT + "/fea/cases/detail_DP-4_stepgeo.py", encoding="utf-8").read()
head = src.split("\nR = {}\n")[0]                       # holes · parse · planes · sha 함수부만
ns = {}
exec(compile(head, "detail_DP-4_stepgeo.py(함수부)", "exec"), ns)
holes, planes, sha = ns["holes"], ns["planes"], ns["sha"]
NEW = ROOT + "/tools/out/detail/REG/stepout"
R = {}
for name, new, old in (("P_M08_TUBE_BRKT_U6", NEW + "/P_M08_TUBE_BRKT_U6.step", ROOT + "/tools/out/detail/stepout/P_M08_TUBE_BRKT_U6.step"),
                       ("P_RX19_BLOCK_밀링", NEW + "/P_RX19_BLOCK_밀링.step", ROOT + "/tools/out/detail/DP-4/v1/stepout/RX19_BLOCK.step")):
    h = holes(new)
    R[name] = {"file": new.replace(ROOT + "/", ""), "sha256_16": sha(new), "bytes": os.path.getsize(new), "new": h, "planes_new": planes(new),
               "old_file": old.replace(ROOT + "/", ""), "old_sha256_16": sha(old), "old": holes(old), "planes_old": planes(old)}
    key = lambda c: (c["axis"], c["r"], tuple(c["center"]), c["from"], c["to"])
    a, b = {key(c) for c in R[name]["old"]["cyl"]}, {key(c) for c in h["cyl"]}
    R[name]["cyl_removed"] = sorted(a - b); R[name]["cyl_added"] = sorted(b - a)
    pa, pb = set(map(tuple, R[name]["planes_old"])), set(map(tuple, R[name]["planes_new"]))
    R[name]["planes_removed"] = sorted(pa - pb); R[name]["planes_added"] = sorted(pb - pa)
    print(name, "상자", h["bbox"], "크기", h["size"], "원통", len(h["cyl"]), "해시", R[name]["sha256_16"], "| 전 상자", R[name]["old"]["bbox"], "원통", len(R[name]["old"]["cyl"]))
    print("   없어진 원통", R[name]["cyl_removed"]); print("   새 원통", R[name]["cyl_added"])
    print("   없어진 평면", R[name]["planes_removed"]); print("   새 평면", R[name]["planes_added"])
json.dump(R, open(ROOT + "/fea/results/detail_REG_stepgeo.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("부품", len(R))
