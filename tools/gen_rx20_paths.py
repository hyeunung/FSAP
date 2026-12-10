# -*- coding: utf-8 -*-
"""RX-20 관 · 케이블 길 다시 그리기(꺾인 점마다 반지름 R 필렛, 3D 스케치 + pipe). stage_f.json을 쓴다."""
import json, math, os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "mech_RX-20", "model")


def sub(a, b): return [a[i] - b[i] for i in range(3)]
def add(a, b): return [a[i] + b[i] for i in range(3)]
def mul(a, s): return [x * s for x in a]
def norm(a):
    l = math.sqrt(sum(x * x for x in a)); return [x / l for x in a]
def r4(p): return [round(x, 4) for x in p]


def fillet_path(pts, R):
    """pts 꺾은선 → [('line', a, b) | ('arc', s, t, e)]"""
    segs = []
    cur = pts[0]
    for i in range(1, len(pts) - 1):
        p0, p1, p2 = pts[i - 1], pts[i], pts[i + 1]
        d1 = norm(sub(p1, p0)); d2 = norm(sub(p2, p1))
        cosang = max(-1.0, min(1.0, sum(d1[k] * d2[k] for k in range(3))))
        th = math.acos(cosang)  # 꺾인 각
        if th < 1e-6:
            continue
        t = R * math.tan(th / 2)
        a = sub(p1, mul(d1, t)); b = add(p1, mul(d2, t))
        bis = norm(sub(d2, d1))
        cdist = R / math.cos(th / 2)
        cen = add(p1, mul(bis, cdist))
        mid = add(cen, mul(norm(sub(p1, cen)), R))
        segs.append(("line", cur, a))
        segs.append(("arc", a, mid, b))
        cur = b
    segs.append(("line", cur, pts[-1]))
    return segs


def pipe_cmds(name, comp, pts, R, dia, body, wall=None, material=None):
    s = [{"command": "component.activate", "params": {"component": comp}},
         {"command": "sketch.create3d", "params": {"name": "SK_" + name}}]
    ids = []
    for k, sg in enumerate(fillet_path(pts, R)):
        if sg[0] == "line":
            if math.dist(sg[1], sg[2]) < 1e-6:
                continue
            s.append({"command": "sketch.line3d", "params": {"points": [r4(sg[1]), r4(sg[2])]}})
        else:
            s.append({"command": "sketch.arc3d", "params": {"start": r4(sg[1]), "through": r4(sg[2]), "end": r4(sg[3])}})
        ids.append("w%d" % (len(ids) + 1))
    s.append({"command": "sketch.finish", "params": {}})
    p = {"path_sketch": "SK_" + name, "path": ids, "diameter": dia, "operation": "new", "body_name": body, "name": name}
    if wall:
        p["wall"] = wall
    s.append({"command": "solid.pipe", "params": p})
    if material:
        s.append({"command": "material.assign", "params": {"bodies": [body], "material": material}})
    return s


if __name__ == "__main__":
    tube = [[1133.75, 63.0, 331.4], [1133.75, 63.0, 268.0], [1133.75, 48.0, 245.0], [1133.75, 48.0, 200.0],
            [880.0, 48.0, 200.0], [880.0, 106.0, 200.0], [430.0, 106.0, 200.0], [430.0, 106.0, 110.0],
            [57.5, 106.0, 110.0], [57.5, 90.5, 110.0]]
    cable = [[-15.0, -77.0, 112.0], [-38.0, -77.0, 112.0], [-38.0, -77.0, 238.0], [-38.0, 97.0, 238.0]]
    noz = [[30.0, 76.0, 109.0], [30.0, 76.0, 55.0], [11.0, 11.0, 35.6]]
    out = {}
    out["tube"] = pipe_cmds("RX20_TU0604_RX02_NOZ", "TU0604_RX02_NOZ", tube, 15, 6, "TU0604_RX02_NOZ", material=None)
    out["cable"] = pipe_cmds("RX20_CBL_RX04_LED", "CBL_RX04_LED", cable, 8, 4, "CBL_RX04_LED")
    out["noz"] = pipe_cmds("RX20_NOZ_PIPE", "P_RX02_NOZ_PIPE", noz, 10, 4, "P_RX02_NOZ_PIPE", wall=0.5, material="SUS304")
    for k, v in out.items():
        json.dump(v, open(os.path.join(OUT, "stage_f_%s.json" % k), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(k, len(v))
