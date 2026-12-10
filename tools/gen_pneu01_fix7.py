# -*- coding: utf-8 -*-
"""PNEU-01 모델링(2026-12-11): 고정 구간 300 초과 관 9줄 고정품 23자리 (설계안 mech_PNEU-01_design2.md 4절).
stage 파일을 tools/out/mech_PNEU-01/model4/ 에 쓴다. python -B -X utf8 tools/gen_pneu01_fix7.py"""
import json, os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "mech_PNEU-01", "model4")
os.makedirs(OUT, exist_ok=True)
STD = "C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/purchased-step/_standard/"
NUT = "C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/purchased-step/HNTT8-5/HNTT8-5.stp"
R_TUBE, R_BOLT, R_CB, R_TAP = 3.25, 2.75, 4.75, 2.1
EXPECT = {}  # body -> list of box tuples (for bbox check)


def box(b, op, name, target=None, body_name=None):
    x0, x1, y0, y1, z0, z1 = b
    p = {"corner": [x0, y0, z0], "length": round(x1 - x0, 4), "width": round(y1 - y0, 4),
         "height": round(z1 - z0, 4), "operation": op, "name": name}
    if op == "new":
        p["body_name"] = body_name
    else:
        p["targets"] = [target]
    return {"command": "solid.box", "params": p}


def cyl(base, axis, r, h, target, name, op="cut"):
    return {"command": "solid.cylinder", "params": {"base": base, "axis": axis, "radius": r, "height": h,
                                                    "operation": op, "targets": [target], "name": name}}


def part(name, boxes, tag):
    cmds = [box(boxes[0], "new", f"PNEU01M_{tag}_B0", body_name=name)]
    for i, b in enumerate(boxes[1:], 1):
        cmds.append(box(b, "join", f"PNEU01M_{tag}_B{i}", target=name))
    EXPECT[name] = boxes
    return cmds


A = []  # 고치는 부품 + 탭
# 1) L_1
A.append(box([1088, 1108, 102, 120, 170, 268], "join", "PNEU01M_L1_COL", "P_M08_TUBE_CLAMP_L_1"))
A.append(box([1075.5, 1108, 26.5, 120, 158, 170], "join", "PNEU01M_L1_ARM", "P_M08_TUBE_CLAMP_L_1"))
for (x, y, t) in [(1081.25, 63, "CUT"), (1091.75, 63, "TUCK"), (1102.25, 63, "FEEDA"), (1102.25, 33, "FEEDB")]:
    A.append(cyl([x, y, 157], [0, 0, 1], R_TUBE, 14, "P_M08_TUBE_CLAMP_L_1", f"PNEU01M_L1_TH_{t}"))
# 2) SO_1
A.append(box([981, 997, 41.5, 63, 193.5, 232], "join", "PNEU01M_SO1_EAR", "P_M08_TUBE_CLAMP_SO_1"))
A.append(cyl([980, 48, 200], [1, 0, 0], R_TUBE, 18, "P_M08_TUBE_CLAMP_SO_1", "PNEU01M_SO1_TH"))
# 3) 4) L_2 · L_3
for nm, x0 in [("L_2", 788), ("L_3", 488)]:
    t = "P_M08_TUBE_CLAMP_" + nm
    A.append(box([x0, x0 + 24, 99.5, 116, 193.5, 252], "join", f"PNEU01M_{nm}_EXT", t))
    A.append(cyl([x0 - 1, 106, 200], [1, 0, 0], R_TUBE, 26, t, f"PNEU01M_{nm}_TH"))
# 5) 걸이 탭
for y in (100, 112):
    A.append(cyl([357.9, y, 188], [1, 0, 0], R_TAP, 8.2, "P_RX20_HANGER_SHT", f"PNEU01M_HANGER_TAP_X{y}"))
for x in (-72, -44):
    A.append(cyl([x, -73.9, 262], [0, -1, 0], R_TAP, 8.1, "P_RX20_HANGER_SHT", f"PNEU01M_HANGER_TAP_F{abs(x)}"))
