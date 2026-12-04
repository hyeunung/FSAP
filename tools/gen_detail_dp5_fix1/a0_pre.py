"""수정 1회차 0단계: 문서 확인 · 체크포인트 · 대기 자세 · 재 볼 것(대차판 탭 깊이, 체인 끝 브래킷 구멍, 볼트 자리)
usage: python -X utf8 -B a0_pre.py"""
import json, f1
from f1 import C, ex, tool, call
d = json.loads(json.load(open('r_doc_open.json', encoding='utf-8'))['result']['content'][0]['text'])
tl = d.get('timeline') or []
fe = tl.get('features') if isinstance(tl, dict) else tl
print('open', {k: d.get(k) for k in ('name', 'dirty', 'marker', 'path')}, 'features', len(fe), 'errors', sum(1 for f in fe if f.get('error')), 'warnings', sum(1 for f in fe if f.get('warning')),
      'suppressed', [f['name'] for f in fe if f.get('suppressed')], 'bodies', len(d.get('bodies', [])))
print('checkpoint', json.dumps(ex('ckpt', 'edit.checkpoint')['data'], ensure_ascii=False)[:200])
r = ex('rest0', 'motion.play', study='REST', step=0)['data']
print('REST 0', json.dumps(r, ensure_ascii=False)[:300])
Cs = f1.comps('comps0')
json.dump(Cs, open('comps0.json', 'w', encoding='utf-8'), ensure_ascii=False)
BY = {c['name']: c for c in Cs}
for n in ('U5_CAR', 'U5_LIFT', 'CB6-16_M03_LIFT', 'CB6-20_M03_LIFT', 'CB6-20_M03_CAR', 'CB5-16_M08_PX', 'CB5-12_M03_3', 'CB5-16_M08_PY', 'P_M08_TUBE_BRKT_ARM_1'):
    c = BY.get(n)
    if not c:
        print(n, 'NO COMPONENT'); continue
    print(n, 'id', c['id'], 'parent', c.get('parent'), 'bodies', c.get('bodies')[:6] if c.get('bodies') else None, 'occ', [(o['id'], o['name']) for o in c['occurrences']][:10])
    for o in c['occurrences'][:10]:
        if n in ('CB6-16_M03_LIFT', 'CB6-20_M03_LIFT', 'CB5-16_M08_PX', 'U5_CAR', 'U5_LIFT') and (n != 'CB5-16_M08_PX' or o['name'].split(':')[-1] in ('6', '7', '8', '9')):
            print('   ', o['name'], o.get('transform'))
print('U5_CAR bodies', [b for b in BY['U5_CAR'].get('bodies', []) if 'CHAIN' in b or 'CB5-12_M03' in b or '2400' in b])
m = f1.meas(['P_M03_CHAIN_ARM', 'CB5-12_M03_3', 'CB5-12_M03_4', 'CB5-12_M03_5', 'CB5-12_M03_6', 'P_M03_CAR_PLATE', 'STEP대기_2400.05.12PZ_M', 'P_M08_TUBE_BRKT_ARM_1', 'P_M08_TUBE_BRKT_ARM_2', 'P_M03_LIFT_TOP'])
for k, v in m.items(): print(k, v)
json.dump(m, open('before.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
for body in ('P_M03_CAR_PLATE', 'STEP대기_2400.05.12PZ_M', 'P_M03_CHAIN_ARM'):
    cs = f1.cyls(body, 'topo_' + body[-6:])
    print(body, 'cylinders', len(cs))
    for c in cs:
        o = c['origin']; a = c['axis']
        if body == 'P_M03_CAR_PLATE' and not (abs(abs(a[2]) - 1) < 1e-6 and 85 < o[1] < 91): continue
        print('   r', round(c['radius'], 3), 'o', [round(v, 3) for v in o], 'axis', [round(v, 3) for v in a], 'ext', [round(v, 3) for v in c['extent']])
