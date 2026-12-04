"""DP-5 검도 수정 1회차(v2.32.1): 과제 안 동작 검사(E-03 · E-17). 세션 41087, 작업 폴더 tools/out/detail/DP-5/v1, 저장 안 함.
바뀐 · 새 바디(scope.json) x 주변, 관련 조인트 점에서 inspect.clearance. 결과 v0.json
usage: python -X utf8 -B v0_chk.py [poses...]"""
import json, sys, re, os
import fx
fx.PORT = 41087
fx.WD = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/tools/out/detail/DP-5/v1'
os.chdir(fx.WD)
from fx import ex
T = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/tools'
if not os.path.exists('names_now.json'):
    u = fx.call('names', {'tool': 'measure', 'arguments': {'names_only': True}})['data']
    ALL = [b['name'] if isinstance(b, dict) else b for b in u['bodies']]
    json.dump(ALL, open('names_now.json', 'w', encoding='utf-8'), ensure_ascii=False)
ALL = json.load(open('names_now.json', encoding='utf-8'))
sc = json.load(open('scope_DP-5.json', encoding='utf-8'))
strip = lambda s: s.split('/', 1)[1]
ch0 = {strip(x) for x in sc['changed'] + sc['added']}
ch0 |= {n for n in ALL if re.match(r'^CB5-16_M08_PX \(U5_CAR.*:(6|7|8|9)\)$', n) or re.match(r'^CB5-16_M08_PY \(U5_CAR.*:(44|45)\)$', n) or re.match(r'^CB6-20_M03_CAR( \(|$)', n)}
changed = [n for n in ALL if n in ch0]
miss = sorted(ch0 - set(ALL))
S = json.load(open(T + '/out/signatures.json', encoding='utf-8'))['parts']
byname = {}
for k, p in S.items(): byname[strip(k)] = p
def near(box, m):
    out = set()
    for k, p in S.items():
        b = p['bbox']
        if all(b[2 * i] - m <= box[2 * i + 1] and box[2 * i] - m <= b[2 * i + 1] for i in range(3)): out.add(strip(k))
    return out
nbs = {strip(x) for x in sc['neighbors']}
# 행정으로 쓸린 상자: U5_CAR · U5_LIFT · U5_FLOAT 쪽 바뀐 바디는 +X 1380, Z -40..0, 나머지는 제자리. 6 mm 안
for n in changed:
    p = byname.get(n)
    if not p: continue
    b = list(p['bbox'])
    mov = p.get('unit', '') in ('U5_CAR', 'U5_LIFT', 'U5_FLOAT', 'U5_WHEEL') or 'U5_CAR' in n or 'U5_LIFT' in n
    if mov: b[1] += 1380; b[4] -= 40; b[5] += 20
    nbs |= near(b, 6)
nbs |= {strip(k) for k, p in S.items() if p.get('unit') in ('U5_CAR', 'U5_LIFT', 'U5_FLOAT', 'U5_WHEEL')}
against = [n for n in ALL if n not in ch0 and n in nbs and not n.startswith('REF')]
print('changed', len(changed), 'missing', miss[:5], 'against', len(against))
POSES = {'x0': {}, 'x345': {'J_U5_X': 345}, 'x690': {'J_U5_X': 690}, 'x1035': {'J_U5_X': 1035}, 'x1380': {'J_U5_X': 1380},
         'lift20': {'J_U5_LIFT': 20}, 'lift10': {'J_U5_LIFT': 10}, 'lift0': {'J_U5_LIFT': 0}, 'liftm10': {'J_U5_LIFT': -10},
         'float5': {'J_U5_FLOAT': 5}, 'float10': {'J_U5_FLOAT': 10}, 'float15': {'J_U5_FLOAT': 15}, 'float20': {'J_U5_FLOAT': 20},
         'liftm10_float20': {'J_U5_LIFT': -10, 'J_U5_FLOAT': 20}, 'x1000_liftm10_float10': {'J_U5_X': 1000, 'J_U5_LIFT': -10, 'J_U5_FLOAT': 10},
         'x1380_liftm10_float12': {'J_U5_X': 1380, 'J_U5_LIFT': -10, 'J_U5_FLOAT': 12}, 'x1365_u4x95': {'J_U5_X': 1365, 'J_U4_X': 95}}