# 6) 보 탭
for (x, z) in [(881, 600), (937, 600), (1137.5, 392), (1137.5, 404), (-50, 276), (-38, 276)]:
    A.append(cyl([x, 119.9, z], [0, 1, 0], R_TAP, 8.2, "P_M07_BEAM", f"PNEU01M_BEAM_TAP_{x}_{z}".replace(".", "p").replace("-", "m")))
A.append(cyl([787.5, 166, 650.1], [0, 0, -1], R_TAP, 8.2, "P_M07_BEAM", "PNEU01M_BEAM_TAP_TOP787p5"))

B = [{"command": "component.activate", "params": {"component": "U8_PNEU"}}]
NEW = []
for nm, x0, tag in [("P_PNEU_TCOMB3_1", 776, "TC31"), ("P_PNEU_TCOMB3_2", 1062, "TC32")]:
    B += part(nm, [[x0, x0 + 12, -26.5, 28.4, -46.5, -21.5], [x0, x0 + 12, -72, -26.5, -46.5, -34],
                   [x0, x0 + 44, -80, -72, -46.5, -22], [x0, x0 + 44, -81.8, -80, -36.9, -27.1]], tag)
    for (y, z, t) in [(-20, -28, "FEEDB"), (14, -40, "FEEDA"), (22.65, -30, "TUCK")]:
        B.append(cyl([x0 - 1, y, z], [1, 0, 0], R_TUBE, 14, nm, f"PNEU01M_{tag}_TH_{t}"))
    B.append(cyl([x0 + 30, -71, -32], [0, -1, 0], R_BOLT, 11.8, nm, f"PNEU01M_{tag}_BH"))
    NEW.append(nm)
nm = "P_PNEU_TCOMB2_1"
B += part(nm, [[584, 596, 7.5, 28.4, -46.5, -21.5], [584, 596, 28.4, 72, -46.5, -34],
               [584, 628, 72, 80, -46.5, -22], [584, 628, 80, 81.8, -36.9, -27.1]], "TC21")
for (y, z, t) in [(14, -40, "FEEDA"), (22.65, -30, "TUCK")]:
    B.append(cyl([583, y, z], [1, 0, 0], R_TUBE, 14, nm, f"PNEU01M_TC21_TH_{t}"))
B.append(cyl([614, 71, -32], [0, 1, 0], R_BOLT, 11.8, nm, "PNEU01M_TC21_BH"))
NEW.append(nm)
nm = "P_PNEU_CUT_A"
B += part(nm, [[330, 366, -280, -272, -82, -62], [330, 366, -281.8, -280, -76.9, -67.1], [354, 366, -272, -238.5, -82, -47]], "CA")
B.append(cyl([353, -245, -56.35], [1, 0, 0], R_TUBE, 14, nm, "PNEU01M_CA_TH"))
B.append(cyl([340, -271, -72], [0, -1, 0], R_BOLT, 11.8, nm, "PNEU01M_CA_BH"))
NEW.append(nm)
for nm, xr, tag in [("P_PNEU_CUT_E_1", 585, "CE1"), ("P_PNEU_CUT_E_2", 975, "CE2")]:
    B += part(nm, [[xr, xr + 8, -253, -142, -122, -102], [xr - 1.8, xr, -178, -142, -116.9, -107.1],
                   [xr, xr + 8, -253, -237, -102, -56.35], [xr - 70, xr + 30, -253, -237, -64.35, -48.35]], tag)
    B.append(cyl([xr - 71, -245, -56.35], [1, 0, 0], R_TUBE, 102, nm, f"PNEU01M_{tag}_TH"))
    B.append(box([xr - 58, xr + 18, -254, -236, -56.35, -47.35], "cut", f"PNEU01M_{tag}_TROUGH", nm))
    B.append(cyl([xr + 9, -160, -112], [-1, 0, 0], R_BOLT, 10.8, nm, f"PNEU01M_{tag}_BH"))
    NEW.append(nm)
