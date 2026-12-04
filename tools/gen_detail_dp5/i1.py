"""DP-5 단계 I: 대차판 좌면, LIFT 볼트, 체인 팔 탭 귀, 관 브래킷, 관, 아이들러, 재질 (이력 끝에 새 피처)
usage(작업 폴더 tools/out/detail/DP-5/m0): python -X utf8 -B ../../../../gen_detail_dp5/i1.py <stage>"""
import json, sys, math, fx
from fx import ex, C, run, tm
st = sys.argv[1]
Cs = fx.comps('cl_i1'); BYNAME = {c['name']: c for c in Cs}
cyl = lambda n, tgt, r, base, axis, h, op='cut': C('solid.cylinder', radius=r, height=h, base=base, axis=axis, operation=op, targets=[tgt], name=n)
box = lambda n, tgt, x0, x1, y0, y1, z0, z1, op='join': C('solid.box', corner=[x0, y0, z0], length=round(x1 - x0, 4), width=round(y1 - y0, 4), height=round(z1 - z0, 4), operation=op, targets=[tgt], name=n)
nbox = lambda n, body, x0, x1, y0, y1, z0, z1: C('solid.box', corner=[x0, y0, z0], length=round(x1 - x0, 4), width=round(y1 - y0, 4), height=round(z1 - z0, 4), operation='new', name=n, body_name=body)
ncyl = lambda n, body, r, base, axis, h: C('solid.cylinder', radius=r, height=h, base=base, axis=axis, operation='new', name=n, body_name=body)
names = []
if st == 'car':      # 4: CB6-20_M03_CAR 좌면 Ø11 깊이 1.5 (U-11: 물림을 맞추려면 머리를 내려야 함), 볼트 -1.5
    PL = 'P_M03_CAR_PLATE'
    before = fx.meas([PL])
    c = [C('component.activate', component='U5_CAR')]
    for i, (x, z) in enumerate([(-1937, 197), (-1937, 241), (-1903, 197), (-1903, 241)]):
        c.append(cyl('DP5_CAR_SEAT_%d' % (i + 1), PL, 5.5, [x, 90.5, z], [0, 1, 0], 1.6))
    c.append(C('component.activate', component='root'))
    for o in BYNAME['CB6-20_M03_CAR']['occurrences']:
        c.append(C('occurrence.move', occurrence=o['id'], space='local', translate=[0, -1.5, 0]))
    run('i_car', c)
    after = fx.meas([PL])
    exp = 4 * (math.pi * (5.5 ** 2 - 3.3 ** 2) * 1.5)
    print('car plate dV %.3f exp %.3f' % (before[PL]['volume'] - after[PL]['volume'], exp))
    names = ['CB6-20_M03_CAR']
if st == 'lift':     # 5: CB6-20_M03_LIFT 2 -> CB6-16 (좌면 = P_M03_LIFT_TOP 밑면, U5_LIFT local Z 126)
    c16 = BYNAME['CB6-16_M03_LIFT']; c20 = BYNAME['CB6-20_M03_LIFT']
    r = run('i_lift_copy', [C('occurrence.copy', component=c16['id'], parent='U5_LIFT'), C('occurrence.copy', component=c16['id'], parent='U5_LIFT')], verbose=True)
    new = [x['occurrence'] for x in r]
    T = lambda x: [[0, 0, 1.0, 0], [0, -1.0, 0, 0], [1.0, 0, 0, 0], [x, 46.0, 126.0, 1.0]]
    lift_occ = BYNAME['U5_LIFT']['occurrences'][0]['id']
    old = [o['id'] for o in c20['occurrences'] if o['name'] in ('CB6-20_M03_LIFT:1', 'CB6-20_M03_LIFT:2')]
    assert len(old) == 2, old
    run('i_lift', [C('occurrence.move', occurrence=new[0], space='local', to_matrix=tm(T(-1959.0))), C('occurrence.move', occurrence=new[1], space='local', to_matrix=tm(T(-1881.0))),
                   C('joint.rigid_group', occurrences=[lift_occ, new[0]]), C('joint.rigid_group', occurrences=[lift_occ, new[1]]),
                   C('selection.delete', occurrences=old)], verbose=True)
    print('new CB6-16 occ', new, 'deleted', old)
    json.dump(dict(new=new, deleted=old), open(fx.WD + '/log_lift.json', 'w'))
