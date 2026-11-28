"""수정 1회차: CB6-16_M03_LIFT :1~:4 -> CB6-20 (결정로그 DP5-EX1). 좌면(P_M03_LIFT_TOP 밑면, 월드 Z 156) 그대로, 끝 Z 172 -> 176.
컴포넌트 · occurrence · 리지드 묶음은 그대로 두고 실물 STEP 바디만 바꿔 끼운다(gen_detail_dp5/h1.py swap_real 과 같은 방법).
occurrence 를 지우고 새로 넣지 않는 이유: 옛 컴포넌트가 없어지면 이력 앞쪽 피처가 지워져 뒤 전체를 다시 계산한다.
usage: python -X utf8 -B b2_lift.py"""
import json, f1
from f1 import C, run, tm
Cs = f1.comps('cl_b2'); BYID = {c['id']: c for c in Cs}; BY = {c['name']: c for c in Cs}
c = BY['CB6-16_M03_LIFT']; src = BY['CB6-20_M03_LIFT']
occ = c['occurrences']; assert len(occ) == 4, occ
P = BYID[c['parent']]; assert P['name'] == 'U5_LIFT', P['name']
lift = P['occurrences'][0]
before = f1.props([o['id'] for o in occ])
r = run('l_copy', [C('occurrence.copy', component=src['id'], parent='U5_LIFT')], verbose=True)
tmp = r[0]['occurrence']
run('l_move', [C('occurrence.move', occurrence=tmp, space='local', to_matrix=tm(occ[0]['transform']))], verbose=True)
pn = f1.props([tmp])[0]
print('tmp', pn)
disp = 'CB6-20_M03_LIFT (%s/%s)' % (lift['name'], pn['name'])
NEW = 'CB6-20_M03_LIFT_TOP'
r = run('l_cb', [C('component.copy_bodies', bodies=[disp], component=c['id'], component_path=[lift['id'], occ[0]['id']])], verbose=True)
nb = r[0]['bodies'][0]
run('l_fin', [C('solid.remove', bodies=[c['bodies'][0]], name='DP5F1_RM_CB6-16_M03_LIFT'), C('body.rename', body=nb, name=NEW), C('component.rename', component=c['id'], name=NEW),
              C('component.metadata.set', component=c['id'], part_number='CB6-20',
                description='Misumi CB6-20 STEP (DP-5 fix1, decision DP5-EX1: MGPM25-40Z end plate t9 through tap M6, CB6-16 -> CB6-20 x4, seat = P_M03_LIFT_TOP bottom face, engagement 8.48 = the most this purchased part gives, M-01 exception; torque target 6.0 N-m, limit 8.0 N-m)'),
              C('selection.delete', occurrences=[tmp])])
after = f1.props([o['id'] for o in occ])
for a, b in zip(before, after): print('  ', a['name'], a['bbox'], '->', b['name'], b['bbox'], b['bodies'])
json.dump(dict(occ=[o['id'] for o in occ], before=before, after=after, new=NEW), open('log_lift.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
