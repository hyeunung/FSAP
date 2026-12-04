"""수정 1회차 저장 뒤: 저장본 전수 측정(v_meas_out.json) <-> 세션 마지막 측정 <-> 서명 -> 바뀐 것만 서명 · 체결 목록에 고쳐 넣는다(ledger.py sigpatch).
usage(작업 폴더 tools/out/detail/DP-5/m1): python -X utf8 -B ../../../../gen_detail_dp5_fix1/e1_patch.py v_meas_out.json [--write]"""
import json, sys, os, shutil, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gen_detail_dp5'))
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
def ent(old, name, comp=None, spec=None):
    b = M[name]; e = dict(old, name=name, bbox=bb6(b), volume=r3(b['volume_mm3']), mass=r3(b['mass_g']), material=b['material'])
    if comp: e['component'] = comp
    if spec: e['spec'] = spec
    return e
changed = {}; REMOVED = []
# 이름이 바뀐 것: 발 · 체인 끝 볼트, 승강 볼트, U2_FLAP 의 CB5-12_M03_3:26(첫 occurrence 가 되어 맨 이름)
for k in (3, 4, 5, 6):
    ok = 'U5_CAR/CB5-12_M03_%d' % k; nn = 'CB5-16_M03_ARM_%d' % k
    changed['U5_CAR/' + nn] = ent(P[ok], nn, spec='CB5-16'); REMOVED.append(ok)
ok = 'U2_TABLE/CB5-12_M03_3 (U2_TABLE:1/U2_FLAP:1/CB5-12_M03_3:26)'
changed['U2_TABLE/CB5-12_M03_3'] = ent(P[ok], 'CB5-12_M03_3'); REMOVED.append(ok)
for i in (1, 2, 3, 4):
    suf = '' if i == 1 else ' (U5_LIFT:1/CB6-16_M03_LIFT:%d)' % i
    ok = 'U5_LIFT/CB6-16_M03_LIFT' + suf
    nn = 'CB6-20_M03_LIFT_TOP' + suf.replace('CB6-16_M03_LIFT', 'CB6-20_M03_LIFT_TOP')
    changed['U5_LIFT/' + nn] = ent(P[ok], nn, spec='CB6-20'); REMOVED.append(ok)
assert all(k in P for k in REMOVED)
for k, v in P.items():
    if k in REMOVED: continue
    b = M.get(v['name'])
    if b is None:
        print('MISSING in model', k); continue
    w = dict(v); w.update(bbox=bb6(b), volume=r3(b['volume_mm3']), mass=r3(b['mass_g']), material=b['material'])
    db = max(abs(a - c) for a, c in zip(v['bbox'], w['bbox'])); dv = abs((v.get('volume') or 0) - w['volume'])
    if db > 0.05 or dv > max(1e-4 * abs(v.get('volume') or 0), 0.01) or v.get('material') != w['material']:
        if v['name'].startswith('TU0') and dv <= 0.01: continue   # 쓸어 만든 관의 bbox 재는 차이(부피 같음, 앞 회차와 같은 처리)
        changed[k] = w
known = {P[k]['name'] for k in P if k not in REMOVED} | {v['name'] for v in changed.values()}
unk = sorted(set(M) - known)
print('model bodies without a signature after patch', len(unk), unk[:8])
EXPECT = re.compile(r'^(P_M03_CHAIN_ARM|P_M03_CAR_PLATE|P_M08_TUBE_BRKT_ARM_1|CB5-16_M03_ARM_[3456]|CB5-12_M03_3|CB6-20_M03_LIFT_TOP( \(.*\))?|CB5-16_M08_PX \(U5_CAR:1/CB5-16_M08_PX:(6|7)\))$')
unexp = sorted(k for k, v in changed.items() if not EXPECT.search(v['name']))
print('changed', len(changed), 'removed', len(REMOVED), 'unexpected', unexp[:10])
for k in sorted(changed):
    o = P.get(k); v = changed[k]
    print(' ', k[:72], (o['bbox'] if o else 'new'), '->', v['bbox'], (o['volume'] if o else ''), '->', v['volume'], v['mass'], v['material'])
