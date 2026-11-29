"""DP-6 저장 뒤: 저장본 전수 측정(v_meas_out.json) <-> 세션 마지막 측정(r_meas_final.json) <-> 서명 -> 바뀐 것만 서명 · 체결 목록에 고쳐 넣는다(ledger.py sigpatch).
usage(작업 폴더 tools/out/detail/DP-6/m0): python -X utf8 -B ../../../../gen_detail_dp6/patch.py v_meas_out.json [--write]"""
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
BYNAME = {v['name']: (k, v) for k, v in P.items()}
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
        if v['name'].startswith('TU0') and dv <= 0.01: continue   # 쓸어 만든 관의 bbox 재는 차이(부피 같음, DP-4 · DP-5와 같은 처리)
        changed[k] = w
NEWBASE = {   # 새 이름: (유닛, 컴포넌트, 볼트 여부, 형번)
    'CB5-16_M08_PX_HMI': ('U8_PNEU', 'CB5-16_M08_PX_HMI', True, 'CB5-16'), 'CB5-20_RX12C1_UPSTOP': ('U2_TABLE', 'U2_FLAP_MOUNT', True, 'CB5-20'),
    'HFS8-4080-567_M08_HMI': ('U8_PNEU', 'HFS8-4080-567_M08_HMI', False, ''), 'P_RX12C1_GS_LUG_O': ('U2_TABLE', 'U2_FLAP', False, ''), 'P_RX12C1_GS_SPC_BLK': ('U2_TABLE', 'U2_FLAP', False, ''),
    'P_RXDC02_GS_SPACER_PO': ('U2_TABLE', 'U2_FLAP', False, ''), 'STEP대기_CB5-45_DP6': ('U2_TABLE', 'STEP대기_CB5-45_DP6', True, 'CB5-45'), 'STEP대기_MSTH5-45_DP6': ('U2_TABLE', 'STEP대기_MSTH5-45_DP6', False, '')}
known = {v['name'] for v in P.values()}
for n in sorted(set(M) - known):
    base = n.split(' (')[0]
    mm = re.search(r'\((U\d_[A-Z0-9_]+):1/(?:(U\d_[A-Z0-9_]+):1/)?', n)
    if base in NEWBASE:
        unit, comp, bolt, spec = NEWBASE[base]
    else:
        sib = [v for v in P.values() if v['name'].split(' (')[0] == base]
        assert sib, n
        unit = mm.group(1) if mm else sib[0]['unit']
        comp = (mm.group(2) or mm.group(1)) if mm else sib[0]['component']
        bolt, spec = sib[0]['bolt'], sib[0]['spec']
        if unit == 'U2_TABLE' and not (mm and mm.group(2)): comp = sib[0]['component']
    changed[unit + '/' + n] = sig(n, unit, comp, bolt, spec)
print('changed + new', len(changed), 'removed', len(REMOVED))
for k in REMOVED: print('  -', k[:90])
for k in sorted(changed):
    o = P.get(k); v = changed[k]
    print('  ' + ('~' if o else '+'), k[:74], v['unit'], v['component'][:22], v['spec'], v['bbox'], v['volume'], v['material'])
# ---- 체결 목록
B = {b['name']: b for b in BOL}
SRC = 'DP-6 디테일링(v2.33.1)'
ACC = '머리 위 Ø8.5 x 30 프로브 겹침 0(probe.json)'
bolts_changed = []; BREM = []
def fast(name, spec, pos, axis, unit, comp, parts, engage, tap, src, old=None, extra=None):
    e = dict(B[old]) if old and old in B else {}
    for kk in [x for x in e if x.startswith('fasten_') or x.startswith('dp')]: e.pop(kk)
    b = M[name]
    e.update(name=name, spec=spec, pos=pos, axis=axis, unit=unit, component=comp, parts=parts, engage_mm=engage, tap=tap, bbox=bb6(b), temp_shape=name.startswith('STEP대기_'), material=b['material'], src=src)
    if old and old in B and B[old]['spec'] != spec: e['old_spec'] = B[old]['spec']
    e['dp6_2026-11-29'] = dict(old_name=old, old_pos=B[old]['pos'] if old and old in B else None, new_pos=pos, engage_mm=engage, required_mm=7.5, ok=engage >= 7.5, access=ACC, seat_ring='8/8')
    if extra: e['dp6_2026-11-29'].update(extra)
    bolts_changed.append(e)
    if old and old in B and old != name: BREM.append(old)
