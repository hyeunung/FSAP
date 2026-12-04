# -*- coding: utf-8 -*-
"""DP-6 해석부 수정 1회차(v2.33.2): 바뀐 하중 부품 STEP 5개(HMI 판 t5 · 받침판 · 새 한 장 L · 완충 패드 2)의 상자 · 원통 · 평면 자리.
읽는 법은 detail_DP-6_stepgeo.py와 같다(그 파일의 함수부를 그대로 쓴다). 그대로인 12개 + 이웃은 detail_DP-6_stepgeo.json 값을 그대로 옮기되
STEP 파일 해시가 그때와 같은지 본다(다르면 멈춤).
실행: python -X utf8 -B fea/cases/detail_DP-6_stepgeo1.py -> fea/results/detail_DP-6_stepgeo1.json"""
import json, os
ROOT = "C:/Users/hyeun/OneDrive/Documents/workspace/FSAP"
src = open(ROOT + "/fea/cases/detail_DP-6_stepgeo.py", encoding="utf-8").read()
head = src.split("\nCHANGED = [")[0]                      # holes · parse · planes · sha
ns = {}
exec(compile(head, "detail_DP-6_stepgeo.py(함수부)", "exec"), ns)
holes, planes, sha, NEW = ns["holes"], ns["planes"], ns["sha"], ns["NEW"]
OLD = json.load(open(ROOT + "/fea/results/detail_DP-6_stepgeo.json", encoding="utf-8"))
FIX1 = ["P_M08_HMI_PLATE_SM", "P_M08_HMI_MOUNT_ML", "P_M08_HMI_LBRK_RT_SM", "P_RX12C1_BUMP_PAD_A", "P_RX12C1_BUMP_PAD_B"]
R = {}
for name, v in OLD.items():
    if name in FIX1 or "file" not in v: continue
    p = ROOT + "/" + v["file"]
    assert os.path.exists(p) and sha(p) == v["sha256_16"], ("그대로여야 할 STEP이 달라졌다", name)
    R[name] = dict(v, carried="detail_DP-6_stepgeo.json(v2.33.1) 값 그대로 — STEP 해시 같음")
for name in FIX1:
    p = NEW + "/" + name + ".step"
    h = holes(p)
    R[name] = {"file": p.replace(ROOT + "/", ""), "sha256_16": sha(p), "bytes": os.path.getsize(p), "new": h, "planes_new": planes(p)}
    if name in OLD and "new" in OLD[name]:
        R[name]["old"] = OLD[name]["new"]; R[name]["planes_old"] = OLD[name]["planes_new"]; R[name]["old_sha256_16"] = OLD[name]["sha256_16"]
    print(name, "상자", h["bbox"], "크기", h["size"], "원통", len(h["cyl"]), "해시", R[name]["sha256_16"], "(전 %s)" % R[name].get("old_sha256_16"))
    for c in h["cyl"]: print("   원통", c["axis"], "r", c["r"], "가운데", c["center"], c["from"], "~", c["to"])
    pl = {}
    for a, v in R[name]["planes_new"]: pl.setdefault(a, []).append(v)
    for a in "XYZ": print("   평면", a, pl.get(a, [])[:24])
json.dump(R, open(ROOT + "/fea/results/detail_DP-6_stepgeo1.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("부품", len(R), "(다시 읽음", len(FIX1), "· 그대로", len(R) - len(FIX1), ")")
