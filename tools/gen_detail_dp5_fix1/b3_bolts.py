"""수정 1회차: 체인 팔 t5 에 딸린 볼트
- CB5-16_M08_PX:6 · :7 +6 Y (귀 1 탭 축 Y 94 -> 100)
- 발 볼트 2(대차판 윗변 M5 탭) · 체인 끝 브래킷 볼트 2: CB5-12 -> CB5-16 (좌면이 2 올라가 CB5-12 는 물림 7.0 < 7.5)
  CB5-12_M03_4 · _5 · _6 (occurrence 하나짜리) 은 컴포넌트 · occurrence · 리지드 묶음을 그대로 두고 실물 STEP 바디만 바꿔 끼우고 +2 Z -> CB5-16_M03_ARM_4 · _5 · _6
  CB5-12_M03_3 은 U2_FLAP 의 볼트 4개와 한 컴포넌트라 바디를 못 바꾼다 -> :1 만 지우고 purchased-step/CB5-16 을 새 컴포넌트 CB5-16_M03_ARM_3 으로 넣는다
  (occurrence 하나짜리 옛 컴포넌트를 지우면 이력 앞쪽 피처가 없어져 뒤 전체를 다시 계산한다 - 첫 시도에서 16분 넘게 끝나지 않아 세션을 다시 열었다)
usage: python -X utf8 -B b3_bolts.py"""
import json, f1
from f1 import C, run, tm
Cs = f1.comps('cl_b1'); BY = {c['name']: c for c in Cs}
car = BY['U5_CAR']['occurrences'][0]['id']
px = {o['name']: o['id'] for o in BY['CB5-16_M08_PX']['occurrences']}
run('b_px', [C('occurrence.move', occurrence=px['CB5-16_M08_PX:6'], space='local', translate=[0, 6.0, 0]),
             C('occurrence.move', occurrence=px['CB5-16_M08_PX:7'], space='local', translate=[0, 6.0, 0])])
print('PX', f1.props([px['CB5-16_M08_PX:6'], px['CB5-16_M08_PX:7']]))
SEAT = {3: (-1940.0, 88.0, 425.0), 4: (-1920.0, 88.0, 425.0), 5: (-1940.0, 215.0, 850.0), 6: (-1940.0, 258.0, 850.0)}
T = lambda p: [[0, 0, -1.0, 0], [0, 1.0, 0, 0], [1.0, 0, 0, 0], [p[0], p[1], p[2], 1.0]]     # 볼트 축(로컬 +X) = 월드 -Z, 원점 = 머리 좌면
old = {k: BY['CB5-12_M03_%d' % k] for k in (3, 4, 5, 6)}
for k in (4, 5, 6): assert len(old[k]['occurrences']) == 1 and old[k]['parent'] == 0, old[k]
o3 = [o for o in old[3]['occurrences'] if o['name'] == 'CB5-12_M03_3:1'][0]; assert o3['parent'] == 0 and len(old[3]['occurrences']) > 1
N3 = 'CB5-16_M03_ARM_3'
STEP = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/purchased-step/CB5-16/CB5-16.stp'
DESC = 'Misumi CB5-16 STEP (DP-5 fix1: chain arm P_M03_CHAIN_ARM t3 -> t5 raises the seat 2 mm, CB5-12 -> CB5-16 keeps engagement >= 1.5d, M-01)'
r = run('b_ins', [C('component.activate', component='root'), C('file.insert_step', path=STEP, name=N3, matrix=tm(T(SEAT[3])))], verbose=True)
ins = r[1]; comp3, occ3 = ins['component'], ins['occurrence']
p3 = f1.props([occ3])[0]; print('insert', comp3, occ3, p3)
b3 = p3['bodies'][0][0]
run('b_ren3', [C('body.rename', body=b3, name=N3), C('component.metadata.set', component=comp3, part_number='CB5-16', description=DESC + ' - foot bolt into P_M03_CAR_PLATE top edge M5 tap')])
log = dict(px=[px['CB5-16_M08_PX:6'], px['CB5-16_M08_PX:7']], comp3=comp3, occ3=occ3, swapped=[])
for k in (4, 5, 6):
    c = old[k]; o = c['occurrences'][0]; NEW = 'CB5-16_M03_ARM_%d' % k
    r = run('b_sw%d' % k, [C('occurrence.move', occurrence=o['id'], space='local', to_matrix=tm(T(SEAT[k]))),
                           C('occurrence.move', occurrence=occ3, space='local', to_matrix=tm(T(SEAT[k]))),
                           C('component.copy_bodies', bodies=[N3], component=c['id'])], verbose=True)
    nb = r[2]['bodies'][0]
    run('b_fin%d' % k, [C('solid.remove', bodies=[c['bodies'][0]], name='DP5F1_RM_CB5-12_M03_%d' % k), C('body.rename', body=nb, name=NEW), C('component.rename', component=c['id'], name=NEW),
                        C('component.metadata.set', component=c['id'], part_number='CB5-16',
                          description=DESC + (' - foot bolt into P_M03_CAR_PLATE top edge M5 tap' if k == 4 else ' - chain end bracket 2400.05.12PZ bolt'))])
    log['swapped'].append(dict(comp=c['id'], occ=o['id'], old=c['name'], new=NEW))
run('b_end', [C('occurrence.move', occurrence=occ3, space='local', to_matrix=tm(T(SEAT[3]))),
              C('joint.rigid_group', occurrences=[car, occ3]),
              C('selection.delete', occurrences=[o3['id']])], verbose=True)
ids = [occ3] + [x['occ'] for x in log['swapped']]
p = f1.props(ids)
for x in p: print('  ', x)
log['props'] = p; log['deleted'] = [o3['id'], o3['name']]
json.dump(log, open('log_bolts.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
