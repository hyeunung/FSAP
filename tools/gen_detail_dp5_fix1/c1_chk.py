"""수정 1회차 과제 안 검사(E-17 · E-22): 바뀐 바디 x 주변을 관련 조인트 점에서 inspect.clearance (전 사이클은 돌지 않는다)
J_U5_X 0 · 345 · 690 · 1035 · 1380, J_U5_LIFT -10 · 0 · 10 · 20 · 30, J_U5_FLOAT 0 · 20, (J_U5_X 1365 · J_U4_X 95)
usage: python -X utf8 -B c1_chk.py [poses...]  -> chk.json"""
import json, sys, re, os, f1
from f1 import ex, fx
u = f1.call('names', {'tool': 'measure', 'arguments': {'names_only': True}})['data']
ALL = [b['name'] if isinstance(b, dict) else b for b in u['bodies']]
json.dump(ALL, open('names_now.json', 'w', encoding='utf-8'), ensure_ascii=False)
CH = re.compile(r'^(P_M03_CHAIN_ARM|P_M03_CAR_PLATE|P_M08_TUBE_BRKT_ARM_1|CB5-16_M03_ARM_[3456]|CB6-20_M03_LIFT_TOP)( \(|$)')
changed = [n for n in ALL if CH.match(n)] + [n for n in ALL if re.match(r'^CB5-16_M08_PX \(U5_CAR.*:(6|7|8|9)\)$', n)]
S = json.load(open('C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/tools/out/signatures.json', encoding='utf-8'))['parts']
def near(box, m):
    out = set()
    for k, p in S.items():
        b = p['bbox']
        if all(b[2 * i] - m <= box[2 * i + 1] and box[2 * i] - m <= b[2 * i + 1] for i in range(3)): out.add(p['name'])
    return out
# 주변: 체인 팔 · 팔 1 · 볼트가 X 행정으로 지나는 띠, 승강 볼트 둘레, U5 유닛 전부
nb = near([-2000, -525, 40, 280, 400, 860], 8) | near([-1970, -1870, 35, 85, 140, 185], 12)
nb |= {p['name'] for p in S.values() if p.get('unit') in ('U5_CAR', 'U5_LIFT', 'U5_FLOAT', 'U5_WHEEL')}
against = [n for n in ALL if n not in changed and (n in nb or n.split(' (')[0] in nb) and not n.startswith('REF')]
print('changed', len(changed), changed, 'against', len(against))
POSES = {'x0': {}, 'x345': {'J_U5_X': 345}, 'x690': {'J_U5_X': 690}, 'x1035': {'J_U5_X': 1035}, 'x1380': {'J_U5_X': 1380},
         'liftm10': {'J_U5_LIFT': -10}, 'lift0': {'J_U5_LIFT': 0}, 'lift10': {'J_U5_LIFT': 10}, 'lift20': {'J_U5_LIFT': 20},
         'float20': {'J_U5_FLOAT': 20}, 'liftm10_float20': {'J_U5_LIFT': -10, 'J_U5_FLOAT': 20}, 'x1365_u4x95': {'J_U5_X': 1365, 'J_U4_X': 95}}
REST = {'J_U5_X': 0, 'J_U5_LIFT': 30, 'J_U5_FLOAT': 0, 'J_U4_X': 0}
sel = sys.argv[1:] or list(POSES)
out = json.load(open('chk.json', encoding='utf-8')) if os.path.exists('chk.json') else {}
for name in sel:
    pose = dict(REST); pose.update(POSES[name])
    for j, v in pose.items():
        r = f1.drive(j, v)
        if r.get('isError'): print('drive fail', j, v, str(r)[:200])
    d = ex('c_' + name, 'inspect.clearance', bodies=changed, against=against + changed, clearance=1.0)['data']
    if not isinstance(d, dict): print(name, 'ERR', str(d)[:400]); continue
    ov = sorted([(round(p.get('volume_mm3', 0), 3), p['a'], p['b']) for p in d.get('overlaps', [])], reverse=True)
    nr = sorted([(round(p['distance_mm'], 3), p['a'], p['b']) for p in d.get('near', []) if p['distance_mm'] > 1e-6])
    out[name] = dict(pose=pose, measured=d['pairs_checked'] + d['pairs_pruned'] > 0, pairs_checked=d['pairs_checked'], pairs_pruned=d['pairs_pruned'], truncated=d['truncated'], unchecked=d['unchecked'], overlaps=ov, near=nr,
                     touching=len([1 for p in d.get('near', []) if p['distance_mm'] <= 1e-6]))
    print(name, 'measured', out[name]['measured'], 'checked', d['pairs_checked'], 'trunc', d['truncated'], 'unchecked', len(d['unchecked']), 'overlaps', len(ov), 'near>0', len(nr))
    json.dump(out, open('chk.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
for j, v in REST.items(): f1.drive(j, v)
print('rest moved', ex('rest', 'motion.play', study='REST', step=0)['data'].get('moved'))
# 요약: 자세마다 겹침 종류
base = out.get('x0', {}).get('overlaps', [])
print('x0 overlaps:')
for v, a, b in base: print('   %.3f  %s  x  %s' % (v, a, b))
print('x0 near:', out.get('x0', {}).get('near', [])[:14])
k0 = {(a.split(' (')[0], b.split(' (')[0]) for v, a, b in base}
for name in out:
    if name == 'x0': continue
    kk = {(a.split(' (')[0], b.split(' (')[0]) for v, a, b in out[name]['overlaps']}
    print(name, 'new pairs vs x0:', sorted(kk - k0)[:10], 'gone:', sorted(k0 - kk)[:6], 'near:', out[name]['near'][:6])
