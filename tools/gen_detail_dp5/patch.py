"""DP-5 저장 뒤: 저장본 전수 측정(v_meas_out.json) <-> 세션 마지막 측정 <-> 서명 -> 바뀐 것만 서명 · 체결 목록에 고쳐 넣는다(ledger.py sigpatch).
usage(작업 폴더 tools/out/detail/DP-5/m0): python -X utf8 -B ../../../../gen_detail_dp5/patch.py v_meas_out.json [--write]"""
import json, sys, os, shutil, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import q
ENG = 'C:/Users/hyeun/OneDrive/Documents/workspace/MechDesign_Engine/engine/tools'
PRJ = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/tools'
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
REN = [('CB4-12_RX05_B3', 'CB5-12_RX05_B3', 'CB5-12'), ('CB4-12_RX05_B4', 'CB5-12_RX05_B4', 'CB5-12'), ('CB4-20_RX05_TOP', 'CB5-20_RX05_TOP', 'CB5-20'), ('STEP대기_NFPS-M4-1_RX05', 'STEP대기_NFPS-M5-1_RX05', 'NFPS-M5-1')]
REMOVED = ['U5_WHEEL_F/P_M03_IDLER_WASHER_I', 'SFB5-12_M03_IDL/SFB5-12_M03_IDL', 'U5_LIFT/CB6-20_M03_LIFT', 'U5_LIFT/CB6-20_M03_LIFT (U5_LIFT:1/CB6-20_M03_LIFT:2)']
changed = {}
for k, v in list(P.items()):
    for old, new, spec in REN:
        if v['name'] == old or v['name'].startswith(old + ' ('):
            nn = v['name'].replace(old, new); nk = k.replace(old, new); b = M[nn]
            changed[nk] = dict(v, name=nn, component=v['component'].replace(old, new), bbox=bb6(b), volume=r3(b['volume_mm3']), mass=r3(b['mass_g']), material=b['material'], spec=spec)
            REMOVED.append(k)
assert all(k in P for k in REMOVED), [k for k in REMOVED if k not in P]
# 남은 CB6-20_M03_LIFT:3 (U2_FLAP_MOUNT) 은 occurrence 가 하나만 남아 이름이 바뀌었을 수 있다
k3 = [k for k, v in P.items() if v['name'].startswith('CB6-20_M03_LIFT (U2_TABLE')]
n3 = [n for n in M if n.split(' (')[0] == 'CB6-20_M03_LIFT']
print('CB6-20_M03_LIFT left in model', n3, 'sig key', k3)
if k3 and n3 and P[k3[0]]['name'] != n3[0]:
    v = P[k3[0]]; b = M[n3[0]]
    nk = k3[0].split('/')[0] + '/' + n3[0]
    changed[nk] = dict(v, name=n3[0], bbox=bb6(b), volume=r3(b['volume_mm3']), mass=r3(b['mass_g']), material=b['material']); REMOVED.append(k3[0])
gone = {P[k]['name'] for k in REMOVED}
left = gone & set(M)
print('removed names still in model (name reuse):', sorted(left)[:5])
for k, v in P.items():
    if k in REMOVED: continue
    b = M.get(v['name'])
    if b is None:
        print('MISSING in model', k); continue
    w = dict(v); w.update(bbox=bb6(b), volume=r3(b['volume_mm3']), mass=r3(b['mass_g']), material=b['material'])
    db = max(abs(a - c) for a, c in zip(v['bbox'], w['bbox'])); dv = abs((v.get('volume') or 0) - w['volume'])
    if db > 0.05 or dv > max(1e-4 * abs(v.get('volume') or 0), 0.01) or v.get('material') != w['material']:
        if v['name'].startswith('TU0') and dv <= 0.01 and 'U5C' not in v['name']: continue   # 쓸어 만든 관의 bbox 재는 차이(부피 같음, DP-4와 같은 처리)
        changed[k] = w
