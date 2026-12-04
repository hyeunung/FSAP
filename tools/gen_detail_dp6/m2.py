"""DP-6 모델링 단계 2: 플랩 — 가스 스프링 판 쪽 받이(양쪽 받침) · 완충 패드 · 윗 멈춤 (이력 끝에 새 피처)
usage(작업 폴더 tools/out/detail/DP-6/m0): python -X utf8 -B ../../../../gen_detail_dp6/m2.py <stage>
stage: gs · gs2 · bump · stop · stop2"""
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
FLAP = BYNAME['U2_FLAP']['occurrences'][0]['id']; MOUNT = BYNAME['U2_FLAP_MOUNT']['occurrences'][0]['id']; TABLE = BYNAME['U2_TABLE']['occurrences'][0]['id']
STEP20 = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/purchased-step/CB5-20/CB5-20.stp'
YAX = [[0.0, 1.0, 0, 0], [-1.0, 0, 0, 0], [0, 0, 1.0, 0]]      # 볼트 local +X(축) -> world +Y


def T_of(o):
    return [list(r) for r in (o.get('transform') or IDENT)]


def rigid_joints():
    d = fx.ex('joints_now', 'joint.list')['data']
    return [x for x in d['joints'] if x.get('type') == 'rigid'], d


def props(ids):
    u = fx.call('props', {'commands': [C('occurrence.properties', occurrence=i) for i in ids], 'rollback': False, 'verbose': True})
    return [dict(name=x['name'], bbox=[round(v, 3) for v in x['total']['bbox']['min'] + x['total']['bbox']['max']], bodies=[(b['name'], round(b['volume_mm3'], 3), b.get('material')) for b in x['bodies']]) for x in u['data']['results']]


if st == 'gs':       # 7: 바깥 받침 귀판 + 사이 블록 + 바깥 고리 + 핀 늘임 + 맞춤 핀 구멍
    LO, BL, SP = 'P_RX12C1_GS_LUG_O', 'P_RX12C1_GS_SPC_BLK', 'P_RXDC02_GS_SPACER_PO'
    LI, AB, PIN = 'P_RX12C1_GS_LUG', 'P_RX12C1_GS_ARM_BLK', 'P_RX12C1_GS_PIN_P'
    before = fx.meas([LI, AB, PIN])
    DW = [(1046, -19), (1074, -19)]; BT = [(1048, -28), (1072, -28)]
    c = [C('component.activate', component='U2_FLAP'),
         nbox('DP6_GS_LUG_O', LO, 1040, 1080, -1260, -1254, -63, -13)]
    c += [cyl('DP6_GS_LUG_O_BOLT_%d' % (i + 1), LO, 2.75, [x, -1261, z], [0, 1, 0], 8) for i, (x, z) in enumerate(BT)]
    c += [cyl('DP6_GS_LUG_O_PINHOLE', LO, 4.0, [1055, -1261, -48], [0, 1, 0], 8)]
    c += [cyl('DP6_GS_LUG_O_DOWEL_%d' % (i + 1), LO, 2.5, [x, -1261, z], [0, 1, 0], 8) for i, (x, z) in enumerate(DW)]
    c += [C('material.assign', bodies=[LO], material='SUS304'),
          nbox('DP6_GS_SPC_BLK', BL, 1040, 1080, -1254, -1230, -35, -13)]
    c += [cyl('DP6_GS_SPC_BLK_BOLT_%d' % (i + 1), BL, 2.75, [x, -1255, z], [0, 1, 0], 26) for i, (x, z) in enumerate(BT)]
    c += [cyl('DP6_GS_SPC_BLK_DOWEL_%d' % (i + 1), BL, 2.5, [x, -1255, z], [0, 1, 0], 26) for i, (x, z) in enumerate(DW)]
    c += [C('material.assign', bodies=[BL], material='A5052')]
    c += [cyl('DP6_GS_LUG_DOWEL_%d' % (i + 1), LI, 2.5, [x, -1231, z], [0, 1, 0], 8) for i, (x, z) in enumerate(DW)]
    c += [cyl('DP6_GS_ARM_BLK_DOWEL_%d' % (i + 1), AB, 2.5, [x, -1224.01, z], [0, 1, 0], 10.01) for i, (x, z) in enumerate(DW)]
    c += [C('solid.cylinder', radius=4.0, height=11, base=[1055, -1260, -48], axis=[0, 1, 0], operation='join', targets=[PIN], name='DP6_GS_PIN_P_EXT'),
          ncyl('DP6_GS_SPACER_PO', SP, 7.0, [1055, -1254, -48], [0, 1, 0], 7.0), cyl('DP6_GS_SPACER_PO_HOLE', SP, 4.1, [1055, -1255, -48], [0, 1, 0], 9),
          C('material.assign', bodies=[SP], material='SUS304'), C('component.activate', component='root')]
    run('gs', c)
    a = fx.meas([LO, BL, SP, LI, AB, PIN])
    for k in a: print(k, before.get(k, {}).get('volume'), '->', a[k]['volume'], a[k]['bbox'], a[k]['material'], a[k]['closed'])
    print('exp LUG_O %.2f BLK %.2f SP %.2f PIN %.2f' % (40 * 6 * 50 - math.pi * 6 * (2 * 2.75 ** 2 + 16 + 2 * 6.25), 40 * 24 * 22 - math.pi * 24 * (2 * 2.75 ** 2 + 2 * 6.25),
                                                    math.pi * 7 * (49 - 4.1 ** 2), math.pi * 16 * 38))