nm = "P_PNEU_CUT_P"
B += part(nm, [[1118, 1142, -265, -238.5, -88, -48], [1125.1, 1134.9, -266.8, -265, -88, -48]], "CP")
B.append(cyl([1117, -245, -56.35], [1, 0, 0], R_TUBE, 26, nm, "PNEU01M_CP_TH"))
B.append(cyl([1130, -237.5, -76], [0, -1, 0], R_CB, 19.5, nm, "PNEU01M_CP_CB"))
B.append(cyl([1130, -256, -76], [0, -1, 0], R_BOLT, 11.8, nm, "PNEU01M_CP_BH"))
NEW.append(nm)
nm = "P_PNEU_CUT_S"
B += part(nm, [[1120, 1140, -28, 2, -92, -84], [1125.1, 1134.9, -28, 2, -93.8, -92], [1120, 1176.5, -28, -16, -92, -50.35]], "CS")
B.append(cyl([1170, -29, -56.35], [0, 1, 0], R_TUBE, 14, nm, "PNEU01M_CS_TH"))
B.append(cyl([1130, -6, -83], [0, 0, -1], R_BOLT, 11.8, nm, "PNEU01M_CS_BH"))
NEW.append(nm)
nm = "P_PNEU_COL_COMB"
B += part(nm, [[1253, 1270, 26.5, 120, 22, 42], [1270, 1310, 112, 120, 22, 42], [1285.1, 1294.9, 120, 121.8, 22, 42]], "CC")
for (y, t) in [(33, "FEEDB"), (63, "CUT"), (75, "FEEDA"), (87, "TUCK")]:
    B.append(cyl([1262, y, 21], [0, 0, 1], R_TUBE, 22, nm, f"PNEU01M_CC_TH_{t}"))
B.append(cyl([1290, 111, 32], [0, 1, 0], R_BOLT, 11.8, nm, "PNEU01M_CC_BH"))
NEW.append(nm)
nm = "P_PNEU_NOZ_N3"
B += part(nm, [[338, 358, 92, 120, 172, 200], [338, 358, 99.5, 112.5, 116.5, 172], [326, 358, 99.5, 112.5, 103.5, 116.5]], "N3")
B.append(cyl([325, 106, 110], [1, 0, 0], R_TUBE, 34, nm, "PNEU01M_N3_TH"))
for y in (100, 112):
    B.append(cyl([337, y, 188], [1, 0, 0], R_CB, 13, nm, f"PNEU01M_N3_CB{y}"))
    B.append(cyl([349.9, y, 188], [1, 0, 0], R_BOLT, 9.1, nm, f"PNEU01M_N3_BH{y}"))
NEW.append(nm)
nm = "P_PNEU_U5A1_ARM"
B += part(nm, [[873, 945, 112, 120, 588, 612], [899, 919, -3.5, 112, 593.5, 606.5]], "U5A")
B.append(cyl([898, 3, 600], [1, 0, 0], R_TUBE, 22, nm, "PNEU01M_U5A_TH"))
for x in (881, 937):
    B.append(cyl([x, 111, 600], [0, 1, 0], R_BOLT, 10, nm, f"PNEU01M_U5A_BH{x}"))
NEW.append(nm)
B.append({"command": "solid.move", "params": {"bodies": ["P_M08_TUBE_COMB_ML_2"], "translate": [137.5, 0, 0], "copy": True,
                                               "body_name": "P_M08_TUBE_COMB_ML_10", "name": "PNEU01M_ML10_COPY"}})
NEW.append("P_M08_TUBE_COMB_ML_10")
nm = "P_PNEU_RX08_BLK"
B += part(nm, [[1129, 1146, 97.5, 120, 375.5, 411]], "R8")
B.append(cyl([1128, 104, 381], [1, 0, 0], R_TUBE, 19, nm, "PNEU01M_R8_TH"))
for z in (392, 404):
    B.append(cyl([1137.5, 96.5, z], [0, 1, 0], R_CB, 15.5, nm, f"PNEU01M_R8_CB{z}"))
    B.append(cyl([1137.5, 111.9, z], [0, 1, 0], R_BOLT, 9, nm, f"PNEU01M_R8_BH{z}"))
NEW.append(nm)
B.append({"command": "solid.move", "params": {"bodies": ["P_M08_TUBE_CLAMP_L_4"], "translate": [-244, 0, 0], "copy": True,
                                               "body_name": "P_M08_TUBE_CLAMP_L_7", "name": "PNEU01M_L7_COPY"}})
