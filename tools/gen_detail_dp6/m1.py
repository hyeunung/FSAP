"""DP-6 모델링 단계(이력 끝에 새 피처, 앞쪽 피처는 고치지 않는다 — 옛 바디는 solid.remove 뒤 같은 이름으로 다시 그림)
usage(작업 폴더 tools/out/detail/DP-6/m0): python -X utf8 -B ../../../../gen_detail_dp6/m1.py <stage>
stage: coldel · col · lc · hmi · arm · lev"""
import json, sys, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fx
from fx import ex, C, run, tm
st = sys.argv[1]
Cs = fx.comps('cl_' + st); BYNAME = {c['name']: c for c in Cs}; BYID = {c['id']: c for c in Cs}
IDENT = [[1.0, 0, 0, 0], [0, 1.0, 0, 0], [0, 0, 1.0, 0], [0, 0, 0, 1.0]]
cyl = lambda n, tgt, r, base, axis, h, op='cut': C('solid.cylinder', radius=r, height=h, base=base, axis=axis, operation=op, targets=[tgt], name=n)
box = lambda n, tgt, x0, x1, y0, y1, z0, z1, op='join': C('solid.box', corner=[x0, y0, z0], length=round(x1 - x0, 4), width=round(y1 - y0, 4), height=round(z1 - z0, 4), operation=op, targets=[tgt], name=n)
nbox = lambda n, body, x0, x1, y0, y1, z0, z1: C('solid.box', corner=[x0, y0, z0], length=round(x1 - x0, 4), width=round(y1 - y0, 4), height=round(z1 - z0, 4), operation='new', name=n, body_name=body)
ncyl = lambda n, body, r, base, axis, h: C('solid.cylinder', radius=r, height=h, base=base, axis=axis, operation='new', name=n, body_name=body)
U1 = 2; U8 = 18          # U1_FRAME:1 · U8_PNEU:1 occurrence id


def occ(comp, sel):
    return [o for o in BYNAME[comp]['occurrences'] if sel((o.get('transform') or IDENT)[3])]


def T_of(o):
    return [list(r) for r in (o.get('transform') or IDENT)]


def copy_to(comp, parent, T, group_with, tag):
    """컴포넌트 occurrence 하나 더 놓고(to_matrix) 부모 유닛 occurrence와 리지드로 묶는다"""
    r = run(tag + '_copy', [C('occurrence.copy', component=BYNAME[comp]['id'], parent=parent)], verbose=True)
    new = r[0]['occurrence']
    run(tag + '_place', [C('occurrence.move', occurrence=new, space='local', to_matrix=tm(T)), C('joint.rigid_group', occurrences=[group_with, new])], verbose=True)
    return new


_J = {}


def rmove(o_id, translate=None, to=None):
    """리지드 조인트로 유닛에 묶인 occurrence 옮기기: 조인트를 지우고 옮긴 뒤 같은 상대와 다시 묶는다(조인트 없는 것은 그냥 옮김)"""
    if not _J:
        d = fx.ex('joints_now', 'joint.list')['data']
        _J['j'] = [x for x in d['joints'] if x.get('type') == 'rigid']
    js = [x for x in _J['j'] if o_id in (x.get('a'), x.get('b'))]
    c = [C('joint.delete', joint=x['id']) for x in js]
    c.append(C('occurrence.move', occurrence=o_id, space='local', translate=translate) if translate else C('occurrence.move', occurrence=o_id, space='local', to_matrix=tm(to)))
    for x in js:
        other = x['a'] if x['b'] == o_id else x['b']
        c.append(C('joint.rigid_group', occurrences=[other, o_id]))
    return c


def lsheet(tag, body, plane, pts, dist, holes, rule, bend, face, mat='SUS304', slots=None):
    """L 단면 판금: 스케치(닫힌 꺾은선) -> 돌출 -> 구멍 -> (장공) -> 판금 인식(rule, 바깥 모서리 굽힘)"""
    c = [C('sketch.create', plane=plane, name='SK_' + tag), C('sketch.line', points=pts, closed=True), C('sketch.finish'),
         C('solid.extrude', distance=dist, operation='new', body_name=body, name=tag)]
    for i, (pl, p0, p1, w, d) in enumerate(slots or []):
        c += [C('sketch.create', plane=pl, name='SK_%s_SLOT%d' % (tag, i + 1)), C('sketch.slot.center_to_center', p0=p0, p1=p1, width=w), C('sketch.finish'),
              C('solid.extrude', distance=d, operation='cut', targets=[body], name='%s_SLOT%d' % (tag, i + 1))]
    c += [C('sheet.convert', body=body, rule=rule, bends=[bend], face=face, name=tag + '_SM'), C('material.assign', bodies=[body], material=mat)]
    for i, (r, base, axis, h) in enumerate(holes):      # 구멍은 판금 인식 뒤에 판 면에 뚫는다(굽힘에 닿지 않는 자리)
        c.append(cyl('%s_H%d' % (tag, i + 1), body, r, base, axis, h))
    return c