NEW = {'U5_WHEEL_F/P_M03_IDLER_SPACER': ('P_M03_IDLER_SPACER', 'U5_WHEEL_F', 'U5_WHEEL_F', ''),
       'U5_LIFT/CB6-16_M03_LIFT (U5_LIFT:1/CB6-16_M03_LIFT:3)': ('CB6-16_M03_LIFT (U5_LIFT:1/CB6-16_M03_LIFT:3)', 'U5_LIFT', 'U5_LIFT', 'CB6-16'),
       'U5_LIFT/CB6-16_M03_LIFT (U5_LIFT:1/CB6-16_M03_LIFT:4)': ('CB6-16_M03_LIFT (U5_LIFT:1/CB6-16_M03_LIFT:4)', 'U5_LIFT', 'U5_LIFT', 'CB6-16')}
for k, (n, unit, comp, spec) in NEW.items():
    b = M[n]
    changed[k] = dict(name=n, unit=unit, component=comp, bbox=bb6(b), volume=r3(b['volume_mm3']), mass=r3(b['mass_g']), material=b['material'], bolt=bool(spec), spec=spec)
known = {P[k]['name'] for k in P if k not in REMOVED} | {v['name'] for v in changed.values()}
unk = sorted(set(M) - known)
print('model bodies without a signature after patch', len(unk), unk[:8])
EXPECT = re.compile(r'P_M03_GCOV_SM$|P_M03_GCOV_RBRKT_SM$|BRSEAL_B(25_1|25_1B|25_2|25_2B|40_1|25_3)_HOLDER$|CB5-12_RX05_(B3|B4|BRKT)|CB5-20_RX05_TOP|NFPS-M5-1|P_M03_CAR_PLATE$|CB6-20_M03_CAR|CB6-20_M03_LIFT|CB6-16_M03_LIFT \(.*:(3|4)\)$|P_M03_CHAIN_ARM$|P_M08_TUBE_BRKT_ARM_[12]$|P_M08_TUBE_CLAMP_CAR$|CB5-16_M08_PX \(U5_CAR:1/CB5-16_M08_PX:(6|7)\)$|TU0604_M08P_U5C_[12]$|P_M03_IDLER_SHAFT$|P_M03_IDLER_SPACER$')
unexp = sorted(k for k, v in changed.items() if not EXPECT.search(v['name']))
print('changed', len(changed), 'removed', len(REMOVED), 'unexpected', unexp[:10])
for k in sorted(changed):
    o = P.get(k); v = changed[k]
    if not re.search(r':(\d+)\)$', v['name']) or v['name'].endswith(':2)'):
        print(' ', k[:70], (o['bbox'] if o else 'new'), '->', v['bbox'], (o['volume'] if o else ''), '->', v['volume'], v['mass'], v['material'])
# ---- 체결 목록
B = {b['name']: b for b in BOL}
bolts_changed = []; BREM = []
def fast(old, new, pos, parts, engage, tap, src, thread_body, ov, access, need=7.5, spec=None, extra=None):
    e = dict(B[old]) if old in B else {}
    for kk in [x for x in e if x.startswith('fasten_') or x.startswith('dp')]: e.pop(kk)
    b = M[new]
    e.update(name=new, spec=spec or new.split('_')[0], pos=pos, parts=parts, engage_mm=engage, tap=tap, bbox=bb6(b), temp_shape=False, material=b['material'], src=src)
    if old in B and new != old:
        e['component'] = B[old]['component'].replace(old.split(' (')[0], new.split(' (')[0]); e['old_spec'] = B[old]['spec']
    if extra: e.update(extra)
    e['dp5_2026-11-29'] = dict(old_name=old, old_pos=B[old]['pos'] if old in B else None, new_pos=pos, thread_body=thread_body, overlap_mm3=ov, engage_mm=engage, required_mm=need, ok=engage >= need, access=access, seat_ring='8/8')
    bolts_changed.append(e)
    if old in B and new != old: BREM.append(old)
