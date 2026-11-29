"""DP-6 수정 1회차 모델링 단계(FSAP_v2.33.1 -> v2.33.2). 이력 끝의 DP6 피처만 지우고 다시 그린다(앞쪽 피처는 고치지 않는다).
usage(어디서든): python -X utf8 -B tools/gen_detail_dp6_fix1/m.py <stage>
stage 순서: s0 -> ren(팔 이름 562, 길다) -> arm -> plate -> fbolt -> root -> root2 -> cap -> pad -> pin
 s0     문서 확인 · edit.checkpoint · REST 0 · 컴포넌트/조인트 목록
 ren    팔 끝 피처 DP6_HMI_ARM_END_M3 지움 -> 팔 이름 HFS8-4080-567_M08_HMI -> HFS8-4080-562_M08_HMI (이름을 먼저 바꾸고 형상을 고친다)
 arm    팔 -Y 끝면 -8 (Y -460 -> -452, 길이 562)
 plate  HMI 판 t4 R4 -> t5 R5, 플랜지 65 -> 70, 구멍 Y -429 · -409 x Z 420 · 460
 fbolt  플랜지 볼트 4 · T너트 4 자리(Y -446 -> -429, -416 -> -409, 머리 1 물러남)
 root   T형 L 2개(:10 · :11) 뺌, 받침판 탭 X 1235 -> 1231 · Z 420/460 -> 410/470, 높이 80 한 장 L P_M08_HMI_LBRK_RT_SM
 root2  받침판 쪽 볼트 2 옮김, 팔 쪽 둘째 줄(Y 84) 볼트 2 + T너트 2
 cap    팔 -Y 끝 HFC8-4080-B 1개(판 Y -455 ~ -452)
 pad    완충 패드 Ø10 t8 -> 10 x 16 t8 네모
 pin    맞춤 핀 Ø5 재질 S45C -> 담금질 강"""
import json, sys, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import f1
from f1 import fx, C, run, call, props
st = sys.argv[1]
WD = fx.WD
IDENT = [[1.0, 0, 0, 0], [0, 1.0, 0, 0], [0, 0, 1.0, 0], [0, 0, 0, 1.0]]
cyl = lambda n, tgt, r, base, axis, h, op='cut': C('solid.cylinder', radius=r, height=h, base=base, axis=axis, operation=op, targets=[tgt], name=n)
nbox = lambda n, body, x0, x1, y0, y1, z0, z1: C('solid.box', corner=[x0, y0, z0], length=round(x1 - x0, 4), width=round(y1 - y0, 4), height=round(z1 - z0, 4), operation='new', name=n, body_name=body)
U8 = 18
ARM_OLD, ARM = 'HFS8-4080-567_M08_HMI', 'HFS8-4080-562_M08_HMI'
ARM_C = 7076
PL, MT, LB = 'P_M08_HMI_PLATE_SM', 'P_M08_HMI_MOUNT_ML', 'P_M08_HMI_LBRK_RT_SM'
tm = fx.tm

if st != 's0':
    Cs = fx.comps('cl_' + st); BYNAME = {c['name']: c for c in Cs}


def T_of(o):
    return [list(r) for r in (o.get('transform') or IDENT)]


def pos(o):
    return (o.get('transform') or IDENT)[3]


def rigid_joints():
    d = fx.ex('joints_now', 'joint.list')['data']
    return [x for x in d['joints'] if x.get('type') == 'rigid']


def rmove(o_id, translate, js):
    mine = [x for x in js if o_id in (x.get('a'), x.get('b'))]
    c = [C('joint.delete', joint=x['id']) for x in mine] + [C('occurrence.move', occurrence=o_id, space='local', translate=translate)]
    return c + [C('joint.rigid_group', occurrences=[(x['a'] if x['b'] == o_id else x['b']), o_id]) for x in mine]


def copy_to(comp, parent, T, group_with, tag):
    r = run(tag + '_copy', [C('occurrence.copy', component=BYNAME[comp]['id'], parent=parent)], verbose=True)
    new = r[0]['occurrence']
    run(tag + '_place', [C('occurrence.move', occurrence=new, space='local', to_matrix=tm(T)), C('joint.rigid_group', occurrences=[group_with, new])], verbose=True)
    return new


def lsheet(tag, body, plane, pts, dist, holes, rule, bend, face, mat='SUS304'):
    c = [C('sketch.create', plane=plane, name='SK_' + tag), C('sketch.line', points=pts, closed=True), C('sketch.finish'),
         C('solid.extrude', distance=dist, operation='new', body_name=body, name=tag),
         C('sheet.convert', body=body, rule=rule, bends=[bend], face=face, name=tag + '_SM'), C('material.assign', bodies=[body], material=mat)]
    for i, (r, base, axis, h) in enumerate(holes):
        c.append(cyl('%s_H%d' % (tag, i + 1), body, r, base, axis, h))
    return c


