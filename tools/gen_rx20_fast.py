# -*- coding: utf-8 -*-
"""RX-20 클립 · LED 볼트 옮김, 탭, 규격 체결구(엔진 fastener.py STEP) 넣기. stage_g.json · stage_h*.json"""
import json, os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "mech_RX-20", "model")
STD = "C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/purchased-step/_standard"


def c(cmd, **p):
    return {"command": cmd, "params": p}


def mv(occ, translate=None, axis=None, angle=None, origin=None):
    p = dict(occurrence=occ, space="world")
    if axis:
        p.update(axis=axis, angle=angle, origin=origin)
    if translate:
        p["translate"] = translate
    return c("occurrence.move", **p)


def stage_g():
    s = [c("component.activate", component="U3_HEAD")]
    # 클립 1·2와 볼트: 트레이 밑면으로(ΔX -16, ΔZ +117)
    for o in (99797, 99804, 99836, 99839):
        s.append(mv(o, translate=[-16, 0, 117]))
    # 클립 3과 볼트: 옛 뒷면(+Y면) → 트레이 밑면(-Z면), X축 -90°, 피벗 (-22,90,165) → (-38,30,242)
    for o in (99811, "CB3-10_RX04_C3:1"):
        s.append(mv(o, axis=[1, 0, 0], angle="-90 deg", origin=[-22, 90, 165]))
        s.append(mv(o, translate=[-16, -60, 77]))
    # LED 볼트: 위로 → +Y, 앞판 M4 탭 (10,140)·(85,140)
    s.append(mv(99824, axis=[1, 0, 0], angle="-90 deg", origin=[-20, -45.5, 123.5]))
    s.append(mv(99824, translate=[30, -46.5, 16.5]))
    s.append(mv(99827, axis=[1, 0, 0], angle="-90 deg", origin=[90, -45.5, 123.5]))
    s.append(mv(99827, translate=[-5, -46.5, 16.5]))
    # 트레이 밑면 M3 탭 3(클립 볼트)
    s += [c("component.activate", component="P_RX20_HANGER_SHT"),
          c("sketch.create", plane={"origin": [0, 0, 242], "x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}, name="SK_RX20_HG_M3"),
          c("sketch.circle.center", center=[-31, -18], diameter=2.5),
          c("sketch.circle.center", center=[-31, 60], diameter=2.5),
          c("sketch.circle.center", center=[-31, 30], diameter=2.5),
          c("sketch.finish"),
          c("solid.extrude", sketch="SK_RX20_HG_M3", distance=8, operation="cut", targets=["P_RX20_HANGER_SHT"], name="RX20_HG_M3"),
          c("component.activate", component="U3_HEAD")]
    return s


def ins(fname, name, m):
    return c("file.insert_step", path=STD + "/" + fname, name=name, matrix=m)


def stage_h():
    """규격 체결구: 한 형마다 첫 개는 insert_step, 나머지는 occurrence.copy(같은 자세, translate)"""
    groups = []
    up = lambda x, y, z: [[0, 0, -1, x], [0, 1, 0, y], [1, 0, 0, z]]      # 국부 +X → 세계 +Z
    dn = lambda x, y, z: [[0, 0, 1, x], [0, 1, 0, y], [-1, 0, 0, z]]      # 국부 +X → 세계 -Z
    beam = [(-30, 145), (85, 145), (200, 145), (310, 145), (30, 295), (250, 295)]
    head = [(x, y) for x in (0, 150, 300) for y in (-35, 35)]
    groups.append(("SHCS_M5x20.step", "육각홀 M5x20", [up(x, y, 241) for x, y in beam]))
    groups.append(("WSH_M5.step", "와셔 M5", [dn(x, y, 242) for x, y in beam] + [up(x, y, 250) for x, y in head]))
    groups.append(("SHCS_M5x40.step", "육각홀 M5x40", [dn(x, y, 251) for x, y in head]))
    m16 = [[[0, 1, 0, x], [-1, 0, 0, -74], [0, 0, 1, 285]] for x in (-65, -20, 60, 115, 170)]
    m16 += [[[1, 0, 0, 351], [0, 1, 0, 250 + a], [0, 0, 1, 180 + b]] for a in (-24.75, 24.75) for b in (-24.75, 24.75)]
    groups.append(("SHCS_M5x16.step", "육각홀 M5x16", m16))
    groups.append(("SHCS_M5x12.step", "육각홀 M5x12", [up(x, 78, 239) for x in (10, 50)]))
    groups.append(("NUT_M5.step", "너트 M5", [up(23, y, 128) for y in (69, 83)]))
    stages = []
    for fname, name, ms in groups:
        s = []
        first = ms[0]
        for m in ms:
            s.append(c("component.activate", component="U3_HEAD"))
            if m is first:
                s.append(ins(fname, name, m))
            elif [r[:3] for r in m] == [r[:3] for r in first]:
                s.append(c("occurrence.copy", component=name,
                           translate=[m[0][3] - first[0][3], m[1][3] - first[1][3], m[2][3] - first[2][3]]))
            else:
                s.append(ins(fname, name, m))
        stages.append(s)
    return stages


if __name__ == "__main__":
    json.dump(stage_g(), open(os.path.join(OUT, "stage_g.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for i, s in enumerate(stage_h()):
        json.dump(s, open(os.path.join(OUT, "stage_h%d.json" % i), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(i, len(s))
