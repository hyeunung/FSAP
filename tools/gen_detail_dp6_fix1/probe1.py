"""DP-6 수정 1회차 볼트 검사(안내서 '볼트 검사' 3) + 판금 전개 + 갇힌 빈 공간용 임시 STEP.
 probe  새로 넣거나 옮긴 볼트 12개 머리 위 축 방향 프로브(Ø8.5 x 30)를 이력 끝에 임시 바디로 만들어 주변과 겹침을 재고 지운다(저장 안 함). 결과 probe.json
 flat   판금 2품번 전개(sheet.flat_pattern): 구멍-굽힘선 · 구멍-판 끝 · 전개 크기. 결과 flat.json
 void   바뀐 가공품 임시 STEP -> m1/voidchk/ (stepinfo.py voids 는 따로 돌린다)
usage: python -X utf8 -B tools/gen_detail_dp6_fix1/probe1.py <probe|flat|void> [측정 tag]"""
import json, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import f1
from f1 import fx, C
import q
what = sys.argv[1]
MADE = ['P_M08_HMI_PLATE_SM', 'P_M08_HMI_MOUNT_ML', 'P_M08_HMI_LBRK_RT_SM', 'P_RX12C1_BUMP_PAD_A', 'P_RX12C1_BUMP_PAD_B']

if what == 'probe':
    tag = sys.argv[2]
    M = {b['name']: b for b in q.unwrap(fx.WD + '/r_%s.json' % tag)['data']['bodies']}
    P = []
    for i, (y, z) in enumerate([(-429, 420), (-429, 460), (-409, 420), (-409, 460)]):
        P.append(('PRB1_HMI_FL%d' % (i + 1), [1155, y, z], [-1, 0, 0], 30, 'CB5-16_M08_PX_HMI 플랜지 (Y %d, Z %d)' % (y, z)))
    for i, (y, z) in enumerate([(50, 420), (50, 460), (84, 420), (84, 460)]):
        P.append(('PRB1_HMI_RT_NX%d' % (i + 1), [1216, y, z], [1, 0, 0], 30, 'CB5-16_M08_PX_DP2 뿌리 L -> 팔 홈 (Y %d, Z %d)' % (y, z)))
    for i, z in enumerate((412, 468)):
        P.append(('PRB1_HMI_RT_PY%d' % (i + 1), [1231, 99, z], [0, -1, 0], 30, 'CB5-16_M08_PY 뿌리 L -> 받침판 탭 (X 1231, Z %d)' % z))

    def pbox(base, axis, h, r=4.25):
        lo = [min(base[i], base[i] + axis[i] * h) - (0 if axis[i] else r) for i in range(3)]
        hi = [max(base[i], base[i] + axis[i] * h) + (0 if axis[i] else r) for i in range(3)]
        return lo + hi

    def hit(b, box):
        mn, mx = b['bbox']['min'], b['bbox']['max']
        return all(mn[i] <= box[i + 3] and box[i] <= mx[i] for i in range(3))

    f1.run('probe_mk', [C('solid.cylinder', radius=4.25, height=h, base=base, axis=axis, operation='new', name=n, body_name=n) for n, base, axis, h, _ in P], rec=False)
    OUT = {}
    for n, base, axis, h, wt in P:
        nb = sorted(k for k, b in M.items() if hit(b, pbox(base, axis, h)))
        d = fx.ex('c_prb', 'inspect.clearance', bodies=[n], against=nb, clearance=0.5)['data'] if nb else {'overlaps': [], 'near': [], 'unchecked': []}
        if not isinstance(d, dict):
            OUT[n] = dict(what=wt, error=str(d)[:200]); print(n, 'ERR', str(d)[:200]); continue
        ov = [(p['b'] if p['a'] == n else p['a'], round(p.get('volume_mm3', 0), 2)) for p in d.get('overlaps', [])]
        OUT[n] = dict(what=wt, base=base, axis=axis, length=h, neighbours=len(nb), overlaps=ov, near=[(p['b'] if p['a'] == n else p['a'], round(p['distance_mm'], 3)) for p in d.get('near', [])][:6], unchecked=d.get('unchecked'))
        print(n, wt, 'nb', len(nb), 'OV', ov)
    r = f1.run('probe_rm', [C('timeline.delete', features=[n for n, *_ in P])], verbose=True, rec=False)
    print('deleted', len(r[0].get('deleted', [])), 'of', len(P))
    json.dump(OUT, open(fx.WD + '/probe.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)

if what == 'flat':
    OUT = {}
    for n in ('P_M08_HMI_PLATE_SM', 'P_M08_HMI_LBRK_RT_SM'):
        u = fx.ex('flat_' + n[-10:], 'sheet.flat_pattern', body=n)
        d = u['data']
        OUT[n] = d if isinstance(d, dict) else str(d)[:400]
        print(n, json.dumps(d, ensure_ascii=False)[:1500])
    json.dump(OUT, open(fx.WD + '/flat.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)

if what == 'void':
    os.makedirs(fx.WD + '/voidchk', exist_ok=True)
    for n in MADE:
        u = fx.tool('exp', 'export', path=fx.WD + '/voidchk/' + n + '.step', bodies=[n])
        print(n, json.dumps(u['data'], ensure_ascii=False)[:160])
