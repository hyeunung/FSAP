"""DP-5 볼트 검사(안내서 '볼트 검사'): 좌면 고리 8점(광선) + 머리 위 접근 프로브(원통, 재고 지움)
usage(작업 폴더 m0): python -X utf8 -B ../../../../gen_detail_dp5/probe.py  -> probe.json"""
import json, math, re, fx
from fx import ex, C
ALL = json.load(open(fx.WD + '/names_now.json', encoding='utf-8'))
# (이름, 좌면 중심, 넣는 방향(머리 -> 끝), 머리 지름, 머리 높이, 볼트 길이, 좌면 부품)
B = [('CB5-20_RX05_TOP:1', [-2015, 38.25, 478], [0, 0, -1], 8.5, 5, 20, 'STEP대기_BRSEAL_B25_1_HOLDER'),
     ('CB5-20_RX05_TOP:2', [-2015, 95.75, 478], [0, 0, -1], 8.5, 5, 20, 'STEP대기_BRSEAL_B25_2_HOLDER'),
     ('CB5-20_RX05_TOP:17', [-515, 38.25, 478], [0, 0, -1], 8.5, 5, 20, 'STEP대기_BRSEAL_B25_1B_HOLDER'),
     ('CB5-12_RX05_B3:1', [-2160, 27, 297], [0, 1, 0], 8.5, 5, 12, 'P_M03_GCOV_SM'),
     ('CB5-12_RX05_B3:5', [-1300, 27, 297], [0, 1, 0], 8.5, 5, 12, 'P_M03_GCOV_SM'),
     ('CB5-12_RX05_B4:1', [-2140, 105, 259], [0, 0, 1], 8.5, 5, 12, 'P_M03_GCOV_RBRKT_SM'),
     ('CB5-12_RX05_B4:3', [-1720, 105, 259], [0, 0, 1], 8.5, 5, 12, 'P_M03_GCOV_RBRKT_SM'),
     ('CB5-12_RX05_BRKT:1', [-2140, 140, 248], [0, 0, 1], 8.5, 5, 12, 'P_M03_GCOV_RBRKT_SM'),
     ('CB6-20_M03_CAR:1', [-1937, 90.5, 197], [0, -1, 0], 10, 6, 20, 'P_M03_CAR_PLATE'),
     ('CB6-20_M03_CAR:4', [-1903, 90.5, 241], [0, -1, 0], 10, 6, 20, 'P_M03_CAR_PLATE'),
     ('CB6-16_M03_LIFT:3', [-1959, 46, 156], [0, 0, 1], 10, 6, 16, 'P_M03_LIFT_TOP'),
     ('CB6-16_M03_LIFT:4', [-1881, 46, 156], [0, 0, 1], 10, 6, 16, 'P_M03_LIFT_TOP'),
     ('CB5-16_M08_PX:6', [-1956, 94, 612], [1, 0, 0], 8.5, 5, 16, 'P_M08_TUBE_BRKT_ARM_1'),
     ('CB5-16_M08_PX:7', [-1956, 94, 636], [1, 0, 0], 8.5, 5, 16, 'P_M08_TUBE_BRKT_ARM_1'),
     ('CB5-16_M08_PX:8', [-1956, 146, 818], [1, 0, 0], 8.5, 5, 16, 'P_M08_TUBE_BRKT_ARM_2'),
     ('CB5-16_M08_PX:9', [-1956, 174, 818], [1, 0, 0], 8.5, 5, 16, 'P_M08_TUBE_BRKT_ARM_2'),
     ('CB5-12_M03_IDL:1', [-390, 87, 390], [0, 1, 0], 8.5, 5, 12, 'P_M03_IDLER_WASHER_O')]
def perp(d):
    a = [1, 0, 0] if abs(d[0]) < 0.5 else [0, 1, 0]
    u = [d[1] * a[2] - d[2] * a[1], d[2] * a[0] - d[0] * a[2], d[0] * a[1] - d[1] * a[0]]
    v = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]]
    return u, v
rays = []; idx = []
for bi, (n, p, d, dk, k, L, seat) in enumerate(B):
    u, v = perp(d); r = dk / 2 - 0.4
    for i in range(8):
        a = math.radians(45 * i + 22.5)
        o = [p[j] - 0.3 * d[j] + r * (math.cos(a) * u[j] + math.sin(a) * v[j]) for j in range(3)]
        rays.append({'origin': o, 'dir': d}); idx.append(bi)
