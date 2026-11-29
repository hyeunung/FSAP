"""REG 검사 2(대기 자세, 프로브는 dry_run 묶음으로 만들고 되돌린다 - 설계에 안 남음):
① 볼트 검사(M-01): 머리 위 Ø8.5 x 30 프로브 2 x 이웃 겹침
② 끼우는 길(M-12): 안내 bbox 를 +Z 로 30(높이 20 + 10) 올린 상자 x 이웃 겹침
③ 잘못 끼움(M-12): 볼트 줄 가운데 (-210, 20.5) 세로축 둘레 180도 돌린 자세(발 Y 14.5~47, 세움 Y 3~14.5)와 뒤집은 자세(세움이 선반 속 Z 238~250) x 블록 겹침
usage: python -X utf8 -B tools/gen_detail_reg/c2.py   -> out/detail/REG/m0/c2_probe.json"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rg
from rg import C, tool
G = 'P_M08_TUBE_BRKT_U6'; B4 = 'CB5-16_M08_PX (U4_WHEEL_N:1/CB5-16_M08_PX:4)'; B5 = 'CB5-16_M08_PX (U4_WHEEL_N:1/CB5-16_M08_PX:5)'
BLK = 'P_RX19_BLOCK_밀링'
u = tool('within2', 'measure', names_only=True, within={'min': [-246, -26, 230], 'max': [-174, 67, 310]})
nb = [b['name'] if isinstance(b, dict) else b for b in u['data']['bodies']]
others = [n for n in nb if n not in (G, B4, B5)]
print('neighbors', len(nb), nb)
cmds = [
    C('solid.cylinder', radius=4.25, height=30, base=[-218, 20.5, 263], axis='Z', operation='new', body_name='PRB_BOLT_1', name='PRB_BOLT_1'),
    C('solid.cylinder', radius=4.25, height=30, base=[-202, 20.5, 263], axis='Z', operation='new', body_name='PRB_BOLT_2', name='PRB_BOLT_2'),
    C('solid.box', corner=[-226, -6, 270], length=32, width=44, height=30, operation='new', body_name='PRB_PATH', name='PRB_PATH'),
    C('solid.box', corner=[-226, 14.5, 250], length=32, width=32.5, height=8, operation='new', body_name='PRB_MIS_Z180_FOOT', name='PRB_MIS_Z180_FOOT'),
    C('solid.box', corner=[-226, 3, 250], length=32, width=11.5, height=20, operation='new', body_name='PRB_MIS_Z180_RISER', name='PRB_MIS_Z180_RISER'),
    C('solid.box', corner=[-226, 3, 238], length=32, width=11.5, height=12, operation='new', body_name='PRB_MIS_FLIP_RISER', name='PRB_MIS_FLIP_RISER'),
    C('inspect.clearance', bodies=['PRB_BOLT_1', 'PRB_BOLT_2', 'PRB_PATH'], against=nb, clearance=0.0),
    C('inspect.clearance', bodies=['PRB_MIS_Z180_FOOT', 'PRB_MIS_Z180_RISER', 'PRB_MIS_FLIP_RISER'], against=others, clearance=0.0),
]
r = rg.call('c2_probe', {'tool': 'batch', 'arguments': {'commands': cmds, 'dry_run': True, 'verbose': False}})
d = r['data']
if not isinstance(d, dict):
    print('FAIL', str(d)[:1500]); sys.exit(2)
print({k: d.get(k) for k in ('ok', 'dry_run', 'rolled_back')})
res = {'neighbors': nb, 'dry_run': d.get('dry_run'), 'rolled_back': d.get('rolled_back')}
for tag, x in (('bolt_path', d['results'][6]), ('mis', d['results'][7])):
    res[tag] = {'checked': x.get('pairs_checked'), 'pruned': x.get('pairs_pruned'),
                'overlaps': [(o['a'], o['b'], round(o['volume_mm3'], 3)) for o in x.get('overlaps', [])],
                'near': [(o['a'], o['b'], round(o['distance_mm'], 3)) for o in x.get('near', [])], 'unchecked': x.get('unchecked')}
    print(tag, json.dumps(res[tag], ensure_ascii=False)[:1200])
json.dump(res, open(rg.WD + '/c2_probe.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
i = tool('insp_c2', 'inspect_design', measure=False, sketches=False, timeline='summary', bodies='names', joints=False)['data']
fe = i['timeline']['features'] if isinstance(i['timeline'], dict) else i['timeline']
print('after', {k: i.get(k) for k in ('dirty', 'marker')}, 'features', len(fe), 'PRB left', [f['name'] for f in fe if f['name'].startswith('PRB_')], 'bodies', len(i['bodies']))