REST = {'J_U5_X': 0, 'J_U5_LIFT': 30, 'J_U5_FLOAT': 0, 'J_U4_X': 0}
sel = sys.argv[1:] or list(POSES)
out = json.load(open('v1.json', encoding='utf-8')) if os.path.exists('v1.json') else {}
out['_scope'] = dict(changed=len(changed), missing=miss, against=len(against))
for name in sel:
    pose = dict(REST); pose.update(POSES[name])
    for j, v in pose.items():
        r = fx.drive(j, v)
        if r.get('isError'): print('drive fail', j, v, str(r)[:200])
    d = ex('c_' + name, 'inspect.clearance', bodies=changed, against=against + changed, clearance=2.0)['data']
    if not isinstance(d, dict): print(name, 'ERR', str(d)[:400]); continue
    ov = sorted([(round(p.get('volume_mm3', 0), 3), p['a'], p['b']) for p in d.get('overlaps', [])], reverse=True)
    nr = sorted([(round(p['distance_mm'], 3), p['a'], p['b']) for p in d.get('near', []) if p['distance_mm'] > 1e-6])
    out[name] = dict(pose=pose, measured=d['pairs_checked'] + d['pairs_pruned'] > 0, pairs_checked=d['pairs_checked'], pairs_pruned=d['pairs_pruned'], truncated=d['truncated'], unchecked=d['unchecked'], overlaps=ov, near=nr,
                     touching=sorted([(p['a'], p['b']) for p in d.get('near', []) if p['distance_mm'] <= 1e-6]))
    print(name, 'measured', out[name]['measured'], 'checked', d['pairs_checked'], 'trunc', d['truncated'], 'unchecked', len(d['unchecked']), 'overlaps', len(ov), 'near>0', len(nr))
    json.dump(out, open('v1.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
for j, v in REST.items(): fx.drive(j, v)
print('rest', ex('rest', 'motion.play', study='REST', step=0)['data'])

# 대기 자세 추가 측정: 승강 볼트 끝 <-> 실린더 몸 · 대차판(틈 6), 체인 팔 <-> 덮개 · 관 · 홀더(틈 8)
lt = [n for n in ALL if n.startswith('CB6-20_M03_LIFT_TOP')]
d = ex('c_lift_tip', 'inspect.clearance', bodies=lt, against=[n for n in ALL if n.startswith(('MGPM25-40Z_M03_BODY', 'P_M03_CAR_PLATE', 'P_M03_LIFT_SIDE'))], clearance=6.0)['data']
out['_lift_tip'] = dict(measured=d['pairs_checked'] + d['pairs_pruned'] > 0, near=sorted([(round(p['distance_mm'], 3), p['a'], p['b']) for p in d.get('near', [])]), overlaps=[(p['a'], p['b'], round(p.get('volume_mm3', 0), 3)) for p in d.get('overlaps', [])])
print('lift tip', out['_lift_tip'])
ag = [n for n in against if n.startswith(('P_M03_GCOV', 'TU0604', 'STEP대기_BRSEAL', 'STEP대기_NFPS', 'CB5-20_RX05', 'CB5-12_RX05', 'P_M07_BEAM', 'P_M08_TUBE', 'STEP대기_2400', '2400.'))]
d = ex('c_arm_gap', 'inspect.clearance', bodies=['P_M03_CHAIN_ARM', 'P_M08_TUBE_BRKT_ARM_1'], against=ag, clearance=8.0)['data']
out['_arm_gap'] = dict(measured=d['pairs_checked'] + d['pairs_pruned'] > 0, against=len(ag), near=sorted([(round(p['distance_mm'], 3), p['a'], p['b']) for p in d.get('near', [])]), overlaps=[(p['a'], p['b'], round(p.get('volume_mm3', 0), 3)) for p in d.get('overlaps', [])])
for x in out['_arm_gap']['near'][:25]: print('  arm gap', x)
print('arm ov', out['_arm_gap']['overlaps'])
json.dump(out, open('v1.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