dd = ex('seat_rays', 'view.pick', rays=rays, all=True)['data']
hits = dd.get('hits', dd.get('results', dd)) if isinstance(dd, dict) else dd
seat_ok = [0] * len(B); seat_who = [set() for _ in B]
for bi, ry, h in zip(idx, rays, hits):
    hs = h if isinstance(h, list) else (h.get('hits') if isinstance(h, dict) and 'hits' in h else [h])
    n, p, d, dk, k, L, seat = B[bi]
    for x in hs:
        if not x: continue
        dist = sum((x['point'][j] - ry['origin'][j]) * d[j] for j in range(3))
        nm = (x.get('body') or '').split(' (')[0]
        if nm.split('_')[0] in ('CB5-20', 'CB5-12', 'CB6-20', 'CB6-16', 'CB5-16') and nm.startswith(n.split(':')[0]): continue
        if abs(dist - 0.3) < 0.05:
            seat_who[bi].add(nm)
            if nm == seat: seat_ok[bi] += 1
        break
# 접근 프로브
cm = [C('component.activate', component='root')]; pn = []
for bi, (n, p, d, dk, k, L, seat) in enumerate(B):
    Lp = max(30, L + 5); top = [p[j] - (k + 0.05) * d[j] for j in range(3)]
    nm = 'PRB_%d' % bi; pn.append(nm)
    cm.append(C('solid.cylinder', radius=dk / 2, height=Lp, base=top, axis=[-x for x in d], operation='new', name='DP5_' + nm, body_name=nm))
r = fx.run('prb_make', cm, rec=False)
skip = re.compile(r'^(PRB_|REF)')
against = [n for n in ALL if not skip.match(n)]
S = json.load(open('C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/tools/out/signatures.json', encoding='utf-8'))['parts']
boxes = []
for bi, (n, p, d, dk, k, L, seat) in enumerate(B):
    Lp = max(30, L + 5); e = [p[j] - (k + Lp) * d[j] for j in range(3)]
    boxes.append([min(p[0], e[0]) - 8, max(p[0], e[0]) + 8, min(p[1], e[1]) - 8, max(p[1], e[1]) + 8, min(p[2], e[2]) - 8, max(p[2], e[2]) + 8])
near = set()
for k_, q_ in S.items():
    b = q_['bbox']
    if any(all(b[2 * i] <= bx[2 * i + 1] and bx[2 * i] <= b[2 * i + 1] for i in range(3)) for bx in boxes): near.add(q_['name'])
ag = [n for n in against if n.split(' (')[0] in near or re.match(r'^(P_M03_|P_M08_TUBE|TU0604_M08P_U5C|STEP대기_BRSEAL|STEP대기_NFPS|CB5-|CB6-)', n) and (n.split(' (')[0] in near or n.split(' (')[0] not in {q_['name'] for q_ in S.values()})]
d = ex('c_probe', 'inspect.clearance', bodies=pn, against=ag, clearance=3.0)['data']
res = []
ovl = {}; nrl = {}
if isinstance(d, dict):
    for p_ in d.get('overlaps', []):
        a, b = (p_['a'], p_['b']) if p_['a'].startswith('PRB_') else (p_['b'], p_['a'])
        ovl.setdefault(a, []).append((b, round(p_.get('volume_mm3', 0), 3)))
    for p_ in d.get('near', []):
        a, b = (p_['a'], p_['b']) if p_['a'].startswith('PRB_') else (p_['b'], p_['a'])
        nrl.setdefault(a, []).append((round(p_['distance_mm'], 3), b))
for bi, (n, p, dr, dk, k, L, seat) in enumerate(B):
    own = n.split(':')[0]
    ov = [x for x in ovl.get('PRB_%d' % bi, []) if not (x[0].split(' (')[0] == own)]
    nr = sorted(x for x in nrl.get('PRB_%d' % bi, []) if x[0] > 1e-6)[:3]
    res.append(dict(bolt=n, seat_part=seat, seat_ring='%d/8' % seat_ok[bi], seat_hit=sorted(seat_who[bi]), probe='D%g x %d' % (dk, max(30, L + 5)), blocked=ov, nearest=nr))
    print(n, 'seat', '%d/8' % seat_ok[bi], sorted(seat_who[bi]), 'blocked', ov[:4], 'near', nr[:2])
json.dump(dict(measured=(d['pairs_checked'] + d['pairs_pruned'] > 0) if isinstance(d, dict) else False, against=len(ag), bolts=res), open(fx.WD + '/probe.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
dl = fx.run('prb_del', [C('timeline.delete', features=['DP5_' + x for x in pn])], rec=False)
i = fx.tool('insp_prb', 'inspect_design', measure=False, sketches=False, timeline=False, bodies='names', joints=False)['data']
print('after delete: marker', i.get('marker'), 'bodies', len(i.get('bodies', [])), 'measured', isinstance(d, dict) and d['pairs_checked'] + d['pairs_pruned'] > 0)
