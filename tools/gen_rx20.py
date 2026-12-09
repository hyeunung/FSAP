# -*- coding: utf-8 -*-
"""RX-20 (KM-560-7 헤드, 개조 가정) 명령 생성기. 단계 묶음 tools/out/mech_RX-20/model/stage_*.json을 쓴다.
지시서: tools/out/mech_RX-20/design/instructions_r1.md. 좌표: 바늘점 원점, 테이블 면 Z 0, 이송 +Y.
"""
import json, os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "mech_RX-20", "model")
STEP = "C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/purchased-step"

UP = "STEP대기_KM-560-7_UPPER_개조가정"
NOSE = "STEP대기_KM-560-7_NOSE_개조가정"
LOW = "STEP대기_KM-560-7_LOWER_개조가정"
LDRV = "STEP대기_KM-560-7_LOWER_DRIVE_개조가정"
HANG = "P_RX20_HANGER_SHT"
APR = "P_RX20_APRON_SHT"
SPCR = "P_RX20_HEAD_SPCR"
NZB = "P_RX20_NOZ_BRKT_SHT"
BELT = "HTBN625S5M-150"


def c(cmd, **p):
    return {"command": cmd, "params": p}


def box(corner, L, W, H, op, body, name, targets=None):
    p = dict(corner=corner, length=L, width=W, height=H, operation=op, name=name)
    if op == "new":
        p["body_name"] = body
    if targets:
        p["targets"] = targets
    return c("solid.box", **p)


def cyl(base, r, h, axis, op, body, name, targets=None):
    p = dict(base=base, radius=r, height=h, axis=axis, operation=op, name=name)
    if op == "new":
        p["body_name"] = body
    if targets:
        p["targets"] = targets
    return c("solid.cylinder", **p)


def holes(name, origin, xdir, ydir, circles, dist, body, slots=()):
    """한 스케치에 원(지름)·장공을 그리고 한 번에 잘라낸다. circles: [(u, v, d)], slots: [(u0, v0, u1, v1, w)]"""
    s = [c("sketch.create", plane={"origin": origin, "x_dir": xdir, "y_dir": ydir}, name="SK_" + name)]
    for (u, v, d) in circles:
        s.append(c("sketch.circle.center", center=[u, v], diameter=d))
    for (u0, v0, u1, v1, w) in slots:
        s.append(c("sketch.slot.overall", p0=[u0, v0], p1=[u1, v1], width=w))
    s.append(c("sketch.finish"))
    s.append(c("solid.extrude", sketch="SK_" + name, distance=dist, operation="cut", targets=[body], name=name))
    return s


def stage_a():
    """지우기 · 이름 바꾸기 · 노즈 끊기"""
    return [
        c("selection.delete", items=[{"type": "body", "name": "STEP대기_867-392342_UPPER"},
                                     {"type": "body", "name": "P_M01_HANGER"}],
          components=["CB5-16_M01_%d" % i for i in range(1, 11)]),
        c("body.rename", body="STEP대기_867-392342_LOWER", name=LOW),
        c("body.rename", body="U3_LOWER_DRIVE", name=LDRV),
        c("body.rename", body="STEP대기_867-392342_NOSE", name=NOSE),
        c("component.activate", component="U3_HEAD"),
        box([-11, -10, 65], 22, 25, 60, "cut", None, "RX20_NOSE_CUT", [NOSE]),
    ]


def stage_b():
    """윗헤드 임시 형상(사진 비례 + 개조 가정)"""
    s = [c("component.activate", component="U3_HEAD"),
         box([-40, -55, 65], 85, 110, 155, "new", UP, "RX20_UP_HEAD"),
         box([45, -55, 95], 305, 110, 125, "join", None, "RX20_UP_ARM", [UP]),
         cyl([350, 0, 180], 7, 50, "X", "join", None, "RX20_UP_SHAFT", [UP])]
    s += holes("RX20_UP_TAP", [0, 0, 210], [1, 0, 0], [0, 1, 0],
               [(x, y, 4.2) for x in (0, 150, 300) for y in (-35, 35)], 10, UP)
    s += holes("RX20_UP_BAR", [0, 0, 65], [1, 0, 0], [0, 1, 0], [(0, 0, 4), (-5, -3, 7)], 60, UP)
    s.append(c("material.assign", bodies=[UP], material="Default"))
    return s


def stage_c():
    """매달기 트레이(SUS304 t8)"""
    s = [c("component.create", name=HANG, parent="U3_HEAD", activate=True),
         box([-80, -74, 242], 446, 390, 8, "new", HANG, "RX20_HG_FLOOR"),
         box([-80, 60, 170], 8, 256, 72, "join", None, "RX20_HG_WEB_L", [HANG]),
         box([358, 60, 170], 8, 256, 72, "join", None, "RX20_HG_WEB_R", [HANG]),
         box([358, 205, 135], 8, 90, 35, "join", None, "RX20_HG_WEB_R_MOT", [HANG]),
         box([-80, -82, 242], 92, 8, 63, "join", None, "RX20_HG_FL_A", [HANG]),
         box([44, -82, 242], 141, 8, 63, "join", None, "RX20_HG_FL_B", [HANG])]
    beam = [(-30, 145), (85, 145), (200, 145), (310, 145), (30, 295), (250, 295)]
    head = [(x, y) for x in (0, 150, 300) for y in (-35, 35)]
    slots = [(x - 5.5, y, x + 5.5, y, 5.5) for (x, y) in beam] + [(x, y - 5.5, x, y + 5.5, 5.5) for (x, y) in head]
    s += holes("RX20_HG_FLOOR_H", [0, 0, 242], [1, 0, 0], [0, 1, 0], [(10, 78, 4.2), (50, 78, 4.2)], 8, HANG, slots)
    s += holes("RX20_HG_MOT_H", [358, 0, 0], [0, 1, 0], [0, 0, 1],
               [(250, 180, 51)] + [(250 + a, 180 + b, 4.2) for a in (-24.75, 24.75) for b in (-24.75, 24.75)], 8, HANG)
    s += holes("RX20_HG_FL_H", [0, -74, 0], [1, 0, 0], [0, 0, 1], [(x, 285, 5.5) for x in (-65, -20, 60, 115, 170)], 8, HANG)
    s.append(c("material.assign", bodies=[HANG], material="SUS304"))
    s.append(c("component.activate", component="U3_HEAD"))
    return s


