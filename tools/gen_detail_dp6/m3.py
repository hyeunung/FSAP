"""DP-6 모델링 단계 3: 넘기기 전 확인에서 나온 것 고침(같은 회차, 이력 끝의 DP6 피처만 지우고 다시 그림)
 colfix  R2 받이 L 받이 다리 Y 45~120 -> 55~120, 장공 Y 90 · 60 -> 93 · 67 (P_RX14_R2_BRKT 발 Y 1.5~51.5 와 겹침 1,150.5 mm3)
 hmifix  HMI 판 굽힘에 팔 자리 창(Z 399~481): 팔 끝 모서리가 굽힘 안쪽 R4 살과 겹침 193.7 mm3
 hmibolt 플랜지 볼트 CB5-12 -> CB5-16 (t4 플랜지에서 CB5-12 는 T너트 물림 5.9 < 7.5)
usage(작업 폴더 m0): python -X utf8 -B ../../../../gen_detail_dp6/m3.py <stage>"""
import json, sys, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fx
from fx import ex, C, run, tm
st = sys.argv[1]
Cs = fx.comps('cl_' + st); BYNAME = {c['name']: c for c in Cs}; BYID = {c['id']: c for c in Cs}
IDENT = [[1.0, 0, 0, 0], [0, 1.0, 0, 0], [0, 0, 1.0, 0], [0, 0, 0, 1.0]]
cyl = lambda n, tgt, r, base, axis, h, op='cut': C('solid.cylinder', radius=r, height=h, base=base, axis=axis, operation=op, targets=[tgt], name=n)
box = lambda n, tgt, x0, x1, y0, y1, z0, z1, op='join': C('solid.box', corner=[x0, y0, z0], length=round(x1 - x0, 4), width=round(y1 - y0, 4), height=round(z1 - z0, 4), operation=op, targets=[tgt], name=n)


def props(ids):
    u = fx.call('props', {'commands': [C('occurrence.properties', occurrence=i) for i in ids], 'rollback': False, 'verbose': True})
    return [dict(name=x['name'], bbox=[round(v, 3) for v in x['total']['bbox']['min'] + x['total']['bbox']['max']], bodies=[(b['name'], round(b['volume_mm3'], 3), b.get('material')) for b in x['bodies']]) for x in u['data']['results']]


