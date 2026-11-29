"""REG 저장 뒤: 저장본 전수 측정(v_meas_out.json, CLI) <-> 세션 마지막 측정(r_meas_final.json) <-> 서명 -> 바뀐 것만 서명 · 체결 목록에 고쳐 넣는다(ledger.py sigpatch).
재질 표(out/mach_props.json)의 바뀐 가공품 2개 질량도 고친다.
usage: python -X utf8 -B tools/gen_detail_reg/p1.py [--write]"""
import json, sys, os, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rg
from rg import q
ENG = 'C:/Users/hyeun/OneDrive/Documents/workspace/MechDesign_Engine/engine/tools'
PRJ = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/tools'
WD = rg.WD
m = json.load(open(WD + '/v_meas_out.json', encoding='utf-8'))
if isinstance(m, list): m = m[-1]
if 'results' in m: m = m['results'][-1]
if 'result' in m and 'bodies' not in m: m = m['result']
S = json.load(open(PRJ + '/out/signatures.json', encoding='utf-8')); P = S['parts']
BOL = json.load(open(PRJ + '/out/bolts.json', encoding='utf-8'))
r3 = lambda x: round(x, 3)
M = {b['name']: b for b in m['bodies']}
def bb6(b): return [r3(b['bbox']['min'][0]), r3(b['bbox']['max'][0]), r3(b['bbox']['min'][1]), r3(b['bbox']['max'][1]), r3(b['bbox']['min'][2]), r3(b['bbox']['max'][2])]
SES = {b['name']: b for b in q.unwrap(WD + '/r_meas_final.json')['data']['bodies']}
diff = [n for n in set(M) | set(SES) if n not in M or n not in SES or max(abs(a - c) for a, c in zip(bb6(M[n]), bb6(SES[n]))) > 0.01
        or abs(M[n]['volume_mm3'] - SES[n]['volume_mm3']) > max(1e-5 * abs(SES[n]['volume_mm3']), 0.01) or M[n].get('material') != SES[n].get('material')]
print('saved file bodies', len(M), 'session', len(SES), 'different', len(diff), diff[:6], 'open bodies', [n for n, b in M.items() if not b.get('closed')][:5])
changed = {}; REMOVED = []
for k, v in P.items():
    b = M.get(v['name'])
    if b is None:
        REMOVED.append(k); continue
    w = dict(v); w.update(bbox=bb6(b), volume=r3(b['volume_mm3']), mass=r3(b['mass_g']), material=b['material'])
    db = max(abs(a - c) for a, c in zip(v['bbox'], w['bbox'])); dv = abs((v.get('volume') or 0) - w['volume'])
    if db > 0.05 or dv > max(1e-4 * abs(v.get('volume') or 0), 0.01) or v.get('material') != w['material']:
        if v['name'].startswith('TU0') and dv <= 0.01: continue      # 쓸어 만든 관의 bbox 잡음(앞 회차와 같은 처리)
        changed[k] = w
new = sorted(set(M) - {v['name'] for v in P.values()})
print('changed', len(changed), 'removed', len(REMOVED), 'new', new[:5])
for k in sorted(changed):
    o = P[k]; v = changed[k]
    print('  ~', k[:70], '|', o['bbox'], o['volume'], o['material'], '->', v['bbox'], v['volume'], v['material'])
EXPECT = {'U4_WHEEL_N/CB5-16_M08_PX (U4_WHEEL_N:1/CB5-16_M08_PX:4)', 'U4_WHEEL_N/CB5-16_M08_PX (U4_WHEEL_N:1/CB5-16_M08_PX:5)', 'U4_WHEEL_N/P_M08_TUBE_BRKT_U6', 'U4_XCAR/P_RX19_BLOCK_밀링'}
print('as expected', set(changed) == EXPECT and not REMOVED and not new)
B = {b['name']: b for b in BOL}
bolts_changed = []
for n, x in (('CB5-16_M08_PX (U4_WHEEL_N:1/CB5-16_M08_PX:4)', -218.0), ('CB5-16_M08_PX (U4_WHEEL_N:1/CB5-16_M08_PX:5)', -202.0)):
    e = dict(B[n]); old = e.get('pos')
    e.update(pos=[x, 20.5, 258.0], axis=[0, 0, -1], parts=['P_M08_TUBE_BRKT_U6', 'P_RX19_BLOCK_밀링'], engage_mm=8.0, tap='M5 탭 관통(블록 선반 t14 Z 236~250, 밑구멍 Ø4.2)', bbox=bb6(M[n]),
             material=M[n]['material'], src='REG 디테일링 회귀 수정(v2.33.3): 받침을 선반 윗면 미끄럼 안내로 다시 그림 — 자리 %s -> 위에서 아래로' % old)
    e['reg_2026-11-29'] = dict(old_pos=old, old_axis=[1, 0, 0], new_pos=e['pos'], axis_head_to_tip=[0, 0, -1], engage_mm=8.0, required_mm=7.5, ok=True, thread='탭(가공품)', thread_body='P_RX19_BLOCK_밀링',
                               thread_overlap_mm3=46.244, access='머리 위 Ø8.5 x 30 프로브 겹침 0(m0/c2_probe.json)', seat='PET-CF 좌면 — 조임 1.5 N·m(좌면 SF 1.32), 나사 고정제, 와셔 없이(DP-4 지시 그대로)', sunk=False)
    bolts_changed.append(e)
json.dump({'parts': changed}, open(WD + '/changed_parts.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(bolts_changed, open(WD + '/changed_bolts.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
if '--write' in sys.argv:
    assert not diff and set(changed) == EXPECT and not REMOVED and not new, (diff[:5], sorted(changed), REMOVED, new)
    for f in ('signatures', 'bolts', 'mach_props'):
        if not os.path.exists(WD + '/%s_before_REG.json' % f): shutil.copyfile(PRJ + '/out/%s.json' % f, WD + '/%s_before_REG.json' % f)
    sys.path.insert(0, ENG)
    import ledger
    rc = ledger.main(['sigpatch', '--project', PRJ, '--parts', WD + '/changed_parts.json', '--bolts', WD + '/changed_bolts.json'])
    S2 = json.load(open(PRJ + '/out/signatures.json', encoding='utf-8')); B2 = json.load(open(PRJ + '/out/bolts.json', encoding='utf-8'))
    print('rc', rc, 'sig parts', len(S2['parts']), 'model bodies', len(M), 'doc', S2['doc'], S2.get('doc_hash'), 'bolts_stale', S2.get('bolts_stale'), 'bolts', len(B2))
    print('names in model without signature', sorted(set(M) - {v['name'] for v in S2['parts'].values()})[:5], 'signature without body', sorted({v['name'] for v in S2['parts'].values()} - set(M))[:5])
    MP = json.load(open(PRJ + '/out/mach_props.json', encoding='utf-8'))
    for n in ('P_M08_TUBE_BRKT_U6', 'P_RX19_BLOCK_밀링'):
        MP[n] = {'mats': [M[n]['material']], 'mass_g': r3(M[n]['mass_g']), 'nb': 1}
        print('mach_props', n, MP[n])
    json.dump(MP, open(PRJ + '/out/mach_props.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