def stage_d():
    """앞판(SUS304 t8) + 받침 바(A5052) + 노즐 브래킷(SUS304 t3)"""
    s = [c("component.create", name=APR, parent="U3_HEAD", activate=True),
         box([-80, -90, 125], 260, 8, 215, "new", APR, "RX20_APR")]
    taps = [(18, 310, 4.2), (33, 310, 4.2), (-70, 180, 4.2), (-32, 180, 4.2), (28, 257, 4.2), (28, 269, 4.2)]
    taps += [(x, 285, 4.2) for x in (-65, -20, 60, 115, 170)] + [(10, 140, 3.3), (85, 140, 3.3)]
    s += holes("RX20_APR_H", [0, -82, 0], [1, 0, 0], [0, 0, 1], taps, 8, APR)
    s.append(c("material.assign", bodies=[APR], material="SUS304"))
    s.append(c("component.activate", component="U3_HEAD"))
    s += [c("component.create", name=SPCR, parent="U3_HEAD", activate=True),
          box([-10, 22.5, 220], 320, 25, 22, "new", SPCR, "RX20_SPCR")]
    s += holes("RX20_SPCR_H", [0, 0, 220], [1, 0, 0], [0, 1, 0], [(x, 35, 5.5) for x in (0, 150, 300)], 22, SPCR)
    s.append(c("material.assign", bodies=[SPCR], material="A5052"))
    s.append(c("component.activate", component="U3_HEAD"))
    s.append(c("occurrence.copy", component=SPCR, translate=[0, -70, 0]))
    s += [c("component.create", name=NZB, parent="U3_HEAD", activate=True),
          box([4, 60, 239], 52, 37, 3, "new", NZB, "RX20_NZB_TOP"),
          box([4, 97, 125], 52, 3, 117, "join", None, "RX20_NZB_LEG", [NZB]),
          box([14, 60, 125], 32, 37, 3, "join", None, "RX20_NZB_BOT", [NZB])]
    s += holes("RX20_NZB_TOP_H", [0, 0, 239], [1, 0, 0], [0, 1, 0], [(10, 78, 5.5), (50, 78, 5.5)], 3, NZB)
    s += holes("RX20_NZB_BOT_H", [0, 0, 125], [1, 0, 0], [0, 1, 0], [(23, 69, 5.5), (23, 83, 5.5)], 3, NZB)
    s.append(c("material.assign", bodies=[NZB], material="SUS304"))
    s.append(c("component.activate", component="U3_HEAD"))
    return s


def stage_e():
    """윗축 서보 · 풀리 2 · 벨트(전자 기어 1:1 동기, D-101)"""
    s = [c("component.activate", component="U3_HEAD"),
         c("file.insert_step", path=STEP + "/HG-KR43/HG-KR43.stp", name="HG-KR43_U3UP",
           matrix=[[0, 0, 1, 358], [1, 0, 0, 250], [0, 1, 0, 180]]),
         c("component.activate", component="U3_HEAD"),
         c("file.insert_step", path=STEP + "/HTPA25S5M150-A-N14/HTPA25S5M150-A-N14.stp", name="HTPA25S5M150-A-N14",
           matrix=[[1, 0, 0, 367], [0, 1, 0, 250], [0, 0, 1, 180]]),
         c("component.activate", component="U3_HEAD"),
         c("occurrence.copy", component="HTPA25S5M150-A-N14", translate=[0, -250, 0]),
         c("component.create", name=BELT, parent="U3_HEAD", activate=True),
         cyl([370.5, 0, 180], 22.5, 15, "X", "new", BELT, "RX20_BELT_C1"),
         cyl([370.5, 250, 180], 22.5, 15, "X", "join", None, "RX20_BELT_C2", [BELT]),
         box([370.5, 0, 157.5], 15, 250, 45, "join", None, "RX20_BELT_MID", [BELT]),
         cyl([370.5, 0, 180], 19.45, 15, "X", "cut", None, "RX20_BELT_I1", [BELT]),
         cyl([370.5, 250, 180], 19.45, 15, "X", "cut", None, "RX20_BELT_I2", [BELT]),
         box([370.5, 0, 160.55], 15, 250, 38.9, "cut", None, "RX20_BELT_IMID", [BELT]),
         c("material.assign", bodies=[BELT], material="Urethane_A70"),
         c("component.activate", component="U3_HEAD")]
    return s


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for k, f in [("a", stage_a), ("b", stage_b), ("c", stage_c), ("d", stage_d), ("e", stage_e)]:
        with open(os.path.join(OUT, "stage_%s.json" % k), "w", encoding="utf-8") as fh:
            json.dump(f(), fh, ensure_ascii=False, indent=1)
        print(k, len(f()))