if st == 'coldel':   # 5-0: 옛 아래 받이 L 컴포넌트(occurrence 하나) 삭제 — 이력 피처가 같이 없어져 뒤를 다시 계산한다(먼저 한다)
    o = BYNAME['P_RX12C2_LBRK_COL_L']['occurrences'][0]['id']
    run('coldel', [C('selection.delete', occurrences=[o])], verbose=True)

if st == 'col':      # 5: R2 받이 L 한 품번 x2 (SUS304 t6 R6, 폭 40 가운데 X 1297.5, 받이 다리 장공 2 · 기둥 다리 장공 1, 5.5 x 20.5)
    Uc = BYNAME['P_RX12C2_LBRK_COL_U']; N = 'P_RX12C2_LBRK_COL_SM'
    before = fx.meas(['P_RX12C2_LBRK_COL_U'])
    c = [C('solid.remove', bodies=['P_RX12C2_LBRK_COL_U'], name='DP6_RM_LBRK_COL_U'), C('component.activate', component=Uc['id'])]
    c += lsheet('DP6_LBRK_COL', N, dict(origin=[1277.5, 0, 0], x_dir=[0, 1, 0], y_dir=[0, 0, 1]),
                [[55, -250], [120, -250], [120, -205], [114, -205], [114, -244], [55, -244]], 40, [], 'SUS304_t6', [1297.5, 120, -250], [1297.5, 80, -250],
                slots=[(dict(origin=[0, 0, -250], x_dir=[1, 0, 0], y_dir=[0, 1, 0]), [1290, 93], [1305, 93], 5.5, 6),
                       (dict(origin=[0, 0, -250], x_dir=[1, 0, 0], y_dir=[0, 1, 0]), [1290, 67], [1305, 67], 5.5, 6),
                       (dict(origin=[0, 114, 0], x_dir=[1, 0, 0], y_dir=[0, 0, -1]), [1290, 220], [1305, 220], 5.5, 6)])
    c += [C('component.activate', component='root'), C('component.rename', component=Uc['id'], name=N),
          C('component.metadata.set', component=Uc['id'], part_number=N, description='DP-6: frame R2 receiver corner bracket, SUS304 t6 R6 sheet metal, one part x2 (upper / lower flipped 180 deg about Y), slots 5.5 x 20.5 on both legs (receiver slot X 1305, column slot X 1290)')]
    run('col_body', c)
    print(before, fx.meas([N]))
if st == 'col2':     # 5: 아래 것 = 같은 컴포넌트 occurrence 를 Y축 둘레 180도 (x -> 2595 - x, z -> -580 - z), 볼트 · 너트
    N = 'P_RX12C2_LBRK_COL_SM'
    new = copy_to(N, 'U1_FRAME', [[-1.0, 0, 0, 0], [0, 1.0, 0, 0], [0, 0, -1.0, 0], [2595.0, 0, -580.0, 1.0]], U1, 'col_L')
    mv = []; log = dict(new_bracket=new)
    b = {o['name']: o for o in occ('CB5-16_M07K_NZ', lambda p: p[0] > 1280)}; n = {o['name']: o for o in occ('HNTT8-5_M07K_PZ_PY', lambda p: p[0] > 1280)}
    mv += [C('occurrence.move', occurrence=b['CB5-16_M07K_NZ:22']['id'], space='local', translate=[0, -7, 2]),
           C('occurrence.move', occurrence=b['CB5-16_M07K_NZ:23']['id'], space='local', translate=[0, -2, 10]),
           C('occurrence.move', occurrence=b['CB5-16_M07K_NZ:24']['id'], space='local', translate=[0, -7, -2]),
           C('occurrence.move', occurrence=b['CB5-16_M07K_NZ:25']['id'], space='local', translate=[0, -2, -10]),
           C('occurrence.move', occurrence=n['HNTT8-5_M07K_PZ_PY:11']['id'], space='local', translate=[0, -7, 0]),
           C('occurrence.move', occurrence=n['HNTT8-5_M07K_PZ_PY:12']['id'], space='local', translate=[0, 0, 10]),
           C('occurrence.move', occurrence=n['HNTT8-5_M07K_PZ_PY:13']['id'], space='local', translate=[0, -7, 0]),
           C('occurrence.move', occurrence=n['HNTT8-5_M07K_PZ_PY:14']['id'], space='local', translate=[0, 0, -10])]
    run('col_move', mv)
    for src, nm, d in ((b['CB5-16_M07K_NZ:22'], 'CB5-16_M07K_NZ', [0, -33, 2]), (b['CB5-16_M07K_NZ:24'], 'CB5-16_M07K_NZ', [0, -33, -2]),
                       (n['HNTT8-5_M07K_PZ_PY:11'], 'HNTT8-5_M07K_PZ_PY', [0, -33, 0]), (n['HNTT8-5_M07K_PZ_PY:13'], 'HNTT8-5_M07K_PZ_PY', [0, -33, 0])):
        T = T_of(src); T[3] = [T[3][0] + d[0], T[3][1] + d[1], T[3][2] + d[2], 1.0]
        log[src['name'] + '+'] = copy_to(nm, 'U1_FRAME', T, U1, 'col_cp')
    json.dump(log, open(fx.WD + '/log_col.json', 'w'), indent=0); print(log)