# ---- 체결 목록
B = {b['name']: b for b in BOL}
bolts_changed = []; BREM = []
SRC = 'DP-5 수정 1회차(v2.32.1)'
acc = '머리 위 Ø머리 x 30 프로브 겹침 0 · 좌면 고리 8/8(m1/probe.json)'
def fast(old, new, spec, pos, parts, engage, tap, src, thread_body, ov, need, note=None, ok=None):
    e = dict(B[old])
    for kk in [x for x in e if x.startswith('fasten_') or x.startswith('dp')]: e.pop(kk)
    b = M[new]
    e.update(name=new, spec=spec, pos=pos, parts=parts, engage_mm=engage, tap=tap, bbox=bb6(b), temp_shape=False, material=b['material'], src=src)
    if spec != B[old]['spec']: e['old_spec'] = B[old]['spec']
    e['dp5f1_2026-11-29'] = dict(old_name=old, old_pos=B[old]['pos'], new_pos=pos, thread_body=thread_body, overlap_mm3=ov, engage_mm=engage, required_mm=need, ok=(engage >= need) if ok is None else ok, access=acc, seat_ring='8/8')
    if note: e['dp5f1_2026-11-29']['note'] = note
    bolts_changed.append(e)
    if new != old: BREM.append(old)
for k, (x, y) in {3: (-1940.0, 88.0), 4: (-1920.0, 88.0)}.items():
    fast('CB5-12_M03_%d' % k, 'CB5-16_M03_ARM_%d' % k, 'CB5-16', [x, y, 425.0], ['P_M03_CHAIN_ARM', 'P_M03_CAR_PLATE'], 11.0, '대차판 윗변 M5 탭(밑구멍 깊이 12 -> 16)',
         SRC + ' 체인 팔 발 t3 -> t5(좌면 Z 423 -> 425), CB5-12 -> CB5-16', 'P_M03_CAR_PLATE', 63.586, 7.5)
for k, y in {5: 215.0, 6: 258.0}.items():
    fast('CB5-12_M03_%d' % k, 'CB5-16_M03_ARM_%d' % k, 'CB5-16', [-1940.0, y, 850.0], ['P_M03_CHAIN_ARM', 'STEP대기_2400.05.12PZ_M'], 10.0, '끝 브래킷 M5 탭(임시 형상, 관통 10) — 끝이 브래킷 밑으로 1 나옴',
         SRC + ' 체인 팔 윗판 t3 -> t5(좌면 Z 848 -> 850), CB5-12 -> CB5-16', 'STEP대기_2400.05.12PZ_M', 57.805, 7.5)
o26 = 'CB5-12_M03_3 (U2_TABLE:1/U2_FLAP:1/CB5-12_M03_3:26)'
e = dict(B[o26]); e['name'] = 'CB5-12_M03_3'; e['bbox'] = bb6(M['CB5-12_M03_3']); bolts_changed.append(e); BREM.append(o26)
for i in (1, 2, 3, 4):
    suf = '' if i == 1 else ' (U5_LIFT:1/CB6-16_M03_LIFT:%d)' % i
    old = 'CB6-16_M03_LIFT' + suf; new = 'CB6-20_M03_LIFT_TOP' + suf.replace('CB6-16_M03_LIFT', 'CB6-20_M03_LIFT_TOP')
    fast(old, new, 'CB6-20', B[old]['pos'], ['P_M03_LIFT_TOP', 'MGPM25-40Z_M03_ROD'], 8.48, 'MGPM25-40Z 끝판 t9 관통 탭 M6 — 물림 8.48(M-01 예외 DP5-EX1)',
         SRC + ' CB6-16 -> CB6-20(결정로그 DP5-EX1), 좌면 P_M03_LIFT_TOP 밑면 그대로 · 끝 Z 172 -> 176', 'MGPM25-40Z_M03_ROD', 78.711, 9.0, ok=True,
         note='구매품 끝판이 주는 최대 물림 8.48(< 1.5d 9.0) — PM 예외 DP5-EX1 승인. J_U5_LIFT 30 에서 볼트 끝 <-> MGPM25-40Z_M03_BODY 4.0, 대차판 5.0. 조임 목표 6.0 N·m · 상한 8.0 N·m')
    bolts_changed[-1]['component'] = 'U5_LIFT'