if st == 'colfix':
    N = 'P_RX12C2_LBRK_COL_SM'; cid = BYNAME[N]['id']
    r = run('colfix_del', [C('timeline.delete', features=['SK_DP6_LBRK_COL', 'SK_DP6_LBRK_COL_SLOT1', 'SK_DP6_LBRK_COL_SLOT2', 'SK_DP6_LBRK_COL_SLOT3'])], verbose=True, rec=False)
    print('deleted', r[0].get('deleted'), 'failing', r[0].get('failing'))
    XY = dict(origin=[0, 0, -250], x_dir=[1, 0, 0], y_dir=[0, 1, 0])
    c = [C('component.activate', component=cid),
         C('sketch.create', plane=dict(origin=[1277.5, 0, 0], x_dir=[0, 1, 0], y_dir=[0, 0, 1]), name='SK_DP6_LBRK_COL'),
         C('sketch.line', points=[[55, -250], [120, -250], [120, -205], [114, -205], [114, -244], [55, -244]], closed=True), C('sketch.finish'),
         C('solid.extrude', distance=40, operation='new', body_name=N, name='DP6_LBRK_COL')]
    for i, (pl, p0, p1) in enumerate([(XY, [1290, 93], [1305, 93]), (XY, [1290, 67], [1305, 67]), (dict(origin=[0, 114, 0], x_dir=[1, 0, 0], y_dir=[0, 0, -1]), [1290, 220], [1305, 220])]):
        c += [C('sketch.create', plane=pl, name='SK_DP6_LBRK_COL_SLOT%d' % (i + 1)), C('sketch.slot.center_to_center', p0=p0, p1=p1, width=5.5), C('sketch.finish'),
              C('solid.extrude', distance=6, operation='cut', targets=[N], name='DP6_LBRK_COL_SLOT%d' % (i + 1))]
    c += [C('sheet.convert', body=N, rule='SUS304_t6', bends=[[1297.5, 120, -250]], face=[1297.5, 80, -250], name='DP6_LBRK_COL_SM'), C('material.assign', bodies=[N], material='SUS304'),
          C('component.activate', component='root')]
    b = {o['name']: o['id'] for o in BYNAME['CB5-16_M07K_NZ']['occurrences']}; n = {o['name']: o['id'] for o in BYNAME['HNTT8-5_M07K_PZ_PY']['occurrences']}
    for nm, dy in (('CB5-16_M07K_NZ:22', 3), ('CB5-16_M07K_NZ:24', 3), ('CB5-16_M07K_NZ:30', 7), ('CB5-16_M07K_NZ:31', 7)):
        c.append(C('occurrence.move', occurrence=b[nm], space='local', translate=[0, dy, 0]))
    for nm, dy in (('HNTT8-5_M07K_PZ_PY:11', 3), ('HNTT8-5_M07K_PZ_PY:13', 3), ('HNTT8-5_M07K_PZ_PY:19', 7), ('HNTT8-5_M07K_PZ_PY:20', 7)):
        c.append(C('occurrence.move', occurrence=n[nm], space='local', translate=[0, dy, 0]))
    run('colfix', c)
    print(fx.meas([N]), 'exp V %.2f' % ((65 * 6 + 39 * 6 - 23.17) * 40 - 3 * (15 * 5.5 + math.pi * 2.75 ** 2) * 6))
    for p in props([o['id'] for o in BYNAME[N]['occurrences']]): print(p)

if st == 'hmifix':
    PL = 'P_M08_HMI_PLATE_SM'; TMP = 'P_M08_HMI_PLATE_SM_NEW'
    r = run('hmifix_del', [C('timeline.delete', features=['SK_DP6_HMI_PLATE'])], verbose=True, rec=False)
    print('deleted', r[0].get('deleted'), 'failing', r[0].get('failing'))
    c = [C('component.activate', component='U8_PNEU'),
         C('sketch.create', plane=dict(origin=[0, 0, 343], x_dir=[1, 0, 0], y_dir=[0, 1, 0]), name='SK_DP6_HMI_PLATE'),
         C('sketch.line', points=[[1161, -400], [1161, -465], [1442, -465], [1442, -461], [1165, -461], [1165, -400]], closed=True), C('sketch.finish'),
         C('solid.extrude', distance=214, operation='new', body_name=TMP, name='DP6_HMI_PLATE'),
         # 굽힘 자리 창: 팔(Z 400~480) 끝 모서리가 앉는 자리. 굽힘 구간(바깥 모서리에서 t + R = 8) 전부
         box('DP6_HMI_PLATE_ARM_WINDOW', TMP, 1160, 1169, -466, -457, 399, 481, 'cut'),
         C('sheet.convert', body=TMP, rule='SUS304_t4', bends=[[1161, -465, 371], [1161, -465, 519]], face=[1300, -465, 450], name='DP6_HMI_PLATE_SM'),
         C('material.assign', bodies=[TMP], material='SUS304')]
    c += [cyl('DP6_HMI_PLATE_H%d' % (i + 1), TMP, 2.75, [1160.5, y, z], [1, 0, 0], 5) for i, (y, z) in enumerate([(y, z) for y in (-446, -416) for z in (420, 460)])]
    c += [C('body.rename', body=TMP, name=PL), C('component.activate', component='root')]
    run('hmifix', c)
    a = fx.meas([PL]); print(a)
    print('exp V %.2f' % ((281 * 4 + 61 * 4 - 10.30) * 214 - 4 * math.pi * 2.75 ** 2 * 4 - (8 * 4 + 8 * 4 - 16 - 10.30 + 0) * 82))