if st == 'lc':       # 4: 라이트 커튼 받침 2개 t4 -> t6 R6 (바깥 치수 · 구멍 자리 그대로, 안쪽으로 두껍게), 볼트 8개 머리 2 물러남
    B1, B2 = 'P_M08_LC_BRKT_FR_SM_1', 'P_M08_LC_BRKT_FR_SM_2'
    before = fx.meas([B1, B2])
    pts = [[354, -1595], [360, -1595], [360, -1520], [300, -1520], [300, -1526], [354, -1526]]
    c = [C('solid.remove', bodies=[B1, B2], name='DP6_RM_LC_BRKT_FR'), C('component.activate', component='U8_PNEU')]
    for body, z0, h, zs in ((B1, -330, 80, (-310, -270)), (B2, -88, 72, (-72, -32))):
        holes = [(2.75, [353.5, -1580, z], [1, 0, 0], 7) for z in zs] + [(2.75, [315, -1526.5, z], [0, 1, 0], 7) for z in zs]
        c += lsheet('DP6_' + body[6:], body, dict(origin=[0, 0, z0], x_dir=[1, 0, 0], y_dir=[0, 1, 0]), pts, h, holes, 'SUS304_t6', [360, -1520, z0 + h / 2], [360, -1560, z0 + h / 2])
    c.append(C('component.activate', component='root'))
    for o in occ('CB5-16_M08_PX_DP2', lambda p: 300 < p[0] < 400):
        c += rmove(o['id'], [-2, 0, 0])
    for o in occ('CB5-16_M08_PY_DP2', lambda p: 300 < p[0] < 400):
        c += rmove(o['id'], [0, -2, 0])
    run('lc', c)
    a = fx.meas([B1, B2])
    for k in (B1, B2): print(k, 'before', before[k]['volume'], before[k]['bbox'], 'after', a[k])

if st == 'hmi':      # 1 · 3: HMI 판 t2 -> t4 R4 (플랜지 볼트 4), 받침판 +X 30 · M5 탭 2
    PL, MT = 'P_M08_HMI_PLATE_SM', 'P_M08_HMI_MOUNT_ML'
    before = fx.meas([PL, MT])
    holes = [(2.75, [1160.5, y, z], [1, 0, 0], 5) for y in (-446, -416) for z in (420, 460)]
    c = [C('solid.remove', bodies=[PL], name='DP6_RM_HMI_PLATE'), C('component.activate', component='U8_PNEU')]
    c += lsheet('DP6_HMI_PLATE', PL, dict(origin=[0, 0, 343], x_dir=[1, 0, 0], y_dir=[0, 1, 0]),
                [[1161, -400], [1161, -465], [1442, -465], [1442, -461], [1165, -461], [1165, -400]], 214, holes, 'SUS304_t4', [1161, -465, 450], [1300, -465, 450])
    c += [C('solid.offset_face', faces=[[1225, 115, 440]], distance=30, body=MT, name='DP6_HMI_MOUNT_WIDEN'),
          cyl('DP6_HMI_MOUNT_TAP_M5_1', MT, 2.1, [1235, 109.9, 420], [0, 1, 0], 10.2), cyl('DP6_HMI_MOUNT_TAP_M5_2', MT, 2.1, [1235, 109.9, 460], [0, 1, 0], 10.2),
          C('component.activate', component='root')]
    run('hmi', c)
    a = fx.meas([PL, MT])
    for k in (PL, MT): print(k, 'before', before[k]['volume'], before[k]['bbox'], 'after', a[k])
    print('mount exp V %.1f' % (95 * 10 * 200 - 4 * math.pi * 2.75 ** 2 * 10 - 4 * math.pi * 2.1 ** 2 * 10))