if st == 'arm':      # 6: 체인 팔 탭 귀 2 + 릴리프 4 + M5 관통 탭 4
    A = 'P_M03_CHAIN_ARM'
    before = fx.meas([A])
    c = [C('component.activate', component='U5_CAR'),
         box('DP5_ARM_TAB1', A, -1950, -1947, 83, 102, 600, 648),
         box('DP5_ARM_TAB1_RELIEF_L', A, -1951, -1944, 79, 84, 597, 600, 'cut'),
         box('DP5_ARM_TAB1_RELIEF_U', A, -1951, -1944, 79, 84, 648, 651, 'cut'),
         box('DP5_ARM_TAB2', A, -1950, -1947, 138, 182, 800, 845),
         box('DP5_ARM_TAB2_RELIEF_A', A, -1951, -1944, 135, 138, 844, 849, 'cut'),
         box('DP5_ARM_TAB2_RELIEF_B', A, -1951, -1944, 182, 185, 844, 849, 'cut')]
    for i, (y, z) in enumerate([(94, 612), (94, 636), (146, 818), (174, 818)]):
        c.append(cyl('DP5_ARM_TAP_M5_%d' % (i + 1), A, 2.1, [-1950.1, y, z], [1, 0, 0], 3.2))
    c.append(C('component.activate', component='root'))
    run('i_arm', c)
    after = fx.meas([A])
    exp = 3 * 19 * 48 + 3 * 44 * 45 - 2 * (6 * 3 * 3) - 2 * (6 * 3 * 3) - 4 * math.pi * 2.1 ** 2 * 3
    print('arm dV %.3f exp %.3f' % (after[A]['volume'] - before[A]['volume'], exp), after[A])
if st == 'brkt':     # 6 · 8: 관 브래킷 팔 2개 다시(PET-CF): _1 볼트 구멍 Y 92 -> 94, _2 관 구멍 Z 824 · 812 -> 828 · 808
    B1, B2 = 'P_M08_TUBE_BRKT_ARM_1', 'P_M08_TUBE_BRKT_ARM_2'
    before = fx.meas([B1, B2])
    c = [C('solid.remove', bodies=[B1, B2], name='DP5_RM_TUBE_BRKT_ARM'),
         C('component.activate', component=B1),
         nbox('DP5_BRKT_ARM_1_PLATE', B1, -1990, -1956, 46, 78, 616, 624),
         nbox('DP5_BRKT_ARM_1_FLANGE', B1 + '_E', -1956, -1950, 46, 100, 604, 644),
         C('solid.combine', target=B1, tools=[B1 + '_E'], operation='join', touching='one_body', name='DP5_BRKT_ARM_1_JOIN'),
         cyl('DP5_BRKT_ARM_1_TUBE_1', B1, 3.25, [-1965, 68, 614.5], [0, 0, 1], 11),
         cyl('DP5_BRKT_ARM_1_TUBE_2', B1, 3.25, [-1979, 56, 614.5], [0, 0, 1], 11),
         cyl('DP5_BRKT_ARM_1_BOLT_1', B1, 2.75, [-1956.5, 94, 612], [1, 0, 0], 7),
         cyl('DP5_BRKT_ARM_1_BOLT_2', B1, 2.75, [-1956.5, 94, 636], [1, 0, 0], 7),
         C('material.assign', bodies=[B1], material='PET-CF'),
         C('component.activate', component=B2),
         nbox('DP5_BRKT_ARM_2_PLATE', B2, -1990, -1956, 156, 164, 800, 836),
         nbox('DP5_BRKT_ARM_2_FLANGE', B2 + '_E', -1956, -1950, 140, 180, 800, 836),
         C('solid.combine', target=B2, tools=[B2 + '_E'], operation='join', touching='one_body', name='DP5_BRKT_ARM_2_JOIN'),
         cyl('DP5_BRKT_ARM_2_TUBE_1', B2, 3.25, [-1965, 154.5, 828], [0, 1, 0], 11),
         cyl('DP5_BRKT_ARM_2_TUBE_2', B2, 3.25, [-1979, 154.5, 808], [0, 1, 0], 11),
         cyl('DP5_BRKT_ARM_2_BOLT_1', B2, 2.75, [-1956.5, 146, 818], [1, 0, 0], 7),
         cyl('DP5_BRKT_ARM_2_BOLT_2', B2, 2.75, [-1956.5, 174, 818], [1, 0, 0], 7),
         C('material.assign', bodies=[B2], material='PET-CF'),
         C('component.activate', component='root'),
         C('material.assign', bodies=['P_M08_TUBE_CLAMP_CAR'], material='PET-CF')]
    px = BYNAME['CB5-16_M08_PX']
    for o in px['occurrences']:
        if o['name'] in ('CB5-16_M08_PX:6', 'CB5-16_M08_PX:7'):
            c.append(C('occurrence.move', occurrence=o['id'], space='local', translate=[0, 2.0, 0]))
    run('i_brkt', c)
    after = fx.meas([B1, B2, 'P_M08_TUBE_CLAMP_CAR'])
    for k in (B1, B2): print(k, 'before', before[k]['volume'], before[k]['bbox'], 'after', after[k])
    print(after['P_M08_TUBE_CLAMP_CAR'])
