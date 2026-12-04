"""DP-6 수정 1회차 저장 뒤: 저장본 전수 측정(v_meas_out.json) <-> 세션 마지막 측정(r_meas_final.json) <-> 서명 -> 바뀐 것만 서명 · 체결 목록에 고쳐 넣는다(ledger.py sigpatch).
usage(작업 폴더 tools/out/detail/DP-6/m1): python -X utf8 -B ../../../../gen_detail_dp6_fix1/patch1.py v_meas_out.json [--write]"""
import json, sys, os, shutil, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'gen_detail_dp6'))
import q
ENG = 'C:/Users/hyeun/OneDrive/Documents/workspace/MechDesign_Engine/engine/tools'
PRJ = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/tools'
WD = PRJ + '/out/detail/DP-6/m1'
os.chdir(WD)
m = json.load(open(sys.argv[1], encoding='utf-8'))
if isinstance(m, list): m = m[-1]
if 'results' in m: m = m['results'][-1]
if 'result' in m and 'bodies' not in m: m = m['result']
S = json.load(open(PRJ + '/out/signatures.json', encoding='utf-8')); P = S['parts']
BOL = json.load(open(PRJ + '/out/bolts.json', encoding='utf-8'))
r3 = lambda x: round(x, 3)
M = {b['name']: b for b in m['bodies']}
def bb6(b): return [r3(b['bbox']['min'][0]), r3(b['bbox']['max'][0]), r3(b['bbox']['min'][1]), r3(b['bbox']['max'][1]), r3(b['bbox']['min'][2]), r3(b['bbox']['max'][2])]
SES = {b['name']: b for b in q.unwrap('r_meas_final.json')['data']['bodies']}
diff = [n for n in set(M) | set(SES) if n not in M or n not in SES or max(abs(a - c) for a, c in zip(bb6(M[n]), bb6(SES[n]))) > 0.01
        or abs(M[n]['volume_mm3'] - SES[n]['volume_mm3']) > max(1e-5 * abs(SES[n]['volume_mm3']), 0.01) or M[n].get('material') != SES[n].get('material')]
print('saved file bodies', len(M), 'session', len(SES), 'different', len(diff), diff[:6], 'open bodies', [n for n, b in M.items() if not b.get('closed')][:5])
changed = {}; REMOVED = []
def sig(n, unit, comp, bolt, spec):
    b = M[n]
    return dict(name=n, unit=unit, component=comp, bbox=bb6(b), volume=r3(b['volume_mm3']), mass=r3(b['mass_g']), material=b['material'], bolt=bolt, spec=spec)
for k, v in P.items():
    b = M.get(v['name'])
    if b is None:
        REMOVED.append(k); continue
    w = dict(v); w.update(bbox=bb6(b), volume=r3(b['volume_mm3']), mass=r3(b['mass_g']), material=b['material'])
    db = max(abs(a - c) for a, c in zip(v['bbox'], w['bbox'])); dv = abs((v.get('volume') or 0) - w['volume'])
    if db > 0.05 or dv > max(1e-4 * abs(v.get('volume') or 0), 0.01) or v.get('material') != w['material']:
        if v['name'].startswith('TU0') and dv <= 0.01: continue
        changed[k] = w
NEWBASE = {'HFS8-4080-562_M08_HMI': ('U8_PNEU', 'HFS8-4080-562_M08_HMI', False, ''), 'P_M08_HMI_LBRK_RT_SM': ('U8_PNEU', 'P_M08_HMI_LBRK_RT_SM', False, '')}
known = {v['name'] for v in P.values()}
for n in sorted(set(M) - known):
    base = n.split(' (')[0]
    mm = re.search(r'\((U\d_[A-Z0-9_]+):1/', n)
    if base in NEWBASE:
        unit, comp, bolt, spec = NEWBASE[base]
    else:
        sib = [v for v in P.values() if v['name'].split(' (')[0] == base]
        assert sib and mm, n
        unit = mm.group(1); comp = unit; bolt, spec = sib[0]['bolt'], sib[0]['spec']
    changed[unit + '/' + n] = sig(n, unit, comp, bolt, spec)
print('changed + new', len(changed), 'removed', len(REMOVED))
for k in REMOVED: print('  -', k[:90])
for k in sorted(changed):
    o = P.get(k); v = changed[k]
    print('  ' + ('~' if o else '+'), k[:74], v['unit'], v['component'][:22], v['spec'], v['bbox'], v['volume'], v['material'])
# ---- 체결 목록
B = {b['name']: b for b in BOL}
SRC = 'DP-6 디테일링 수정 1회차(v2.33.2)'
ACC = '머리 위 Ø8.5 x 30 프로브 겹침 0(m1/probe.json)'
KEY = 'dp6fix1_2026-11-29'
bolts_changed = []
def fast(name, spec, pos, axis, unit, comp, parts, engage, tap, src):
    e = dict(B[name]) if name in B else {}
    b = M[name]
    old_pos = e.get('pos')
    e.update(name=name, spec=spec, pos=pos, axis=axis, unit=unit, component=comp, parts=parts, engage_mm=engage, tap=tap, bbox=bb6(b), temp_shape=False, material=b['material'], src=src)
    e[KEY] = dict(old_pos=old_pos, new_pos=pos, engage_mm=engage, required_mm=7.5, ok=engage >= 7.5, access=ACC, seat_ring='8/8')
    bolts_changed.append(e)