if st == 'hmi2':     # 1 · 3: 플랜지 볼트 · 너트 4, 뿌리 T형 L 2개 + 볼트 4 + 너트 2
    log = {}
    fb = BYNAME['CB5-12_M08_PX_HMI']['occurrences']; fn = BYNAME['HNTT8-5_M08_NX_PY_HMI']['occurrences']
    mv = sum([rmove(o['id'], [-2, -14.5, 0]) for o in fb] + [rmove(o['id'], [0, -14.5, 0]) for o in fn], [])
    run('hmi_move', mv)
    for o in fb:
        T = T_of(o); T[3] = [1161.0, -416.0, T[3][2], 1.0]; log[o['name'] + '+'] = copy_to('CB5-12_M08_PX_HMI', 'U8_PNEU', T, U8, 'hmi_fb')
    for o in fn:
        T = T_of(o); T[3] = [1167.5, -416.0, T[3][2], 1.0]; log[o['name'] + '+'] = copy_to('HNTT8-5_M08_NX_PY_HMI', 'U8_PNEU', T, U8, 'hmi_fn')
    py = [o for o in BYNAME['CB5-16_M08_PY']['occurrences'] if o['name'] == 'CB5-16_M08_PY:8'][0]
    px = [o for o in BYNAME['CB5-16_M08_PX_DP2']['occurrences'] if o['name'] == 'CB5-16_M08_PX_DP2:5'][0]
    for z in (420.0, 460.0):
        # T형 L: local +X -> world +X, local +Y -> world +Z, local +Z -> world -Y, 모서리 (-2260, 0, -330) -> (1205, 110, z)
        log['LBRKT_%d' % z] = copy_to('P_M07_LBRKT_PX_PZ', 'U8_PNEU', [[1.0, 0, 0, 0], [0, 0, 1.0, 0], [0, -1.0, 0, 0], [3465.0, -220.0, z, 1.0]], U8, 'hmi_lb')
        T = T_of(py); T[3] = [1235.0, 104.0, z, 1.0]; log['PY_%d' % z] = copy_to('CB5-16_M08_PY', 'U8_PNEU', T, U8, 'hmi_py')
        # 팔 +X 홈 볼트: 축 -X (CB5-16_M08_PX_DP2 의 축 +X 를 Y축 둘레 180도)
        T = T_of(px); T = [[-T[i][0], T[i][1], -T[i][2], 0.0] for i in range(3)] + [[1211.0, 50.0, z, 1.0]]; log['NX_%d' % z] = copy_to('CB5-16_M08_PX_DP2', 'U8_PNEU', T, U8, 'hmi_nx')
        T = T_of(fn[0]); T = [[-T[i][0], T[i][1], -T[i][2], 0.0] for i in range(3)] + [[1202.5, 50.0, z, 1.0]]; log['NUT_%d' % z] = copy_to('HNTT8-5_M08_NX_PY_HMI', 'U8_PNEU', T, U8, 'hmi_nut')
    json.dump(log, open(fx.WD + '/log_hmi.json', 'w'), indent=0); print(log)

if st == 'arm':      # 2: HMI 팔 Y- 끝면 3 줄임 (-460 -> -457 = 판 굽힘 안쪽 R4 끝, 길이 567). 판 뒷면 -461 까지 내밀면 굽힘 안쪽 R4 살과 193.7 mm3 겹친다
    A = 'HFS8-4080-570_M08_HMI'
    before = fx.meas([A])
    run('arm', [C('component.activate', component=A), C('solid.offset_face', faces=[[1166.0, -460.0, 440.0]], distance=-3, body=A, name='DP6_HMI_ARM_END_M3'), C('component.activate', component='root')])
    a = fx.meas([A]); print(before, a, 'dV', a[A]['volume'] - before[A]['volume'], 'per mm', before[A]['volume'] / 570, 'exp dV', -3 * before[A]['volume'] / 570)

if st == 'lev':      # 6: 레벨러 :13 ~ :15 X +120
    ids = [o['id'] for o in BYNAME['STEP대기_LEVELER_M8_M07']['occurrences'] if o['name'].split(':')[1] in ('13', '14', '15')]
    assert len(ids) == 3
    run('lev', [C('occurrence.move', occurrence=i, space='local', translate=[120, 0, 0]) for i in ids])
    u = fx.call('props', {'commands': [C('occurrence.properties', occurrence=i) for i in ids], 'rollback': False, 'verbose': True})
    for x in u['data']['results']: print(x['name'], [round(v, 3) for v in x['total']['bbox']['min'] + x['total']['bbox']['max']])