if st == 'idler':    # 7: 축 한 덩어리(Ø10 Y 90.5~115 + 턱 Ø13 Y 115~118) + 사이 고리, 안쪽 와셔 · 접시 볼트 삭제
    S, SP = 'P_M03_IDLER_SHAFT', 'P_M03_IDLER_SPACER'
    sfb = BYNAME['SFB5-12_M03_IDL']['occurrences'][0]['id']
    c = [C('solid.remove', bodies=[S, 'P_M03_IDLER_WASHER_I'], name='DP5_RM_IDLER_SHAFT_WASHER_I'),
         C('selection.delete', occurrences=[sfb]),
         C('component.activate', component='U5_WHEEL_F'),
         ncyl('DP5_IDLER_SHAFT', S, 5.0, [-390, 90.5, 390], [0, 1, 0], 24.5),
         C('solid.cylinder', radius=6.5, height=3.0, base=[-390, 115, 390], axis=[0, 1, 0], operation='join', targets=[S], name='DP5_IDLER_SHAFT_FLANGE'),
         cyl('DP5_IDLER_SHAFT_TAP_M5', S, 2.1, [-390, 90.4, 390], [0, 1, 0], 12.1),
         C('material.assign', bodies=[S], material='S45C'),
         ncyl('DP5_IDLER_SPACER', SP, 7.0, [-390, 94, 390], [0, 1, 0], 3.0),
         cyl('DP5_IDLER_SPACER_BORE', SP, 5.0, [-390, 93.9, 390], [0, 1, 0], 3.2),
         C('material.assign', bodies=[SP], material='SUS304'),
         C('component.activate', component='root')]
    run('i_idler', c)
    after = fx.meas([S, SP])
    print(S, after[S], 'exp V %.3f' % (math.pi * 25 * 24.5 + math.pi * 6.5 ** 2 * 3 - math.pi * 2.1 ** 2 * 12))
    print(SP, after[SP], 'exp V %.3f' % (math.pi * (49 - 25) * 3))
if names:
    for n in names:
        c = BYNAME[n]
        u = fx.call('props', {'commands': [C('occurrence.properties', occurrence=o['id']) for o in c['occurrences']], 'rollback': False, 'verbose': True})
        for x in u['data']['results']: print(x['name'], [round(v, 3) for v in x['total']['bbox']['min'] + x['total']['bbox']['max']])