acc = '머리 위 Ø머리 x 30 프로브 겹침 0(probe.json)'
SRC = 'DP-5 디테일링(v2.32.0)'
for b in BOL:
    n = b['name']; base = n.split(' (')[0]
    if base == 'CB4-12_RX05_B3':
        fast(n, n.replace(base, 'CB5-12_RX05_B3'), b['pos'], ['P_M03_GCOV_SM', 'STEP대기_BRSEAL_B40_1_HOLDER'], 10.0, 'M5 탭 깊이 10(홀더 10 관통, 임시 형상)', SRC + ' CB4-12 -> CB5-12(U-12)', 'STEP대기_BRSEAL_B40_1_HOLDER', 57.805, acc)
    elif base == 'CB4-12_RX05_B4':
        fast(n, n.replace(base, 'CB5-12_RX05_B4'), [b['pos'][0], 105.0, 259.0], ['P_M03_GCOV_RBRKT_SM', 'STEP대기_BRSEAL_B25_3_HOLDER'], 10.0, 'M5 탭 깊이 10(홀더 10 관통, 임시 형상)', SRC + ' CB4-12 -> CB5-12(U-12), 받침 t3 -> t2라 좌면 Z 258 -> 259', 'STEP대기_BRSEAL_B25_3_HOLDER', 57.805, acc)
    elif base == 'CB4-20_RX05_TOP':
        row1 = b['pos'][1] < 60; y = 38.25 if row1 else 95.75
        hold = [p for p in b['parts'] if 'HOLDER' in p][0]
        fast(n, n.replace(base, 'CB5-20_RX05_TOP'), [b['pos'][0], y, 478.0], [hold, 'P_M03_GCOV_SM', 'STEP대기_NFPS-M5-1_RX05'], 4.0, 'M5 클린칭 너트 NFPS-M5-1(STEP대기, 판 밑 압입, 구멍 Ø6.4), 홀더 Ø5.3 관통 10 + 윗판 2, 위에서 체결',
             SRC + ' CB4-20 -> CB5-20(U-12), 줄 Y %s -> %s' % (b['pos'][1], y), 'STEP대기_NFPS-M5-1_RX05', 23.122, acc, need=4.0)
    elif base == 'CB5-12_RX05_BRKT':
        fast(n, n, [b['pos'][0], 140.0, 248.0], b['parts'], 8.0, b['tap'], SRC + ' 받침 t3 -> t2라 좌면 Z 247 -> 248(끝이 보 안으로 2 나옴)', 'P_M07_BEAM', 46.244, acc)
    elif base == 'CB6-20_M03_CAR':
        fast(n, n, [b['pos'][0], 90.5, b['pos'][2]], b['parts'], 9.24, 'MGP 몸 M6 탭(구매품, 나사 구간 11.46)', SRC + ' 대차판 좌면 Ø11 깊이 1.5(U-11) — 물림 7.75 -> 9.24', 'MGPM25-40Z_M03_BODY', 85.785, acc, need=9.0)
    elif base == 'CB6-20_M03_LIFT' and b.get('unit') == 'U5_LIFT':
        i = 3 if abs(b['pos'][0] + 1959.0) < 0.1 else 4
        new = 'CB6-16_M03_LIFT (U5_LIFT:1/CB6-16_M03_LIFT:%d)' % i
        e = dict(b)
        for kk in [x for x in e if x.startswith('fasten_') or x.startswith('dp')]: e.pop(kk)
        e.update(name=new, spec='CB6-16', pos=[b['pos'][0], 46.0, 156.0], parts=['P_M03_LIFT_TOP', 'MGPM25-40Z_M03_ROD'], engage_mm=7.74, tap='MGP 끝판 M6 깊이 8.46', bbox=bb6(M[new]), material=M[new]['material'], old_spec='CB6-20',
                 src=SRC + ' CB6-20(머리 밑 6 떠 있음) -> CB6-16, 좌면 = 승강 윗판 밑면')
        e['dp5_2026-11-29'] = dict(old_name=n, old_pos=b['pos'], new_pos=e['pos'], thread_body='MGPM25-40Z_M03_ROD', overlap_mm3=71.856, engage_mm=7.74, required_mm=9.0, ok=False,
                                   note='구매품 탭 한계 8.46 — 같은 끝판의 CB6-16_M03_LIFT:1 · :2(7.75)와 같은 예외(E-14 요청)', seat_ring='8/8', access=acc + ' · 옆판 Ø12 구멍과 1.0')
        bolts_changed.append(e); BREM.append(n)
    elif base == 'CB5-16_M08_PX' and b.get('unit') == 'U5_CAR':
        i = int(re.search(r':(\d+)\)$', n).group(1)); p = list(b['pos'])
        if i in (6, 7): p[1] = 94.0
        fast(n, n, p, b['parts'], 3.0, 'M5 관통 탭(체인 팔 탭 귀 t3, M-04 판 직접 탭 t >= 2.4)', SRC + ' 체인 팔에 탭 귀를 내 나사 짝이 생김' + (' · 축 Y 92 -> 94' if i in (6, 7) else ' · 관 구멍을 Z 828 · 808로 옮겨 머리 위 빈 길이 30'),
             'P_M03_CHAIN_ARM', 17.342, acc + (' · 관까지 2.75' if i in (8, 9) else ''), need=2.4)
    elif base == 'CB5-12_M03_IDL':
        fast(n, n, b['pos'], ['P_M03_IDLER_WASHER_O', 'P_M03_IDLER_BRKT', 'P_M03_IDLER_SPACER', 'P_M03_IDLER_SHAFT'], 8.5, 'M5 탭(축 앞 끝, 밑구멍 깊이 12)', SRC + ' 축 한 덩어리(턱 Ø13) — 앞 볼트 하나로 조임', 'P_M03_IDLER_SHAFT', 49.135, acc)
    elif base == 'SFB5-12_M03_IDL':
        BREM.append(n)