if st == 'hmibolt':   # 플랜지 볼트 4개: 컴포넌트 · occurrence 는 그대로, 실물 STEP 바디만 CB5-16 으로
    c12 = BYNAME['CB5-12_M08_PX_HMI']; o1 = c12['occurrences'][0]; src = BYNAME['CB5-16_M08_PX_DP2']
    before = props([o['id'] for o in c12['occurrences']])
    r = run('hb_copy', [C('occurrence.copy', component=src['id'], parent='U8_PNEU')], verbose=True); tmp = r[0]['occurrence']
    run('hb_move', [C('occurrence.move', occurrence=tmp, space='local', to_matrix=tm([list(x) for x in o1['transform']]))])
    pn = props([tmp])[0]['name']
    r = run('hb_cb', [C('component.copy_bodies', bodies=['CB5-16_M08_PX_DP2 (U8_PNEU:1/%s)' % pn], component=c12['id'], component_path=[18, o1['id']])], verbose=True)
    nbd = r[0]['bodies'][0]; NEW = 'CB5-16_M08_PX_HMI'
    run('hb_fin', [C('solid.remove', bodies=[c12['bodies'][0]], name='DP6_RM_CB5-12_HMI'), C('body.rename', body=nbd, name=NEW), C('component.rename', component=c12['id'], name=NEW),
                   C('component.metadata.set', component=c12['id'], part_number='CB5-16', bom_type='purchased', description='Misumi CB5-16 STEP (DP-6: HMI plate flange t2 -> t4, CB5-12 -> CB5-16 so the T-nut engagement stays >= 7.5)'),
                   C('selection.delete', occurrences=[tmp])])
    a = props([o['id'] for o in c12['occurrences']])
    for x, y in zip(before, a): print(x['name'], x['bbox'], '->', y['name'], y['bbox'], y['bodies'])


def jmove(o_id, translate, js):
    """리지드 조인트로 묶인 occurrence: 조인트 지우고 옮긴 뒤 같은 상대와 다시 묶음"""
    mine = [x for x in js if o_id in (x.get('a'), x.get('b'))]
    c = [C('joint.delete', joint=x['id']) for x in mine] + [C('occurrence.move', occurrence=o_id, space='local', translate=translate)]
    return c + [C('joint.rigid_group', occurrences=[(x['a'] if x['b'] == o_id else x['b']), o_id]) for x in mine]