occ = lambda base, par, i: base if i == 1 else '%s (%s/%s:%d)' % (base, par, base, i)
ARM = 'HFS8-4080-562_M08_HMI'
for i, (y, z) in enumerate([(-429, 420), (-429, 460), (-409, 420), (-409, 460)], 1):
    fast(occ('CB5-16_M08_PX_HMI', 'U8_PNEU:1', i), 'CB5-16', [1160.0, y, z], [1, 0, 0], 'U8_PNEU', 'CB5-16_M08_PX_HMI', ['P_M08_HMI_PLATE_SM', ARM, 'HNTT8-5_M08_NX_PY_HMI'], 8.5,
         'T너트(HNTT8-5, 팔 −X 면 홈) — 너트 9 가운데 8.5, 볼트 끝 ↔ 홈 바닥 1.5', SRC + ' 판 t4 -> t5(머리 1 물러남), 줄 자리 Y −446 · −416 -> −429 · −409')
LOG = json.load(open('log_root.json'))
newpx = set(LOG.values())
pxn = [n for n in M if n.startswith('CB5-16_M08_PX_DP2') and 1194 < M[n]['bbox']['min'][0] < 1196 and 400 < M[n]['bbox']['min'][2] < 480]
assert len(pxn) == 4, pxn
for n in sorted(pxn):
    b = bb6(M[n]); y = (b[2] + b[3]) / 2; z = (b[4] + b[5]) / 2
    fast(n, 'CB5-16', [1211.0, y, z], [-1, 0, 0], 'U8_PNEU', 'CB5-12_M08_PX', ['P_M08_HMI_LBRK_RT_SM', ARM, 'HNTT8-5_M08_NX_PY_HMI'], 8.06, 'T너트(HNTT8-5, 팔 +X 면 홈 Z %d)' % z,
         SRC + (' 새로: 뿌리 L 둘째 줄(Y 84)' if y > 60 else ' 상대 부품 T형 L -> 높이 80 한 장 L'))
pyn = [n for n in M if n.startswith('CB5-16_M08_PY') and 1226 < M[n]['bbox']['min'][0] < 1228 and 400 < M[n]['bbox']['min'][2] < 480]
assert len(pyn) == 2, pyn
for n in sorted(pyn):
    b = bb6(M[n]); z = (b[4] + b[5]) / 2
    fast(n, 'CB5-16', [1231.0, 104.0, z], [0, 1, 0], 'U8_PNEU', 'CB5-16_M08_PY', ['P_M08_HMI_LBRK_RT_SM', 'P_M08_HMI_MOUNT_ML'], 10.0, 'M5 탭 관통 10(받침판 t10, 밑구멍 Ø4.2)',
         SRC + ' 자리 X 1235 -> 1231 · Z 420/460 -> 410/470(뿌리 L 짧은 다리)')
miss = [e['name'] for e in bolts_changed if e['name'] not in M]
print('bolts changed', len(bolts_changed), 'names missing in model', miss)
json.dump({'parts': changed}, open('changed_parts.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(bolts_changed, open('changed_bolts.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(dict(removed_parts=REMOVED), open('removed.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
if '--write' in sys.argv:
    assert not diff and not miss, (diff[:5], miss[:5])
    for f in ('signatures', 'bolts'):
        if not os.path.exists(f + '_before_DP6fix1.json'): shutil.copyfile(PRJ + '/out/%s.json' % f, f + '_before_DP6fix1.json')
    sys.path.insert(0, ENG)
    import ledger
    rc = ledger.main(['sigpatch', '--project', PRJ, '--parts', os.path.abspath('changed_parts.json'), '--removed', ','.join(REMOVED), '--bolts', os.path.abspath('changed_bolts.json')])
    B2 = json.load(open(PRJ + '/out/bolts.json', encoding='utf-8'))
    S2 = json.load(open(PRJ + '/out/signatures.json', encoding='utf-8'))
    for b in B2:        # 팔 이름이 바뀐 것을 체결 목록의 상대 부품에도 반영(같은 볼트, 자리 그대로)
        if 'parts' in b: b['parts'] = [ARM if x == 'HFS8-4080-567_M08_HMI' else x for x in b['parts']]
    json.dump(B2, open(PRJ + '/out/bolts.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    from collections import Counter
    dia = Counter((re.match(r'(?:STEP대기_)?([A-Z]+)(\d+)', b['spec']) or [0, 0, '?'])[2] for b in B2)
    nb = sum(1 for v in S2['parts'].values() if v.get('bolt'))
    print('rc', rc, 'sig parts', len(S2['parts']), 'model bodies', len(M), 'doc', S2['doc'], S2.get('doc_hash'), 'bolts_stale', S2.get('bolts_stale'), 'bolts', len(B2), 'sig bolt parts', nb, 'by dia', dict(dia))
    print('names in model without signature', sorted(set(M) - {v['name'] for v in S2['parts'].values()})[:5], 'signature without body', sorted({v['name'] for v in S2['parts'].values()} - set(M))[:5])
    print('bolt names not in model', [b['name'] for b in B2 if b['name'] not in M][:5])