occ = lambda base, par, i: base if i == 1 else '%s (%s/%s:%d)' % (base, par, base, i)
# HMI 플랜지 4
for i, (y, z) in enumerate([(-446, 420), (-446, 460), (-416, 420), (-416, 460)], 1):
    old = occ('CB5-12_M08_PX_HMI', 'U8_PNEU:1', i) if i <= 2 else None
    fast(occ('CB5-16_M08_PX_HMI', 'U8_PNEU:1', i), 'CB5-16', [1161.0, y, z], [1, 0, 0], 'U8_PNEU', 'CB5-16_M08_PX_HMI', ['P_M08_HMI_PLATE_SM', 'HFS8-4080-567_M08_HMI', 'HNTT8-5_M08_NX_PY_HMI'], 9.0,
         'T너트(HNTT8-5, 팔 −X 면 홈) — 너트 두께 9 전부, 볼트 끝 ↔ 홈 바닥 0.5', SRC + ' 판 t2 -> t4, CB5-12 -> CB5-16(CB5-12 는 물림 5.9), 두 줄 4개(Y −446 · −416)', old)
# 팔 뿌리 T형 L
for i, z in ((9, 420), (10, 460)):
    fast('CB5-16_M08_PX_DP2 (U8_PNEU:1/CB5-16_M08_PX_DP2:%d)' % i, 'CB5-16', [1211.0, 50.0, z], [-1, 0, 0], 'U8_PNEU', 'CB5-12_M08_PX', ['P_M07_LBRKT_PX_PZ', 'HFS8-4080-567_M08_HMI', 'HNTT8-5_M08_NX_PY_HMI'], 8.06,
         'T너트(HNTT8-5, 팔 +X 면 홈 Z %d)' % z, SRC + ' 새로: 팔 뿌리 T형 L -> 팔')
for i, z in ((3, 420), (46, 460)):
    fast('CB5-16_M08_PY (U8_PNEU:1/CB5-16_M08_PY:%d)' % i, 'CB5-16', [1235.0, 104.0, z], [0, 1, 0], 'U8_PNEU', 'CB5-16_M08_PY', ['P_M07_LBRKT_PX_PZ', 'P_M08_HMI_MOUNT_ML'], 10.0,
         'M5 탭 관통 10(받침판 t10, 밑구멍 Ø4.2)', SRC + ' 새로: 팔 뿌리 T형 L -> 받침판 탭')
# R2 받이 L
for i, y, z, ax, part, prof, new in ((22, 93.0, -244.0, [0, 0, -1], 'P_RX12C2_LBRK_COL_U', 'HFS8-4080-140_RX12C2', False), (30, 67.0, -244.0, [0, 0, -1], 'P_RX12C2_LBRK_COL_U', 'HFS8-4080-140_RX12C2', True),
                                     (24, 93.0, -336.0, [0, 0, 1], 'P_RX12C2_LBRK_COL_L', 'HFS8-4080-140_RX12C2', False), (31, 67.0, -336.0, [0, 0, 1], 'P_RX12C2_LBRK_COL_L', 'HFS8-4080-140_RX12C2', True)):
    n = 'CB5-16_M07K_NZ (U1_FRAME:1/CB5-16_M07K_NZ:%d)' % i
    fast(n, 'CB5-16', [1305.0, y, z], ax, 'U1_FRAME', 'U1_FRAME', [part, prof, 'HNTT8-5_M07K_PZ_PY'], 8.06, 'T너트(HNTT8-5, 받이 홈 X 1305)', SRC + (' 새로: 받이 쪽 다리 둘째 볼트' if new else ' L t4 -> t6 · 받이 다리 65, 자리 Y 100 -> 93'), None if new else n)
for i, z, part in ((23, -220.0, 'P_RX12C2_LBRK_COL_U'), (25, -360.0, 'P_RX12C2_LBRK_COL_L')):
    n = 'CB5-16_M07K_NZ (U1_FRAME:1/CB5-16_M07K_NZ:%d)' % i
    fast(n, 'CB5-16', [1290.0, 114.0, z], [0, 1, 0], 'U1_FRAME', 'U1_FRAME', [part, 'HFS8-80160-1090_M07', 'HNTT8-5_M07K_PZ_PY'], 8.06, 'T너트(HNTT8-5, 기둥 홈 X 1290)', SRC + ' L t4 -> t6 · 기둥 다리 45, 자리 Z %+d' % (10 if i == 23 else -10), n)
# 라이트 커튼 받침(머리 2 물러남)
for b in BOL:
    n = b['name']; base = n.split(' (')[0]
    if base == 'CB5-16_M08_PY_DP2' or (base == 'CB5-16_M08_PX_DP2' and re.search(r':(5|6|7|8)\)$', n)):
        p = list(b['pos']); a = b['axis']
        k = 0 if base.endswith('PX_DP2') else 1
        p[k] = p[k] - 2
        fast(n, 'CB5-16', p, a, b['unit'], b['component'], b['parts'], 8.06, b['tap'], SRC + ' 받침 t4 -> t6(안쪽으로 두껍게) — 머리 2 물러남, 물림 10.06 -> 8.06', n)
