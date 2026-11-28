"""DP-5 과제 안 검사(E-17 · E-22): 바뀐 바디 x 주변, J_U5_X 0 · 345 · 690 · 1035 · 1380, J_U5_LIFT -10 · 30, J_U5_FLOAT 0 · 20 에서 inspect.clearance
usage(작업 폴더 m0): python -X utf8 -B ../../../../gen_detail_dp5/chk.py [poses...]  결과 chk.json"""
import json, sys, re, fx
from fx import ex
u = fx.call('names', {'tool': 'measure', 'arguments': {'names_only': True}})['data']
ALL = [b['name'] if isinstance(b, dict) else b for b in u['bodies']]
json.dump(ALL, open(fx.WD + '/names_now.json', 'w', encoding='utf-8'), ensure_ascii=False)
CH_PAT = re.compile(r'^(P_M03_GCOV_SM|P_M03_GCOV_RBRKT_SM|STEP대기_NFPS-M5-1_RX05|CB5-20_RX05_TOP|CB5-12_RX05_B3|CB5-12_RX05_B4|CB5-12_RX05_BRKT|P_M03_CAR_PLATE|CB6-20_M03_CAR|P_M03_CHAIN_ARM|P_M08_TUBE_BRKT_ARM_[12]|TU0604_M08P_U5C_[12]|P_M03_IDLER_SHAFT|P_M03_IDLER_SPACER)( \(|$)')
changed = [n for n in ALL if CH_PAT.match(n)]
changed += [n for n in ALL if re.match(r'^CB6-16_M03_LIFT \(.*:(3|4)\)$', n)] + [n for n in ALL if re.match(r'^CB5-16_M08_PX \(U5_CAR.*:(6|7|8|9)\)$', n)]
changed += [n for n in ALL if re.match(r'^STEP대기_BRSEAL_B(25_1|25_1B|25_2|25_2B|40_1|25_3)_HOLDER$', n)]
S = json.load(open('C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/tools/out/signatures.json', encoding='utf-8'))['parts']
def near(box, m):
    out = set()
    for k, p in S.items():
        b = p['bbox']
        if all(b[2 * i] - m <= box[2 * i + 1] and box[2 * i] - m <= b[2 * i + 1] for i in range(3)): out.add(p['name'])
    return out
# 주변: 덮개 띠(전 X 행정) · 대차가 지나는 띠 · 아이들러 둘레 · U5 유닛 전부
nb = near([-2185, -415, 20, 155, 240, 525], 8) | near([-2010, -430, 40, 280, 420, 850], 8) | near([-400, -380, 80, 120, 380, 400], 12)
nb |= {p['name'] for p in S.values() if p.get('unit') in ('U5_CAR', 'U5_LIFT', 'U5_FLOAT', 'U5_WHEEL')}
against = [n for n in ALL if n not in changed and (n in nb or n.split(' (')[0] in nb)]
against = [n for n in against if not n.startswith('REF')]
print('changed', len(changed), 'against', len(against))
POSES = {'x0': {}, 'x345': {'J_U5_X': 345}, 'x690': {'J_U5_X': 690}, 'x1035': {'J_U5_X': 1035}, 'x1380': {'J_U5_X': 1380},
         'liftm10': {'J_U5_LIFT': -10}, 'float20': {'J_U5_FLOAT': 20}, 'liftm10_float20': {'J_U5_LIFT': -10, 'J_U5_FLOAT': 20}, 'x1380_u4x95': {'J_U5_X': 1365, 'J_U4_X': 95}}
REST = {'J_U5_X': 0, 'J_U5_LIFT': 30, 'J_U5_FLOAT': 0, 'J_U4_X': 0}
sel = sys.argv[1:] or list(POSES)
out = json.load(open(fx.WD + '/chk.json', encoding='utf-8')) if __import__('os').path.exists(fx.WD + '/chk.json') else {}
for name in sel:
    pose = dict(REST); pose.update(POSES[name])
    for j, v in pose.items():
        r = fx.drive(j, v)
        if r.get('isError'): print('drive fail', j, v, str(r)[:200])
    d = ex('c_' + name, 'inspect.clearance', bodies=changed, against=against + changed, clearance=1.0)['data']
    if not isinstance(d, dict): print(name, 'ERR', str(d)[:400]); continue
    ov = sorted([(round(p.get('volume_mm3', 0), 3), p['a'], p['b']) for p in d.get('overlaps', [])], reverse=True)
    nr = sorted([(round(p['distance_mm'], 3), p['a'], p['b']) for p in d.get('near', []) if p['distance_mm'] > 1e-6])
    out[name] = dict(pose=pose, measured=d['pairs_checked'] + d['pairs_pruned'] > 0, pairs_checked=d['pairs_checked'], pairs_pruned=d['pairs_pruned'], truncated=d['truncated'], unchecked=d['unchecked'], overlaps=ov, near=nr,
                     touching=len([1 for p in d.get('near', []) if p['distance_mm'] <= 1e-6]))
    print(name, 'measured', out[name]['measured'], 'checked', d['pairs_checked'], 'trunc', d['truncated'], 'unchecked', len(d['unchecked']), 'overlaps', len(ov), 'near>0', len(nr))
    json.dump(out, open(fx.WD + '/chk.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
for j, v in REST.items(): fx.drive(j, v)
print('rest', ex('rest', 'motion.play', study='REST', step=0)['data'].get('moved'))