if st == 'gs2':      # 7: 긴 볼트 STEP대기_CB5-45 x2 (CB5-20 STEP + 축 늘임), 맞춤 핀 STEP대기_MSTH5-45 x2, 옛 귀판 볼트 CB5-16_DP2:26 · :27 삭제
    log = {}
    old = [o for o in BYNAME['CB5-16_DP2']['occurrences'] if o['name'] in ('CB5-16_DP2:26', 'CB5-16_DP2:27')]
    assert len(old) == 2 and all(abs((o['transform'][3][1]) + 1230) < 0.01 for o in old), old
    r = run('gs_ins', [C('component.activate', component='U2_FLAP'), C('file.insert_step', path=STEP20, name='STEP대기_CB5-45_DP6')], verbose=True)
    ins = r[1]; print('insert', {k: ins.get(k) for k in ('component', 'component_name', 'occurrence', 'bodies', 'created_bodies')})
    cid, o1 = ins['component'], ins['occurrence']
    Cs2 = fx.comps('cl_gs2b'); cc = [x for x in Cs2 if x['id'] == cid][0]; bname = cc['bodies'][0]
    print('inserted body', bname, cc['name'])
    c = [C('component.activate', component=cid),
         C('solid.cylinder', radius=2.5, height=26, base=[19, 0, 0], axis=[1, 0, 0], operation='join', targets=[bname], name='DP6_CB5-45_EXT'),
         C('component.activate', component='root')]
    if bname != 'STEP대기_CB5-45_DP6': c.append(C('body.rename', body=bname, name='STEP대기_CB5-45_DP6'))
    if cc['name'] != 'STEP대기_CB5-45_DP6': c.append(C('component.rename', component=cid, name='STEP대기_CB5-45_DP6'))
    c += [C('material.assign', bodies=['STEP대기_CB5-45_DP6'], material='SCM435'),
          C('component.metadata.set', component=cid, part_number='CB5-45', bom_type='purchased',
            description='TEMP shape (STEP wait): Misumi CB5-20 STEP with shank extended to L45 (JIS B 1176 M5x45). DP-6: gas spring plate-side clevis stack bolt (outer lug t6 + spacer block 24 + inner lug t6 + arm block tap, engagement 9)'),
          C('occurrence.move', occurrence=o1, space='local', to_matrix=tm(YAX + [[1048.0, -1260.0, -28.0, 1.0]])), C('joint.rigid_group', occurrences=[FLAP, o1])]
    run('gs_bolt1', c, verbose=True)
    r = run('gs_bolt2c', [C('occurrence.copy', component=cid, parent='U2_FLAP')], verbose=True); o2 = r[0]['occurrence']
    run('gs_bolt2', [C('occurrence.move', occurrence=o2, space='local', to_matrix=tm(YAX + [[1072.0, -1260.0, -28.0, 1.0]])), C('joint.rigid_group', occurrences=[FLAP, o2])])
    r = run('gs_pin', [C('component.create', name='STEP대기_MSTH5-45_DP6', parent='U2_FLAP', activate=True),
                       ncyl('DP6_MSTH5-45', 'STEP대기_MSTH5-45_DP6', 2.5, [0, 0, 0], [1, 0, 0], 45.0),
                       C('material.assign', bodies=['STEP대기_MSTH5-45_DP6'], material='S45C'), C('component.activate', component='root')], verbose=True)
    pc = r[0]; print('pin comp', {k: pc.get(k) for k in ('component', 'occurrence', 'name')})
    pcid = pc.get('component'); po1 = pc.get('occurrence')
    if po1 is None:
        Cs3 = fx.comps('cl_gs2c'); pcx = [x for x in Cs3 if x['name'] == 'STEP대기_MSTH5-45_DP6'][0]; pcid = pcx['id']; po1 = pcx['occurrences'][0]['id']
    run('gs_pin1', [C('component.metadata.set', component=pcid, part_number='MSTH5-45', bom_type='purchased',
                      description='TEMP shape (STEP wait): dowel pin D5 x L45 (Misumi MSTH series like MSTH6-20 in this model; part number and material provisional - confirm in catalog). DP-6: locates outer lug + spacer block + inner lug on the arm block (lug slip carried by pin shear)'),
                    C('occurrence.move', occurrence=po1, space='local', to_matrix=tm(YAX + [[1046.0, -1260.0, -19.0, 1.0]])), C('joint.rigid_group', occurrences=[FLAP, po1])])
    r = run('gs_pin2c', [C('occurrence.copy', component=pcid, parent='U2_FLAP')], verbose=True); po2 = r[0]['occurrence']
    run('gs_pin2', [C('occurrence.move', occurrence=po2, space='local', to_matrix=tm(YAX + [[1074.0, -1260.0, -19.0, 1.0]])), C('joint.rigid_group', occurrences=[FLAP, po2]),
                    C('selection.delete', occurrences=[o['id'] for o in old])])
    log = dict(bolt_comp=cid, bolts=[o1, o2], pin_comp=pcid, pins=[po1, po2], deleted=[o['name'] for o in old])
    for p in props([o1, o2, po1, po2]): print(p)
    json.dump(log, open(fx.WD + '/log_gs.json', 'w'), indent=0); print(log)

