"""REG 검사 3: 이웃 유닛 조인트 끝 자세에서 바꾼 바디(안내 · 볼트 2) x 그 자리 이웃 틈.
① J_U5_X 1380(먼 쪽 대차 +끝) x J_U4_X 0 · 95  ② J_U4_PRESS -8.171(누름 끝) · 0(봉제) x J_U4_X 0  ③ J_U4_STOP 0(스톱 넣음, PRESS 19.523)
끝나면 REST 0. usage: python -X utf8 -B tools/gen_detail_reg/c3.py -> out/detail/REG/m0/c3_poses.json"""
import json, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rg
from rg import C, ex, tool
G = 'P_M08_TUBE_BRKT_U6'; B4 = 'CB5-16_M08_PX (U4_WHEEL_N:1/CB5-16_M08_PX:4)'; B5 = 'CB5-16_M08_PX (U4_WHEEL_N:1/CB5-16_M08_PX:5)'
NEW = [G, B4, B5]
POSES = [('U5X1380_U4X0', {'J_U5_X': 1380, 'J_U4_X': 0}), ('U5X1380_U4X95', {'J_U5_X': 1380, 'J_U4_X': 95}),
         ('PRESS-8.171', {'J_U5_X': 0, 'J_U4_X': 0, 'J_U4_PRESS': -8.171}), ('PRESS0', {'J_U4_PRESS': 0}), ('STOP0', {'J_U4_PRESS': 19.523, 'J_U4_STOP': 0})]
out = {}
for name, js in POSES:
    t0 = time.time(); held = {}
    for jn, v in js.items():
        d = ex('drive', 'joint.drive', joint=jn, value=v, quiet=True)['data']
        held[jn] = (d.get('values', [{}])[0].get('value') if isinstance(d, dict) else str(d)[:120])
    m = rg.meas([G], 'meas_pose')
    gb = m[G]['bbox']
    u = tool('within', 'measure', names_only=True, within={'min': [gb[0] - 15, gb[1] - 15, gb[2] - 16], 'max': [gb[3] + 15, gb[4] + 15, gb[5] + 30]})
    nb = [b['name'] if isinstance(b, dict) else b for b in u['data']['bodies']]
    nb = [n for n in nb if n not in NEW]
    d = ex('c3', 'inspect.clearance', bodies=NEW, against=nb, clearance=3.0)['data']
    out[name] = {'joints': held, 'guide_bbox': gb, 'neighbors': nb, 'checked': d.get('pairs_checked'), 'pruned': d.get('pairs_pruned'),
                 'overlaps': [(x['a'], x['b'], round(x['volume_mm3'], 3)) for x in d.get('overlaps', [])],
                 'near': sorted([(x['a'], x['b'], round(x['distance_mm'], 3)) for x in d.get('near', [])], key=lambda x: x[2]), 'unchecked': d.get('unchecked')}
    print(name, held, 'nb', len(nb), 'ov', out[name]['overlaps'], 'near', out[name]['near'], '%.0f s' % (time.time() - t0))
    json.dump(out, open(rg.WD + '/c3_poses.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
r = ex('rest_end', 'motion.play', study='REST', step=0)['data']
print('REST', r.get('moved'), r.get('conflicts'))
