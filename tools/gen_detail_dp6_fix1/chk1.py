"""DP-6 수정 1회차 넘기기 전 확인(E-22): 세션 전수 측정 <-> 서명 표로 바뀐 · 새 · 없어진 바디를 내고(changed_now.json),
바뀐 · 새 바디 x 주변(bbox + 6 mm)의 틈 · 겹침을 정적(REST)과 J_U2_FLAP -22.5 · -45 · -67.5 · -90 에서 잰다(패드만 플랩에 실려 있다). 결과 chk.json.
모델 전체에 돌리지 않는다(안내서 '간섭').
usage: python -X utf8 -B tools/gen_detail_dp6_fix1/chk1.py <tag | new:tag> [diff|static|flap|all]"""
import json, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import f1
from f1 import fx
import q
tag = sys.argv[1]; what = sys.argv[2] if len(sys.argv) > 2 else 'all'
if tag.startswith('new:'):
    tag = tag[4:]; t = time.time(); fx.tool(tag, 'measure'); print('measure all %.1f s' % (time.time() - t))
M = {b['name']: b for b in q.unwrap(fx.WD + '/r_%s.json' % tag)['data']['bodies']}
S = json.load(open('C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/tools/out/signatures.json', encoding='utf-8'))['parts']
SN = {v['name']: v for v in S.values()}
bb6 = lambda b: [round(b['bbox']['min'][0], 3), round(b['bbox']['max'][0], 3), round(b['bbox']['min'][1], 3), round(b['bbox']['max'][1], 3), round(b['bbox']['min'][2], 3), round(b['bbox']['max'][2], 3)]
new = sorted(set(M) - set(SN)); gone = sorted(set(SN) - set(M)); chg = []
for n, b in M.items():
    v = SN.get(n)
    if not v: continue
    db = max(abs(a - c) for a, c in zip(v['bbox'], bb6(b))); dv = abs((v.get('volume') or 0) - b['volume_mm3'])
    if db > 0.05 or dv > max(1e-4 * abs(v.get('volume') or 0), 0.01) or v.get('material') != b.get('material'):
        if n.startswith('TU0') and dv <= 0.01: continue
        chg.append(n)
out = dict(new={n: dict(bbox=bb6(M[n]), volume=round(M[n]['volume_mm3'], 3), material=M[n].get('material'), mass=M[n].get('mass_g'), closed=M[n].get('closed')) for n in new}, gone=gone,
           changed={n: dict(old=SN[n]['bbox'], bbox=bb6(M[n]), old_volume=SN[n]['volume'], volume=round(M[n]['volume_mm3'], 3), old_material=SN[n].get('material'), material=M[n].get('material'), mass=M[n].get('mass_g'), closed=M[n].get('closed')) for n in sorted(chg)})
json.dump(out, open(fx.WD + '/changed_now.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('bodies', len(M), 'sig', len(SN), 'new', len(new), 'gone', len(gone), 'changed', len(chg), 'open', [n for n, b in M.items() if not b.get('closed')][:5])
for n in new: print(' +', n[:78], out['new'][n]['bbox'], out['new'][n]['volume'], out['new'][n]['material'])
for n in gone: print(' -', n[:78])
for n in sorted(chg): print(' ~', n[:70], out['changed'][n]['old'], '->', out['changed'][n]['bbox'], out['changed'][n]['old_volume'], '->', out['changed'][n]['volume'], out['changed'][n]['material'])
if what == 'diff':
    sys.exit(0)
bb = lambda n: M[n]['bbox']['min'] + M[n]['bbox']['max']
Cn = sorted(set(new) | set(chg))


def near_box(b, box, m=0.0):
    return all(b[i] - m <= box[i + 3] and box[i] - m <= b[i + 3] for i in range(3))


def neighbors(names, m=6.0, boxes=()):
    bl = [bb(n) for n in names] + [list(x) for x in boxes]
    return sorted(n for n in M if n not in names and any(near_box(bb(n), B, m) for B in bl))


GROUPS = {'hmi': [n for n in Cn if bb(n)[0] > 1100 and bb(n)[5] > 300], 'flap': [n for n in Cn if 'BUMP_PAD' in n or 'MSTH5' in n]}
left = [n for n in Cn if not any(n in g for g in GROUPS.values())]
print('changed', len(Cn), {k: len(v) for k, v in GROUPS.items()}, 'ungrouped', left)
OUT = json.load(open(fx.WD + '/chk.json', encoding='utf-8')) if os.path.exists(fx.WD + '/chk.json') else {}


def run_clr(key, bodies, against, c=1.0):
    d = fx.ex('c_' + key, 'inspect.clearance', bodies=bodies, against=against, clearance=c)['data']
    if not isinstance(d, dict):
        print(key, 'ERR', str(d)[:300]); OUT[key] = dict(error=str(d)[:300]); return
    ov = [(p['a'], p['b'], round(p.get('volume_mm3', 0), 3)) for p in d.get('overlaps', [])]
    nr = sorted([(round(p['distance_mm'], 3), p['a'], p['b']) for p in d.get('near', [])])
    OUT[key] = dict(bodies=len(bodies), against=len(against), measured=d['pairs_checked'] + d['pairs_pruned'] > 0, pairs_checked=d['pairs_checked'], pairs_pruned=d['pairs_pruned'], truncated=d['truncated'],
                    unchecked=d['unchecked'], overlaps=ov, near=nr)
    print(key, 'bodies', len(bodies), 'against', len(against), 'checked', d['pairs_checked'], 'pruned', d['pairs_pruned'], 'trunc', d['truncated'], 'unchecked', len(d['unchecked']), 'overlaps', len(ov), 'near', len(nr))
    for a, b, v in ov: print('   OV', a[:60], '|', b[:60], v)
    for dist, a, b in nr:
        if dist > 1e-6: print('   near', dist, a[:55], '|', b[:55])
    json.dump(OUT, open(fx.WD + '/chk.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)


if what in ('static', 'all'):
    for k, g in GROUPS.items():
        if g:
            nbs = neighbors(g)
            run_clr('static_' + k, g, sorted(set(nbs) | set(g)))
if what in ('flap', 'all'):
    mov = [n for n in GROUPS['flap'] if 'BUMP_PAD' in n]
    sweep = [(380, -466, -775, 1115, -430, 5), (380, -1070, -775, 1115, -1034, 5)]
    cand = [n for n in neighbors(mov, 6.0, sweep) if 'BALL_D25' not in n]
    print('moving', len(mov), 'candidates', len(cand))
    for ang in (-22.5, -45.0, -67.5, -90.0):
        r = fx.drive('J_U2_FLAP', ang)
        print('drive', ang, json.dumps(r.get('data'), ensure_ascii=False)[:160])
        run_clr('flap_%s_pads' % ang, mov, cand)
    r = fx.ex('rest', 'motion.play', study='REST', step=0)
    print('rest', json.dumps(r.get('data'), ensure_ascii=False)[:120])