if st == 'bump':     # 8: 완충 패드 t5 -> t8 (윗면 Z -31.3 -> -28.3), 받침 턱 밑면 Z -31 -> -28
    P = ['P_RX12C1_BUMP_PAD_A', 'P_RX12C1_BUMP_PAD_B']; B = ['P_RX12C1_BUMP_BRKT_A', 'P_RX12C1_BUMP_BRKT_B']
    before = fx.meas(P + B)
    c = [C('component.activate', component='U2_FLAP'),
         C('solid.cylinder', radius=5.0, height=3.0, base=[398, -448, -31.3], axis=[0, 0, 1], operation='join', targets=[P[0]], name='DP6_BUMP_PAD_A_T8'),
         C('solid.cylinder', radius=5.0, height=3.0, base=[398, -1052, -31.3], axis=[0, 0, 1], operation='join', targets=[P[1]], name='DP6_BUMP_PAD_B_T8'),
         C('component.activate', component='U2_FLAP_MOUNT'),
         box('DP6_BUMP_BRKT_A_LEDGE', B[0], 390, 404, -461, -435, -31.5, -28, 'cut'),
         box('DP6_BUMP_BRKT_B_LEDGE', B[1], 390, 404, -1065, -1039, -31.5, -28, 'cut'),
         C('component.activate', component='root')]
    run('bump', c)
    a = fx.meas(P + B)
    for k in a: print(k, before[k]['volume'], before[k]['bbox'], '->', a[k]['volume'], a[k]['bbox'], a[k]['faces'], a[k]['material'])
    print('exp pad %.3f brkt dV %.1f' % (math.pi * 25 * 8, 13 * 24 * 3))

