"""DP-6 넘기기 전 확인(E-22): 바뀐 · 새 바디 x 주변(bbox + 6 mm)의 틈 · 겹침. 정적(REST)과 J_U2_FLAP 0 · -22.5 · -45 · -67.5 · -90.
모델 전체에 돌리지 않는다(안내서 '간섭'). 결과 chk.json.
usage(작업 폴더 m0): python -X utf8 -B ../../../../gen_detail_dp6/chk.py <측정 tag> [static|flap|all]"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fx, q
tag = sys.argv[1]; what = sys.argv[2] if len(sys.argv) > 2 else 'all'
M = {b['name']: b for b in q.unwrap(fx.WD + '/r_%s.json' % tag)['data']['bodies']}
bb = lambda n: M[n]['bbox']['min'] + M[n]['bbox']['max']
CH = json.load(open(fx.WD + '/changed_now.json', encoding='utf-8'))
C = sorted(set(CH['new']) | set(CH['changed']))


def near_box(b, box, m=0.0):
    return all(b[i] - m <= box[i + 3] and box[i] - m <= b[i + 3] for i in range(3))


def neighbors(names, m=6.0, boxes=()):
    bl = [bb(n) for n in names] + [list(x) for x in boxes]
    return sorted(n for n in M if n not in names and any(near_box(bb(n), B, m) for B in bl))


GROUPS = {
    'hmi': [n for n in C if 'HMI' in n or 'P_M07_LBRKT_PX_PZ (U8' in n or n.startswith('CB5-16_M08_PY (') or 'CB5-16_M08_PX_DP2:9' in n or 'CB5-16_M08_PX_DP2:10' in n],
    'lc': [n for n in C if 'LC_BRKT' in n or 'CB5-16_M08_PY_DP2' in n or (n.startswith('CB5-16_M08_PX_DP2') and n.endswith((':5)', ':6)', ':7)', ':8)')))],
    'col': [n for n in C if 'LBRK_COL' in n or 'M07K' in n or 'LEVELER' in n],
    'flap': [n for n in C if 'RX12C1' in n or 'RXDC02' in n or 'DP6' in n or 'CB5-20_DP2' in n],
}
left = [n for n in C if not any(n in g for g in GROUPS.values())]
print('changed', len(C), {k: len(v) for k, v in GROUPS.items()}, 'ungrouped', left)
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
    json.dump(OUT, open(fx.WD + '/chk.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)


if what in ('static', 'all'):
    for k, g in GROUPS.items():
        nbs = neighbors(g)
        run_clr('static_' + k, g, sorted(set(nbs) | set(g)))
if what in ('flap', 'all'):
    # 플랩에 실려 움직이는 바뀐 바디
    mov = [n for n in GROUPS['flap'] if any(s in n for s in ('GS_LUG', 'GS_SPC', 'GS_SPACER_PO', 'GS_ARM_BLK', 'GS_PIN_P', 'CB5-45', 'MSTH5-45', 'BUMP_PAD'))]
    fix = [n for n in GROUPS['flap'] if n not in mov]
    sweep = [(1020, -1275, -135, 1190, -1205, 40), (380, -466, -775, 1115, -430, 5), (380, -1070, -775, 1115, -1034, 5)]
    cand = sorted(set(neighbors(mov, 6.0, sweep)) | set(fix))
    cand = [n for n in cand if 'BALL_D25' not in n]            # 플랩 볼(같이 움직임)과 고정 테이블 볼은 바뀐 바디의 길 밖(패드는 플랩 밑)
    fixnb = sorted(set(neighbors(fix)) | set(mov))
    print('moving', len(mov), 'candidates', len(cand), 'fixed changed', len(fix), 'their neighbours', len(fixnb))
    for ang in (-22.5, -45.0, -67.5, -90.0, 0.0):
        r = fx.drive('J_U2_FLAP', ang)
        print('drive', ang, json.dumps(r.get('data'), ensure_ascii=False)[:160])
        if ang != 0.0:
            run_clr('flap_%s_moving' % ang, mov, cand)
            run_clr('flap_%s_fixed' % ang, fix, fixnb)
    r = fx.ex('rest', 'motion.play', study='REST', step=0)
    print('rest', json.dumps(r.get('data'), ensure_ascii=False)[:120])
