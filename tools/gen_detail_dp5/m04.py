"""판금 M-04 표 측정(전개 기준): python -X utf8 -B m04.py <body> <tag>
구멍 가장자리-굽힘선(>= 2t+R), 구멍-판 끝/컷 가장자리(>= 1.5t), 구멍 사이(>= 2t), 나란한 굽힘 사이(>= 4t), 플랜지(굽힘선-판 끝 >= 4t)"""
import sys, json, math, fx
def seg_d(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy
    t = 0 if L2 == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)
def segs_of_shape(s):
    out = []
    for g in s.get('segments', []):
        if 'line' in g: out.append((g['line'][0], g['line'][1]))
        elif 'polyline' in g:
            P = g['polyline']; out += list(zip(P[:-1], P[1:]))
        elif 'arc' in g:
            a = g['arc']; n = 12; c = a['center']; r = a['radius']
            P = [[c[0] + r * math.cos(math.radians(a['start_deg'] + a['sweep_deg'] * i / n)), c[1] + r * math.sin(math.radians(a['start_deg'] + a['sweep_deg'] * i / n))] for i in range(n + 1)]
            out += list(zip(P[:-1], P[1:]))
    return out
def run(body, tag):
    d = fx.ex('flat_' + tag, 'sheet.flat_pattern', body=body)['data']
    if not isinstance(d, dict): print('FLAT FAIL', str(d)[:500]); return None
    t = d['thickness']; B = d['bends']; R = B[0]['radius'] if B else 0
    cs = d['cutout_shapes']; circ = [(c['circle']['center'], c['circle']['radius']) for c in cs if 'circle' in c]
    other = [segs_of_shape(c) for c in cs if 'circle' not in c]
    ol = d['outline']; oseg = []
    for loop in ol: oseg += list(zip(loop, loop[1:] + loop[:1]))
    res = dict(body=body, flat_size=d.get('flat_size_mm'), t=t, R=R, rule=d.get('rule'), unfolded=d.get('unfolded'), bends=len(B), circles=len(circ), other_cutouts=len(other),
               bend_table=[dict(bend=b['bend'], dir=b['direction'], angle=b['angle_deg'], radius=b['radius'], length=round(b['length'], 2)) for b in B])
    hb = min(((seg_d(c, b['start'], b['end']) - r, r, b['bend'], [round(v, 2) for v in c]) for c, r in circ for b in B), default=None)
    he = min(((seg_d(c, a, b_) - r, r, [round(v, 2) for v in c]) for c, r in circ for a, b_ in oseg), default=None)
    hw = min(((seg_d(c, a, b_) - r, r, [round(v, 2) for v in c]) for c, r in circ for sg in other for a, b_ in sg), default=None)
    hh = min(((math.dist(c1, c2) - r1 - r2) for i, (c1, r1) in enumerate(circ) for (c2, r2) in circ[i + 1:]), default=None)
    # 굽힘선별: 구멍 최소 거리
    per = {}
    for b in B:
        m = min(((seg_d(c, b['start'], b['end']) - r, r) for c, r in circ), default=(None, None))
        per[b['bend']] = [None if m[0] is None else round(m[0], 3), m[1]]
    # 나란한 굽힘 사이
    bb = []
    for i, b1 in enumerate(B):
        for b2 in B[i + 1:]:
            v1 = (b1['end'][0] - b1['start'][0], b1['end'][1] - b1['start'][1]); v2 = (b2['end'][0] - b2['start'][0], b2['end'][1] - b2['start'][1])
            cr = abs(v1[0] * v2[1] - v1[1] * v2[0]) / (math.hypot(*v1) * math.hypot(*v2))
            if cr < 1e-6:
                mid = [(b2['start'][0] + b2['end'][0]) / 2, (b2['start'][1] + b2['end'][1]) / 2]
                # 두 선의 직선 거리(무한선) - 서로 겹치는 구간이 있을 때만
                n = (-v1[1] / math.hypot(*v1), v1[0] / math.hypot(*v1))
                dist = abs((mid[0] - b1['start'][0]) * n[0] + (mid[1] - b1['start'][1]) * n[1])
                u = (v1[0] / math.hypot(*v1), v1[1] / math.hypot(*v1))
                s1 = sorted([0, math.hypot(*v1)]); s2 = sorted([(b2['start'][0] - b1['start'][0]) * u[0] + (b2['start'][1] - b1['start'][1]) * u[1], (b2['end'][0] - b1['start'][0]) * u[0] + (b2['end'][1] - b1['start'][1]) * u[1]])
                if min(s1[1], s2[1]) - max(s1[0], s2[0]) > 1e-6: bb.append((round(dist, 3), b1['bend'], b2['bend']))
    # 플랜지: 굽힘선 가운데에서 선에 수직으로 가장 가까운 나란한 바깥선까지(양쪽)
    fl = []
    for b in B:
        v = (b['end'][0] - b['start'][0], b['end'][1] - b['start'][1]); L = math.hypot(*v); u = (v[0] / L, v[1] / L); n = (-u[1], u[0])
        mid = ((b['start'][0] + b['end'][0]) / 2, (b['start'][1] + b['end'][1]) / 2)
        best = {1: None, -1: None}
        allseg = oseg + [s for sg in other for s in sg]
        lines = [(x['start'], x['end']) for x in B if x is not b]
        for a, c in allseg + lines:
            w = (c[0] - a[0], c[1] - a[1]); Lw = math.hypot(*w)
            if Lw < 1e-9 or abs(w[0] * u[1] - w[1] * u[0]) / Lw > 1e-6: continue
            sa = (a[0] - mid[0]) * u[0] + (a[1] - mid[1]) * u[1]; sc = (c[0] - mid[0]) * u[0] + (c[1] - mid[1]) * u[1]
            if min(sa, sc) > 1e-6 or max(sa, sc) < -1e-6: continue   # 굽힘선 가운데를 지나는 수선이 닿는 선만
            dn = (a[0] - mid[0]) * n[0] + (a[1] - mid[1]) * n[1]
            if abs(dn) < 1e-6: continue
            sgn = 1 if dn > 0 else -1
            if best[sgn] is None or abs(dn) < best[sgn]: best[sgn] = abs(dn)
        fl.append((b['bend'], None if best[1] is None else round(best[1], 3), None if best[-1] is None else round(best[-1], 3)))
    res.update(hole_bend_min=None if hb is None else [round(hb[0], 3), hb[1], 'bend %d' % hb[2], hb[3]], need_hole_bend=2 * t + R,
               hole_edge_min=None if he is None else [round(he[0], 3), he[1], he[2]], need_hole_edge=1.5 * t,
               hole_cut_min=None if hw is None else [round(hw[0], 3), hw[1], hw[2]], hole_hole_min=None if hh is None else round(hh, 3), need_hole_hole=2 * t,
               hole_bend_per_bend=per, bend_bend_parallel=sorted(bb)[:6], need_bend_bend=4 * t, flange_each_side=fl, need_flange=4 * t)
    json.dump(dict(res, raw_bends=B), open('%s/m04_%s.json' % (fx.WD, tag), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    for k, v in res.items(): print(' ', k, v)
    return res
if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2])