if st == 'stop':     # 9: 윗 멈춤 블록 다시(M6 탭 -> M5, 조임 슬릿 폭 1 + 가로 볼트 자리)
    BK = 'P_RX12C1_UPSTOP_BLK'
    before = fx.meas([BK])
    c = [C('solid.remove', bodies=[BK], name='DP6_RM_UPSTOP_BLK'), C('component.activate', component='U2_FLAP_MOUNT'),
         nbox('DP6_UPSTOP_BLK', BK, 1118, 1145, -1135, -1108, -90, -40)]
    for i, z in enumerate((-62, -82)):
        c += [cyl('DP6_UPSTOP_BLK_BOLT_%d' % (i + 1), BK, 2.75, [1130, -1136, z], [0, 1, 0], 29), cyl('DP6_UPSTOP_BLK_CBORE_%d' % (i + 1), BK, 4.75, [1130, -1127, z], [0, 1, 0], 20)]
    c += [cyl('DP6_UPSTOP_BLK_M5TAP', BK, 2.1, [1128, -1120, -52], [0, 0, 1], 12.01),
          box('DP6_UPSTOP_BLK_SLIT', BK, 1128, 1146, -1120.5, -1119.5, -54, -39, 'cut'),
          cyl('DP6_UPSTOP_BLK_CLAMP_HOLE', BK, 2.75, [1138, -1107.9, -46], [0, -1, 0], 11.7),
          cyl('DP6_UPSTOP_BLK_CLAMP_TAP', BK, 2.1, [1138, -1120.4, -46], [0, -1, 0], 10.6),
          C('material.assign', bodies=[BK], material='A5052'), C('component.activate', component='root')]
    run('stop', c)
    a = fx.meas([BK]); print(before, a)
if st == 'stop2':    # 9: 멈춤 볼트 CB6-20 -> CB5-20 (컴포넌트 · occurrence 는 그대로, 실물 STEP 바디만 바꿔 끼움), 좌면 +1, 가로 조임 볼트 CB5-20
    c6 = BYNAME['CB6-20_M03_LIFT']; o1 = c6['occurrences'][0]; assert len(c6['occurrences']) == 1 and o1['parent'] == BYNAME['U2_FLAP_MOUNT']['id'], o1
    src = BYNAME['CB5-20_DP2']
    before = props([o1['id']])
    r = run('st_copy', [C('occurrence.copy', component=src['id'], parent='U2_FLAP_MOUNT')], verbose=True); tmp = r[0]['occurrence']
    run('st_move', [C('occurrence.move', occurrence=tmp, space='local', to_matrix=tm(T_of(o1)))])
    pn = props([tmp])[0]['name']
    disp = 'CB5-20_DP2 (U2_TABLE:1/U2_FLAP_MOUNT:1/%s)' % pn
    r = run('st_cb', [C('component.copy_bodies', bodies=[disp], component=c6['id'], component_path=[TABLE, MOUNT, o1['id']])], verbose=True)
    nbd = r[0]['bodies'][0]; NEW = 'CB5-20_RX12C1_UPSTOP'
    run('st_fin', [C('solid.remove', bodies=[c6['bodies'][0]], name='DP6_RM_CB6-20_UPSTOP'), C('body.rename', body=nbd, name=NEW), C('component.rename', component=c6['id'], name=NEW),
                   C('component.metadata.set', component=c6['id'], part_number='CB5-20', bom_type='purchased', description='Misumi CB5-20 STEP (DP-6: flap upper stop screw CB6-20 -> CB5-20, block tap M5 depth 12, locked by clamp slit + cross bolt, U-12)'),
                   C('selection.delete', occurrences=[tmp])])
    js, _ = rigid_joints(); mine = [x for x in js if o1['id'] in (x.get('a'), x.get('b'))]
    c = [C('joint.delete', joint=x['id']) for x in mine] + [C('occurrence.move', occurrence=o1['id'], space='local', translate=[0, 0, 1.0])]
    c += [C('joint.rigid_group', occurrences=[(x['a'] if x['b'] == o1['id'] else x['b']), o1['id']]) for x in mine]
    if not mine: c.append(C('joint.rigid_group', occurrences=[MOUNT, o1['id']]))
    run('st_seat', c)
    r = run('st_x_copy', [C('occurrence.copy', component=src['id'], parent='U2_FLAP_MOUNT')], verbose=True); xo = r[0]['occurrence']
    run('st_x', [C('occurrence.move', occurrence=xo, space='local', to_matrix=tm([[0.0, -1.0, 0, 0], [1.0, 0, 0, 0], [0, 0, 1.0, 0], [1138.0, -1108.0, -46.0, 1.0]])), C('joint.rigid_group', occurrences=[MOUNT, xo])])
    a = props([o1['id'], xo]); print('before', before, 'after', a, 'rigid joints moved', len(mine))
    json.dump(dict(stop_occ=o1['id'], cross=xo, new_name=NEW), open(fx.WD + '/log_stop.json', 'w'), indent=0)