# 가스 스프링 받이
for i, x in ((1, 1048.0), (2, 1072.0)):
    fast(occ('STEP대기_CB5-45_DP6', 'U2_TABLE:1/U2_FLAP:1', i), 'CB5-45', [x, -1260.0, -28.0], [0, 1, 0], 'U2_TABLE', 'STEP대기_CB5-45_DP6',
         ['P_RX12C1_GS_LUG_O', 'P_RX12C1_GS_SPC_BLK', 'P_RX12C1_GS_LUG', 'P_RX12C1_GS_ARM_BLK'], 9.0, 'M5 탭(팔 블록 −Y 면, 깊이 12)', SRC + ' 새로: 바깥 귀판 t6 + 사이 블록 24 + 안 귀판 t6 을 한 번에 조임(옛 CB5-16_DP2:%d 자리)' % (25 + i),
         'CB5-16_DP2 (U2_TABLE:1/U2_FLAP:1/CB5-16_DP2:%d)' % (25 + i))
# 윗 멈춤
fast('CB5-20_RX12C1_UPSTOP', 'CB5-20', [1128.0, -1120.0, -28.12], [0, 0, -1], 'U2_TABLE', 'U2_FLAP_MOUNT', ['P_RX12C1_UPSTOP_BLK'], 8.12, 'M5 탭 깊이 12(블록 윗면 Z −40) — 높이 조절 멈춤 볼트, 머리 밑 뜸 11.88',
     SRC + ' CB6-20 -> CB5-20(U-12), 조임 슬릿 + 가로 볼트로 잠금', 'CB6-20_M03_LIFT', extra=dict(seat_ring='멈춤 볼트(좌면 없음)', access='플랩 −90°에서 ' + ACC, stop_gap_mm=0.12))
fast('CB5-20_DP2 (U2_TABLE:1/U2_FLAP_MOUNT:1/CB5-20_DP2:11)', 'CB5-20', [1138.0, -1108.0, -46.0], [0, -1, 0], 'U2_TABLE', 'U2_FLAP_MOUNT', ['P_RX12C1_UPSTOP_BLK'], 7.5, 'M5 탭(슬릿 건너 쪽, Y −1120.5 ~ −1131)',
     SRC + ' 새로: 멈춤 볼트 잠금 — 조임 슬릿(폭 1) 가로 볼트')
miss = [e['name'] for e in bolts_changed if e['name'] not in M]
print('bolts changed', len(bolts_changed), 'removed', len(BREM), BREM, 'names missing in model', miss)
json.dump({'parts': changed}, open('changed_parts.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(bolts_changed, open('changed_bolts.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(dict(removed_parts=REMOVED, removed_bolts=BREM), open('removed.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
if '--write' in sys.argv:
    assert not diff and not miss, (diff[:5], miss[:5])
    for f in ('signatures', 'bolts'):
        if not os.path.exists(f + '_before_DP6.json'): shutil.copyfile(PRJ + '/out/%s.json' % f, f + '_before_DP6.json')
    sys.path.insert(0, ENG)
    import ledger
    rc = ledger.main(['sigpatch', '--project', PRJ, '--parts', os.path.abspath('changed_parts.json'), '--removed', ','.join(REMOVED), '--bolts', os.path.abspath('changed_bolts.json')])
    B2 = json.load(open(PRJ + '/out/bolts.json', encoding='utf-8'))
    newnames = {b['name'] for b in bolts_changed}
    left = [b['name'] for b in B2 if b['name'] in BREM and b['name'] not in newnames]
    if left:
        B2 = [b for b in B2 if not (b['name'] in BREM and b['name'] not in newnames)]
        json.dump(B2, open(PRJ + '/out/bolts.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    S2 = json.load(open(PRJ + '/out/signatures.json', encoding='utf-8'))
    from collections import Counter
    dia = Counter((re.match(r'(?:STEP대기_)?([A-Z]+)(\d+)', b['spec']) or [0, 0, '?'])[2] for b in B2)
    nb = sum(1 for v in S2['parts'].values() if v.get('bolt'))
    print('rc', rc, 'sig parts', len(S2['parts']), 'model bodies', len(M), 'doc', S2['doc'], S2.get('doc_hash'), 'bolts_stale', S2.get('bolts_stale'), 'bolts', len(B2), 'sig bolt parts', nb, 'removed-left', len(left), 'by dia', dict(dia))
    print('names in model without signature', sorted(set(M) - {v['name'] for v in S2['parts'].values()})[:5], 'signature without body', sorted({v['name'] for v in S2['parts'].values()} - set(M))[:5])
    print('M6 in U2_FLAP_MOUNT', [b['name'] for b in B2 if b['spec'].startswith('CB6') and b.get('component') == 'U2_FLAP_MOUNT'])
