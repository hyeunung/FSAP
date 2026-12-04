"""DP-5 단계 T: 관 TU0604_M08P_U5C_1 · _2 를 팔 안에서만 옮김 — 브래킷 팔 2 구멍 자리(Z 824 -> 828, 812 -> 808)를 지나고, Y 176~197.5 에서 R30 S 굽힘으로 옛 높이(체인 쪽 끝)로 돌아온다
usage(작업 폴더 m0): python -X utf8 -B ../../../../gen_detail_dp5/t1.py"""
import json, sys, math, fx
from fx import C, run
d = json.load(open(fx.WD + '/doc.json', encoding='utf-8')); F = {f['name']: f for f in d['features']}
def old_segs(skname, n):
    out = []
    for w in F[skname]['sketch']['wires'][:n]:
        fit = w['fit']
        out.append(('arc', fit) if 'arc' in w else ('line', [fit[0], fit[-1]]))
    return out
R = 30.0; th = math.acos(1 - 4.0 / (2 * R)); s, c_ = math.sin(th), math.cos(th); s2, c2 = math.sin(th / 2), math.cos(th / 2)
Y0 = 176.0; Y1 = Y0 + R * s; Y2 = Y0 + 2 * R * s
def path(x, ysrc, zv_end_old, z_old, z_new, xe):
    """세로 구간 끝 -> R30 -> Y 방향 z_new -> S 굽힘 -> z_old -> R30 (XY) -> 끝"""
    sg = 1 if z_new > z_old else -1          # +: 위로 4 옮김(관 1), -: 아래로 4(관 2)
    zc = z_new - R                             # 세로 구간이 끝나는 높이
    o = [('arc', [[x, ysrc, zc], [x, ysrc + R - R * math.cos(math.pi / 4), zc + R * math.sin(math.pi / 4)], [x, ysrc + R, z_new]]),
         ('line', [[x, ysrc + R, z_new], [x, Y0, z_new]]),
         ('arc', [[x, Y0, z_new], [x, Y0 + R * s2, z_new - sg * R * (1 - c2)], [x, Y1, z_new - sg * R * (1 - c_)]]),
         ('arc', [[x, Y1, z_new - sg * R * (1 - c_)], [x, Y2 - R * s2, z_old + sg * R * (1 - c2)], [x, Y2, z_old]]),
         ('line', [[x, Y2, z_old], [x, 220.0, z_old]]),
         ('arc', [[x, 220.0, z_old], [x + R - R * math.cos(math.pi / 4), 220.0 + R * math.sin(math.pi / 4), z_old], [x + R, 250.0, z_old]]),
         ('line', [[x + R, 250.0, z_old], [xe, 250.0, z_old]])]
    return zc, o
def seglen(sg):
    k, pts = sg
    if k == 'line': return math.dist(pts[0], pts[1])
    a, m, b = pts; la, lb, lc = math.dist(m, b), math.dist(a, b), math.dist(a, m); sp = (la + lb + lc) / 2
    area = math.sqrt(max(sp * (sp - la) * (sp - lb) * (sp - lc), 1e-12)); r = la * lb * lc / (4 * area)
    return r * 2 * math.asin(min(1.0, lb / (2 * r)))
r4 = lambda v: [round(x, 4) for x in v]
res = {}
for tube, sk, nkeep, x, ysrc, z_old, z_new in (('TU0604_M08P_U5C_1', 'SK_TU0604_M08P_U5C_1', 4, -1965.0, 68.0, 824.0, 828.0), ('TU0604_M08P_U5C_2', 'SK_TU0604_M08P_U5C_2_RX05', 9, -1979.0, 56.0, 812.0, 808.0)):
    segs = old_segs(sk, nkeep)
    zc, tail = path(x, ysrc, None, z_old, z_new, -1930.0)
    last = segs[-1][1][-1]
    segs.append(('line', [last, [x, ysrc, zc]]))
    segs += tail
    total = sum(seglen(g) for g in segs)
    before = fx.meas([tube])[tube]
    nsk = 'SK_%s_DP5' % tube
    cm = [C('component.activate', component='root'), C('solid.remove', bodies=[tube], name='RM_%s_DP5' % tube), C('sketch.create', plane='XY', name=nsk), C('sketch.options', sketch_3d=True)]
    for k, pts in segs:
        cm.append(C('sketch.line3d', points=[r4(pts[0]), r4(pts[1])]) if k == 'line' else C('sketch.arc3d', start=r4(pts[0]), through=r4(pts[1]), end=r4(pts[2])))
    cm += [C('sketch.finish'),
           C('solid.pipe', path_sketch=nsk, path=['w%d' % (i + 1) for i in range(len(segs))], diameter=6.0, operation='new', body_name=tube, name='PIPE_%s_DP5' % tube),
           C('material.assign', bodies=[tube], material='Default'),
           C('component.move_bodies', bodies=[tube], component=tube),
           C('component.metadata.set', component=tube, part_number='TU0604', bom_type='purchased',
             description='SMC TU0604 polyurethane tube OD6, cut length %.1f (DP-5: run through P_M08_TUBE_BRKT_ARM_2 moved Z %g -> %g, 10 off the bolt axes Z 818; R30 S-bend back to the old height at Y 176-197.5; route below the arm bracket unchanged)' % (total, z_old, z_new))]
    run('t_' + tube[-5:], cm)
    after = fx.meas([tube])[tube]
    res[tube] = dict(segments=segs, length_mm=total, before=before, after=after)
    print(tube, 'len %.1f' % total, 'exp V %.1f' % (math.pi * 9 * total), 'before', before['volume'], before['bbox'], 'after', after['volume'], after['bbox'], after['material'])
json.dump(res, open(fx.WD + '/tubes.json', 'w', encoding='utf-8'), indent=0)