n3b = [b for b in BOL if b['name'].startswith('CB6-20_M03_LIFT (U2_TABLE')]
if n3b and n3 and n3b[0]['name'] != n3[0]:
    e = dict(n3b[0]); e['name'] = n3[0]; bolts_changed.append(e); BREM.append(n3b[0]['name'])
print('bolts changed', len(bolts_changed), 'removed', len(BREM))
json.dump({'parts': changed}, open('changed_parts.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(bolts_changed, open('changed_bolts.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(dict(removed_parts=REMOVED, removed_bolts=BREM), open('removed.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
if '--write' in sys.argv:
    assert not diff and not unexp and not unk, (diff[:5], unexp[:5], unk[:5])
    for f in ('signatures', 'bolts'):
        if not os.path.exists(f + '_before_DP5.json'): shutil.copyfile(PRJ + '/out/%s.json' % f, f + '_before_DP5.json')
    sys.path.insert(0, ENG)
    import ledger
    rc = ledger.main(['sigpatch', '--project', PRJ, '--parts', os.path.abspath('changed_parts.json'), '--removed', ','.join(REMOVED), '--bolts', os.path.abspath('changed_bolts.json')])
    B2 = json.load(open(PRJ + '/out/bolts.json', encoding='utf-8'))
    newnames = {b['name'] for b in bolts_changed}
    left = [b['name'] for b in B2 if b['name'] in BREM and b['name'] not in newnames]
    if left:   # 없어진 볼트 이름이 체결 목록에 남았으면 뺀다(sigpatch는 바뀐 이름만 갈아 끼운다)
        B2 = [b for b in B2 if not (b['name'] in BREM and b['name'] not in newnames)]
        json.dump(B2, open(PRJ + '/out/bolts.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    S2 = json.load(open(PRJ + '/out/signatures.json', encoding='utf-8'))
    from collections import Counter
    dia = Counter(re.match(r'(?:STEP대기_)?([A-Z]+)(\d+)', b['spec']).group(2) if re.match(r'(?:STEP대기_)?([A-Z]+)(\d+)', b['spec']) else '?' for b in B2)
    print('rc', rc, 'sig parts', len(S2['parts']), 'doc', S2['doc'], S2.get('doc_hash'), 'bolts_stale', S2.get('bolts_stale'), 'bolts', len(B2), 'removed-left', len(left), 'by dia', dict(dia))
    print('U5_GCOV M4 bolts left', [b['name'] for b in B2 if b['spec'].startswith('CB4') and 'RX05' in b['name']])