if st == 'colfix2':   # colfix 가 볼트 옮기기에서 되돌려져 다시: 실패한 판금 인식 피처를 지우고 몸 · 장공 · 인식 · 볼트
    N = 'P_RX12C2_LBRK_COL_SM'; cid = BYNAME[N]['id']
    js = [x for x in fx.ex('joints_now', 'joint.list')['data']['joints'] if x.get('type') == 'rigid']
    r = run('colfix_del2', [C('timeline.delete', features=['DP6_LBRK_COL_SM'])], verbose=True, rec=False)
    print('deleted', r[0].get('deleted'), 'failing', r[0].get('failing'))
    XY = dict(origin=[0, 0, -250], x_dir=[1, 0, 0], y_dir=[0, 1, 0])
    c = [C('component.activate', component=cid),
         C('sketch.create', plane=dict(origin=[1277.5, 0, 0], x_dir=[0, 1, 0], y_dir=[0, 0, 1]), name='SK_DP6_LBRK_COL'),
         C('sketch.line', points=[[55, -250], [120, -250], [120, -205], [114, -205], [114, -244], [55, -244]], closed=True), C('sketch.finish'),
         C('solid.extrude', distance=40, operation='new', body_name=N, name='DP6_LBRK_COL')]
    for i, (pl, p0, p1) in enumerate([(XY, [1290, 93], [1305, 93]), (XY, [1290, 67], [1305, 67]), (dict(origin=[0, 114, 0], x_dir=[1, 0, 0], y_dir=[0, 0, -1]), [1290, 220], [1305, 220])]):
        c += [C('sketch.create', plane=pl, name='SK_DP6_LBRK_COL_SLOT%d' % (i + 1)), C('sketch.slot.center_to_center', p0=p0, p1=p1, width=5.5), C('sketch.finish'),
              C('solid.extrude', distance=6, operation='cut', targets=[N], name='DP6_LBRK_COL_SLOT%d' % (i + 1))]
    c += [C('sheet.convert', body=N, rule='SUS304_t6', bends=[[1297.5, 120, -250]], face=[1297.5, 80, -250], name='DP6_LBRK_COL_SM'), C('material.assign', bodies=[N], material='SUS304'),
          C('component.activate', component='root')]
    b = {o['name']: o['id'] for o in BYNAME['CB5-16_M07K_NZ']['occurrences']}; n = {o['name']: o['id'] for o in BYNAME['HNTT8-5_M07K_PZ_PY']['occurrences']}
    for nm, dy in (('CB5-16_M07K_NZ:22', 3), ('CB5-16_M07K_NZ:24', 3), ('CB5-16_M07K_NZ:30', 7), ('CB5-16_M07K_NZ:31', 7)):
        c += jmove(b[nm], [0, dy, 0], js)
    for nm, dy in (('HNTT8-5_M07K_PZ_PY:11', 3), ('HNTT8-5_M07K_PZ_PY:13', 3), ('HNTT8-5_M07K_PZ_PY:19', 7), ('HNTT8-5_M07K_PZ_PY:20', 7)):
        c += jmove(n[nm], [0, dy, 0], js)
    run('colfix', c)
    print(fx.meas([N]), 'exp V %.2f' % ((65 * 6 + 39 * 6 - 23.17) * 40 - 3 * (15 * 5.5 + math.pi * 2.75 ** 2) * 6))
    for p in props([o['id'] for o in BYNAME[N]['occurrences']]): print(p)

if st == 'hmifix2':   # 창 안은 판금 인식이 거부(굽힘 고리)해서 버림: 창 없는 L 판으로 다시, 팔 끝은 굽힘 안쪽 R4 끝(Y -457)까지
    PL = 'P_M08_HMI_PLATE_SM'; A = 'HFS8-4080-570_M08_HMI'
    r = run('hmifix_del2', [C('timeline.delete', features=['DP6_HMI_PLATE_SM', 'DP6_HMI_PLATE_H1', 'DP6_HMI_PLATE_H2', 'DP6_HMI_PLATE_H3', 'DP6_HMI_PLATE_H4'])], verbose=True, rec=False)
    print('deleted', r[0].get('deleted'), 'failing', r[0].get('failing'))
    c = [C('component.activate', component='U8_PNEU'),
         C('sketch.create', plane=dict(origin=[0, 0, 343], x_dir=[1, 0, 0], y_dir=[0, 1, 0]), name='SK_DP6_HMI_PLATE'),
         C('sketch.line', points=[[1161, -400], [1161, -465], [1442, -465], [1442, -461], [1165, -461], [1165, -400]], closed=True), C('sketch.finish'),
         C('solid.extrude', distance=214, operation='new', body_name=PL, name='DP6_HMI_PLATE'),
         C('sheet.convert', body=PL, rule='SUS304_t4', bends=[[1161, -465, 450]], face=[1300, -465, 450], name='DP6_HMI_PLATE_SM'),
         C('material.assign', bodies=[PL], material='SUS304')]
    c += [cyl('DP6_HMI_PLATE_H%d' % (i + 1), PL, 2.75, [1160.5, y, z], [1, 0, 0], 5) for i, (y, z) in enumerate([(y, z) for y in (-446, -416) for z in (420, 460)])]
    c += [C('component.activate', component='root'), C('timeline.edit', feature='DP6_HMI_ARM_END_1', set={'distance': '-3'})]
    run('hmifix2', c)
    print(fx.meas([PL, A]))