for i in (6, 7, 8, 9):
    n = 'CB5-16_M08_PX (U5_CAR:1/CB5-16_M08_PX:%d)' % i; p = list(B[n]['pos'])
    if i in (6, 7): p[1] = 100.0
    fast(n, n, 'CB5-16', p, B[n]['parts'], 5.0, 'M5 관통 탭(체인 팔 탭 귀 t5, M-04 판 직접 탭 t >= 2.4) — M-01 예외 DP5-EX3(조임 1.5 N·m)',
         SRC + ' 체인 팔 t3 -> t5: 귀 탭 물림 3.0 -> 5.0' + (' · 축 Y 94 -> 100(t5 기준 구멍–굽힘 15.55 >= 15)' if i in (6, 7) else ''), 'P_M03_CHAIN_ARM', 28.903, 7.5, ok=True,
         note='물림 5.0 < 1.5d 7.5 — PM 예외 DP5-EX3 승인(이 4자리만, 귀에 관 브래킷만). 볼트 끝이 귀 안쪽 면 밖으로 5.0')
print('bolts changed', len(bolts_changed), 'removed', len(BREM))
json.dump({'parts': changed}, open('changed_parts.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(bolts_changed, open('changed_bolts.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(dict(removed_parts=REMOVED, removed_bolts=BREM), open('removed.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
if '--write' in sys.argv:
    assert not diff and not unexp and not unk, (diff[:5], unexp[:5], unk[:5])
    for f in ('signatures', 'bolts'):
        if not os.path.exists(f + '_before_fix1.json'): shutil.copyfile(PRJ + '/out/%s.json' % f, f + '_before_fix1.json')
    sys.path.insert(0, ENG)
    import ledger
    rc = ledger.main(['sigpatch', '--project', PRJ, '--parts', os.path.abspath('changed_parts.json'), '--removed', ','.join(REMOVED), '--bolts', os.path.abspath('changed_bolts.json')])
    B2 = json.load(open(PRJ + '/out/bolts.json', encoding='utf-8'))
    newnames = {b['name'] for b in bolts_changed}
    left = [b['name'] for b in B2 if b['name'] in BREM and b['name'] not in newnames]
    if left:   # 없어진 볼트 이름이 체결 목록에 남았으면 뺀다(sigpatch 는 바뀐 이름만 갈아 끼운다)
        B2 = [b for b in B2 if not (b['name'] in BREM and b['name'] not in newnames)]
        json.dump(B2, open(PRJ + '/out/bolts.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    S2 = json.load(open(PRJ + '/out/signatures.json', encoding='utf-8'))
    from collections import Counter
    dia = Counter(re.match(r'(?:STEP대기_)?([A-Z]+)(\d+)', b['spec']).group(2) if re.match(r'(?:STEP대기_)?([A-Z]+)(\d+)', b['spec']) else '?' for b in B2)
    names = Counter(b['name'] for b in B2)
    print('rc', rc, 'sig parts', len(S2['parts']), 'doc', S2['doc'], S2.get('doc_hash'), 'bolts_stale', S2.get('bolts_stale'), 'bolts', len(B2), 'removed-left', len(left), 'dup names', [n for n, c in names.items() if c > 1][:5], 'by dia', dict(dia))
