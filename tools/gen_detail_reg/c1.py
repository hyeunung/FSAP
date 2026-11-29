"""REG 검사 1: J_U4_X 0~95 를 5 mm 간격으로 몰아(조인트로만, E-15) 바꾼 바디(안내·볼트 2·블록)와 고정 관 TU0604_M08P_U6 을 주변과 잰다.
자세마다 ① 안내·볼트가 캐리지를 따라갔나(bbox X = 기준 - J) ② [안내, 볼트 2] x 그 자리 이웃 틈 ③ [관 U6] x 관 둘레 이웃 틈(기준 1.0 안쪽 쌍 전부).
결과 out/detail/REG/m0/c1_sweep.json. 끝나면 REST 0."""
import json, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rg
from rg import C, ex, tool
G = 'P_M08_TUBE_BRKT_U6'; B4 = 'CB5-16_M08_PX (U4_WHEEL_N:1/CB5-16_M08_PX:4)'; B5 = 'CB5-16_M08_PX (U4_WHEEL_N:1/CB5-16_M08_PX:5)'
BLK = 'P_RX19_BLOCK_밀링'; TUBE = 'TU0604_M08P_U6'
NEW = [G, B4, B5]
vals = [float(a) for a in sys.argv[1:]] or [0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]
P = rg.WD + '/c1_sweep.json'
out = json.load(open(P, encoding='utf-8')) if os.path.exists(P) else {}
def names_in(box):
    u = tool('within', 'measure', names_only=True, within={'min': box[:3], 'max': box[3:]})
    d = u['data']
    return [b['name'] if isinstance(b, dict) else b for b in d['bodies']]
def clr(tag, bodies, against, c):
    t = time.time()
    d = ex(tag, 'inspect.clearance', bodies=bodies, against=against, clearance=c)['data']
    if not isinstance(d, dict): return {'error': str(d)[:300]}
    return {'checked': d.get('pairs_checked'), 'pruned': d.get('pairs_pruned'), 's': round(time.time() - t, 1),
            'overlaps': [(x['a'], x['b'], round(x['volume_mm3'], 3)) for x in d.get('overlaps', [])],
            'near': sorted([(x['a'], x['b'], round(x['distance_mm'], 3)) for x in d.get('near', [])], key=lambda x: x[2]),
            'unchecked': [(x.get('a'), x.get('b'), x.get('reason')) for x in d.get('unchecked', [])]}
for J in vals:
    t0 = time.time()
    dr = ex('drive', 'joint.drive', joint='J_U4_X', value=J, quiet=True)['data']
    if not isinstance(dr, dict):
        print('drive fail', J, str(dr)[:300]); break
    m = rg.meas(NEW + [BLK], 'meas_pose')
    gb = m[G]['bbox']
    follow = {k: round(m[k]['bbox'][0], 3) for k in m}
    nb = [n for n in names_in([gb[0] - 12, -18, 236, gb[3] + 12, 52, 300]) if n not in NEW]
    r1 = clr('c1a', NEW, nb, 3.0)
    tn = [n for n in names_in([-450, -140, 200, -75, 122, 345]) if n != TUBE]
    r2 = clr('c1b', [TUBE], tn, 1.0)
    out['%g' % J] = {'held': dr.get('held'), 'moved': dr.get('moved'), 'x_min': follow, 'guide_nb': len(nb), 'guide': r1, 'tube_nb': len(tn), 'tube': r2, 's': round(time.time() - t0, 1)}
    json.dump(out, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('J', J, 'x', follow[G], follow[B4], follow[BLK], '| guide nb', len(nb), 'ov', r1.get('overlaps'), 'near', r1.get('near', [])[:6], '| tube nb', len(tn), 'ov', r2.get('overlaps'), 'near', r2.get('near', [])[:6], 'unchk', len(r1.get('unchecked', [])) + len(r2.get('unchecked', [])), '%.0f s' % (time.time() - t0))
r = ex('rest_end', 'motion.play', study='REST', step=0)['data']
print('REST', r.get('moved'), r.get('conflicts'))