if st == 's0':
    _o = json.load(open(WD + '/r_doc_open.json', encoding='utf-8')); d = json.loads(_o['result']['content'][0]['text'])
    tl = d.get('timeline') or []
    fe = tl.get('features') if isinstance(tl, dict) else tl
    print('doc', {k: d.get(k) for k in ('name', 'dirty', 'marker', 'path')}, 'features', len(fe), 'errors', sum(1 for f in fe if f.get('error')), 'warnings', sum(1 for f in fe if f.get('warning')),
          'suppressed', [f['name'] for f in fe if f.get('suppressed')], 'bodies', len(d.get('bodies', [])))
    print('last features', [f['name'] for f in fe[-6:]])
    json.dump([f['name'] for f in fe], open(WD + '/features0.json', 'w', encoding='utf-8'), ensure_ascii=False)
    r = run('ckpt', [C('edit.checkpoint'), C('motion.play', study='REST', step=0)], verbose=True, rec=False)
    print('checkpoint', json.dumps(r[0])[:200], 'rest', json.dumps(r[1])[:200])
    Cs = fx.comps('comps0')
    json.dump(Cs, open(WD + '/comps0.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print('components', len(Cs))
    j = fx.ex('joints0', 'joint.list')['data']
    print('floating', j.get('floating'), 'errors', j.get('errors'), 'conflicts', j.get('conflicts'), 'joints', len(j['joints']), 'rigid', sum(1 for x in j['joints'] if x.get('type') == 'rigid'))

if st == 'ren':
    r = run('arm_del', [C('timeline.delete', features=['DP6_HMI_ARM_END_M3'])], verbose=True)
    print('deleted', r[0].get('deleted'), 'failing', r[0].get('failing'))
    run('arm_ren', [C('body.rename', body=ARM_OLD, name=ARM), C('component.rename', component=ARM_C, name=ARM),
                    C('component.metadata.set', component=ARM_C, part_number='HFS8-4080-562', bom_type='purchased',
                      description='Misumi HFS8-4080 cut length 562 (DP-6 fix1: was 567; -Y end Y -457 -> -452 = inner bend R5 tangent of HMI plate t5 + 3, end cap HFC8-4080-B added, root end Y 110 unchanged)')],
        verbose=True, timeout=1500)
    print(fx.meas([ARM]))

if st == 'arm':
    before = fx.meas([ARM])
    run('arm', [C('component.activate', component=ARM_C), C('solid.offset_face', faces=[[1166.0, -460.0, 440.0]], distance=-8, body=ARM, name='DP6F1_HMI_ARM_END_M8'), C('component.activate', component='root')])
    a = fx.meas([ARM]); print(before, a, 'exp V %.1f' % (before[ARM]['volume'] * 562.0 / 570.0))

if st == 'plate':
    before = fx.meas([PL])
    r = run('plate_del', [C('timeline.delete', features=['SK_DP6_HMI_PLATE', 'DP6_HMI_PLATE', 'DP6_HMI_PLATE_SM', 'DP6_HMI_PLATE_H1', 'DP6_HMI_PLATE_H2', 'DP6_HMI_PLATE_H3', 'DP6_HMI_PLATE_H4'])], verbose=True)
    print('deleted', r[0].get('deleted'), 'failing', r[0].get('failing'))
    holes = [(2.75, [1159.5, y, z], [1, 0, 0], 6) for y in (-429, -409) for z in (420, 460)]
    c = [C('sheet.manage_rules', name='SUS304_t5', thickness='5', bend_radius='5', k_factor='0.44', relief_width='1', relief_depth='1.5', active=False),
         C('component.activate', component='U8_PNEU')]
    c += lsheet('DP6F1_HMI_PLATE', PL, dict(origin=[0, 0, 343], x_dir=[1, 0, 0], y_dir=[0, 1, 0]),
                [[1160, -395], [1160, -465], [1442, -465], [1442, -460], [1165, -460], [1165, -395]], 214, holes, 'SUS304_t5', [1160, -465, 450], [1300, -465, 450])
    c.append(C('component.activate', component='root'))
    run('plate', c)
    a = fx.meas([PL]); print('before', before[PL]['volume'], before[PL]['bbox'], 'after', a[PL])
    print('exp V %.1f' % ((282 * 5 + 65 * 5 - (75 - math.pi / 4 * 75)) * 214 - 4 * math.pi * 2.75 ** 2 * 5))

if st == 'fbolt':
    js = rigid_joints(); mv = []
    for o in BYNAME['CB5-16_M08_PX_HMI']['occurrences']:
        y = pos(o)[1]; mv += rmove(o['id'], [-1, 17 if y < -430 else 7, 0], js)
    for o in BYNAME['HNTT8-5_M08_NX_PY_HMI']['occurrences']:
        y = pos(o)[1]
        if y < -400:
            mv += rmove(o['id'], [0, 17 if y < -430 else 7, 0], js)
    print(len(mv), 'commands')
    run('fbolt', mv)
    for p in props([o['id'] for o in BYNAME['CB5-16_M08_PX_HMI']['occurrences']] + [o['id'] for o in BYNAME['HNTT8-5_M08_NX_PY_HMI']['occurrences']]): print(p['name'], p['bbox'])

if st == 'root':
    js = rigid_joints()
    olds = [o for o in BYNAME['P_M07_LBRKT_PX_PZ']['occurrences'] if o['name'].split(':')[1] in ('10', '11')]
    assert len(olds) == 2 and all(1200 < p['bbox'][0] < 1210 for p in props([o['id'] for o in olds])), olds
    c = []
    for o in olds:
        c += [C('joint.delete', joint=x['id']) for x in js if o['id'] in (x.get('a'), x.get('b'))]
    c.append(C('selection.delete', occurrences=[o['id'] for o in olds]))
    run('root_rm_tl', c, verbose=True)
    r = run('root_tap_del', [C('timeline.delete', features=['DP6_HMI_MOUNT_TAP_M5_1', 'DP6_HMI_MOUNT_TAP_M5_2'])], verbose=True)
    print('deleted', r[0].get('deleted'), 'failing', r[0].get('failing'))
    before = fx.meas([MT])
    holes = [(2.75, [1204.5, y, z], [1, 0, 0], 7) for y in (50, 84) for z in (420, 460)] + [(2.75, [1231, 103.5, z], [0, 1, 0], 7) for z in (410, 470)]
    c = [C('component.activate', component='U8_PNEU'),
         cyl('DP6F1_HMI_MOUNT_TAP_M5_1', MT, 2.1, [1231, 109.9, 410], [0, 1, 0], 10.2), cyl('DP6F1_HMI_MOUNT_TAP_M5_2', MT, 2.1, [1231, 109.9, 470], [0, 1, 0], 10.2)]
    c += lsheet('DP6F1_HMI_LBRK_RT', LB, dict(origin=[0, 0, 400], x_dir=[1, 0, 0], y_dir=[0, 1, 0]),
                [[1205, 35], [1211, 35], [1211, 104], [1250, 104], [1250, 110], [1205, 110]], 80, holes, 'SUS304_t6', [1205, 110, 440], [1205, 70, 440])
    c.append(C('component.activate', component='root'))
    run('root', c)
    a = fx.meas([MT, LB]); print('mount before', before[MT]['volume'], 'after', a[MT]); print(a[LB])
    print('exp L V %.1f' % ((75 * 6 + 39 * 6 - (108 - math.pi / 4 * 108)) * 80 - 6 * math.pi * 2.75 ** 2 * 6))

if st == 'root2':
    js = rigid_joints(); log = {}
    py = {o['name']: o for o in BYNAME['CB5-16_M08_PY']['occurrences'] if 1230 < pos(o)[0] < 1240 and 400 < pos(o)[2] < 480}
    assert len(py) == 2, py.keys()
    mv = []
    for o in py.values():
        mv += rmove(o['id'], [-4, 0, -10 if pos(o)[2] < 440 else 10], js)
    run('root_py', mv)
    px = [o for o in BYNAME['CB5-16_M08_PX_DP2']['occurrences'] if 1210 < pos(o)[0] < 1212 and 45 < pos(o)[1] < 55]
    nx = [o for o in BYNAME['HNTT8-5_M08_NX_PY_HMI']['occurrences'] if 40 < pos(o)[1] < 60]
    assert len(px) == 2 and len(nx) == 2, (len(px), len(nx))
    for o in px:
        T = T_of(o); T[3] = [T[3][0], 84.0, T[3][2], 1.0]; log[o['name'] + '+'] = copy_to('CB5-16_M08_PX_DP2', 'U8_PNEU', T, U8, 'root_nx')
    for o in nx:
        T = T_of(o); T[3] = [T[3][0], 84.0, T[3][2], 1.0]; log[o['name'] + '+'] = copy_to('HNTT8-5_M08_NX_PY_HMI', 'U8_PNEU', T, U8, 'root_nut')
    json.dump(log, open(WD + '/log_root.json', 'w'), indent=0); print(log)
    for p in props([o['id'] for o in py.values()] + list(log.values())): print(p['name'], p['bbox'])

if st == 'cap':
    src = [o for o in BYNAME['HFC8-4080-B_M04_S']['occurrences'] if o['name'].endswith(':10')][0]
    p0 = props([src['id']])[0]; print('source cap', p0['name'], p0['bbox'])
    assert p0['bbox'] == [1285.0, -23.0, -330.0, 1325.0, -12.0, -250.0], p0['bbox']
    T = T_of(src); T[3] = [T[3][0] - 120.0, T[3][1] - 432.0, T[3][2] + 730.0, 1.0]
    new = copy_to('HFC8-4080-B_M04_S', 'U8_PNEU', T, U8, 'cap')
    json.dump(dict(cap=new), open(WD + '/log_cap.json', 'w'))
    for p in props([new]): print(p)

if st == 'pad':
    P = ['P_RX12C1_BUMP_PAD_A', 'P_RX12C1_BUMP_PAD_B']
    before = fx.meas(P)
    r = run('pad_del', [C('timeline.delete', features=['DP6_BUMP_PAD_A_T8', 'DP6_BUMP_PAD_B_T8'])], verbose=True)
    print('deleted', r[0].get('deleted'), 'failing', r[0].get('failing'))
    c = [C('solid.remove', bodies=P, name='DP6F1_RM_BUMP_PAD'), C('component.activate', component='U2_FLAP'),
         nbox('DP6F1_BUMP_PAD_A', P[0], 393, 403, -456, -440, -36.3, -28.3), nbox('DP6F1_BUMP_PAD_B', P[1], 393, 403, -1060, -1044, -36.3, -28.3),
         C('material.assign', bodies=P, material=before[P[0]]['material']), C('component.activate', component='root')]
    run('pad', c)
    a = fx.meas(P)
    for k in a: print(k, before[k]['volume'], before[k]['bbox'], before[k]['material'], '->', a[k]['volume'], a[k]['bbox'], a[k]['material'], a[k]['mass'])

if st == 'pin':
    mat = sys.argv[2]
    N = ['STEP대기_MSTH5-45_DP6', 'STEP대기_MSTH5-45_DP6 (U2_TABLE:1/U2_FLAP:1/STEP대기_MSTH5-45_DP6:2)']
    before = fx.meas(N)
    cid = BYNAME['STEP대기_MSTH5-45_DP6']['id']
    run('pin', [C('material.create', name=mat, density_g_cm3=7.83, color='#8a8d91'), C('material.assign', bodies=N, material=mat),
                C('component.metadata.set', component=cid, description='TEMP shape: dowel pin D5 x 45 (part number MSTH5-45 inferred, catalogue check pending). DP-6 fix1: material S45C -> hardened steel (SUJ2 quenched, yield >= 505 MPa required: shear SF 3 at flap -90 deg)')], timeout=1500)
    a = fx.meas(N)
    for k in a: print(k, before[k]['material'], before[k]['mass'], '->', a[k]['material'], a[k]['mass'], a[k]['bbox'])

if st == 'root3':    # 넘기기 전 확인에서 나온 것: 짧은 다리 구멍 Z 410 · 470 은 구멍 가장자리 ~ 판 끝 7.25 < 1.5t = 9 (M-04) -> Z 412 · 468 (9.25). 받침판 탭 · 볼트도 같이
    js = rigid_joints()
    r = run('root3_del', [C('timeline.delete', features=['DP6F1_HMI_LBRK_RT_H5', 'DP6F1_HMI_LBRK_RT_H6', 'DP6F1_HMI_MOUNT_TAP_M5_1', 'DP6F1_HMI_MOUNT_TAP_M5_2'])], verbose=True)
    print('deleted', r[0].get('deleted'), 'failing', r[0].get('failing'))
    c = [C('component.activate', component='U8_PNEU'),
         cyl('DP6F1_HMI_MOUNT_TAP_M5_1', MT, 2.1, [1231, 109.9, 412], [0, 1, 0], 10.2), cyl('DP6F1_HMI_MOUNT_TAP_M5_2', MT, 2.1, [1231, 109.9, 468], [0, 1, 0], 10.2),
         cyl('DP6F1_HMI_LBRK_RT_H5', LB, 2.75, [1231, 103.5, 412], [0, 1, 0], 7), cyl('DP6F1_HMI_LBRK_RT_H6', LB, 2.75, [1231, 103.5, 468], [0, 1, 0], 7),
         C('component.activate', component='root')]
    py = [o for o in BYNAME['CB5-16_M08_PY']['occurrences'] if 1230 < pos(o)[0] < 1232 and 400 < pos(o)[2] < 480]
    assert len(py) == 2, len(py)
    for o in py:
        c += rmove(o['id'], [0, 0, 2 if pos(o)[2] < 440 else -2], js)
    run('root3', c)
    a = fx.meas([MT, LB]); print(a[MT]['volume'], a[LB]['volume'], a[LB]['bbox'])
    for p in props([o['id'] for o in py]): print(p['name'], p['bbox'])