NEW.append("P_M08_TUBE_CLAMP_L_7")
nm = "P_PNEU_U6_TAIL_ARM"
B += part(nm, [[-353.5, -36, -74, -54, 252, 272]], "U6T")
B.append(cyl([-347, -53, 262], [0, -1, 0], R_TUBE, 22, nm, "PNEU01M_U6T_TH"))
for x in (-72, -44):
    B.append(cyl([x, -53, 262], [0, -1, 0], R_CB, 13, nm, f"PNEU01M_U6T_CB{abs(x)}"))
    B.append(cyl([x, -65.9, 262], [0, -1, 0], R_BOLT, 9, nm, f"PNEU01M_U6T_BH{abs(x)}"))
NEW.append(nm)
B.append({"command": "material.assign", "params": {"bodies": NEW, "material": "PET-CF"}})


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def perp(v):
    t = [0, 0, 1] if abs(v[2]) < 0.9 else [1, 0, 0]
    return cross(v, t)


def mat(c0, c1, p):
    c2 = cross(c0, c1)
    return [[c0[i], c1[i], c2[i], p[i]] for i in range(3)]


BOLTS = []  # (label, spec, head-under point, dir, attach)
NUTS = []
for lab, p, d, n0 in [("TC31", (806, -72, -32), (0, -1, 0), (806, -82.5, -32)), ("TC32", (1092, -72, -32), (0, -1, 0), (1092, -82.5, -32)),
                      ("TC21", (614, 72, -32), (0, 1, 0), (614, 82.5, -32)), ("CA", (340, -272, -72), (0, -1, 0), (340, -282.5, -72)),
                      ("CE1", (593, -160, -112), (-1, 0, 0), (582.5, -160, -112)), ("CE2", (983, -160, -112), (-1, 0, 0), (972.5, -160, -112)),
                      ("CP", (1130, -257, -76), (0, -1, 0), (1130, -267.5, -76)), ("CS", (1130, -6, -84), (0, 0, -1), (1130, -6, -94.5)),
                      ("CC", (1290, 112, 32), (0, 1, 0), (1290, 122.5, 32))]:
    BOLTS.append((lab, "M5x16", p, d))
    NUTS.append((lab, n0, tuple(-c for c in d)))
for lab, p, d in [("N3a", (350, 100, 188), (1, 0, 0)), ("N3b", (350, 112, 188), (1, 0, 0)),
                  ("U5Aa", (881, 112, 600), (0, 1, 0)), ("U5Ab", (937, 112, 600), (0, 1, 0)),
                  ("R8a", (1137.5, 112, 392), (0, 1, 0)), ("R8b", (1137.5, 112, 404), (0, 1, 0)),
                  ("L7a", (-50, 112, 276), (0, 1, 0)), ("L7b", (-38, 112, 276), (0, 1, 0)),
                  ("U6Ta", (-72, -66, 262), (0, -1, 0)), ("U6Tb", (-44, -66, 262), (0, -1, 0))]:
    BOLTS.append((lab, "M5x16", p, d))
BOLTS.append(("ML10", "M5x20", (787.5, 166, 660), (0, 0, -1)))
C = []
for lab, spec, p, d in BOLTS:
    C.append({"command": "component.activate", "params": {"component": "U8_PNEU"}})
    C.append({"command": "file.insert_step", "params": {"path": STD + f"SHCS_{spec}.step", "name": f"육각홀 {spec}",
                                                        "matrix": mat(list(d), perp(list(d)), list(p))}})
for lab, p, n in NUTS:
    C.append({"command": "component.activate", "params": {"component": "U8_PNEU"}})
    C.append({"command": "file.insert_step", "params": {"path": NUT, "name": f"HNTT8-5_PNEU01_{lab}",
                                                        "matrix": mat(perp(list(n)), list(n), list(p))}})
for f, s in [("stage_a_mod.json", A), ("stage_b_new.json", B), ("stage_c_fast.json", C)]:
    json.dump(s, open(os.path.join(OUT, f), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
json.dump({"expect_boxes": EXPECT, "new": NEW, "bolts": BOLTS, "nuts": NUTS}, open(os.path.join(OUT, "plan.json"), "w", encoding="utf-8"), ensure_ascii=False)
print(len(A), len(B), len(C), "bolts", len(BOLTS), "nuts", len(NUTS))
