"""DP-6 볼트 검사(안내서 '볼트 검사' 3): 새로 넣거나 옮긴 볼트 머리 위 축 방향 프로브(지름 = 머리 지름 8.5, 길이 max(30, L + 5))를
이력 끝에 임시 바디로 만들어 주변과 겹침을 재고 지운다(저장 안 함). 결과 probe.json.
usage(작업 폴더 m0): python -X utf8 -B ../../../../gen_detail_dp6/probe.py <측정 tag>"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fx, q
from fx import C
tag = sys.argv[1]
M = {b['name']: b for b in q.unwrap(fx.WD + '/r_%s.json' % tag)['data']['bodies']}
P = []   # (이름, base, axis, 길이, 볼트 형번 · 자리, 자세)
for i, (y, z) in enumerate([(-446, 420), (-446, 460), (-416, 420), (-416, 460)]):
    P.append(('PRB_HMI_FL%d' % (i + 1), [1156, y, z], [-1, 0, 0], 30, 'CB5-16_M08_PX_HMI 플랜지', 'rest'))
for i, z in enumerate((420, 460)):
    P.append(('PRB_HMI_LB_NX%d' % (i + 1), [1216, 50, z], [1, 0, 0], 30, 'CB5-16_M08_PX_DP2:%d T형 L -> 팔 홈' % (9 + i), 'rest'))
    P.append(('PRB_HMI_LB_PY%d' % (i + 1), [1235, 99, z], [0, -1, 0], 30, 'CB5-16_M08_PY T형 L -> 받침판 탭', 'rest'))
P += [('PRB_COL_22', [1305, 93, -239], [0, 0, 1], 30, 'CB5-16_M07K_NZ:22', 'rest'), ('PRB_COL_30', [1305, 67, -239], [0, 0, 1], 30, 'CB5-16_M07K_NZ:30', 'rest'),
      ('PRB_COL_24', [1305, 93, -341], [0, 0, -1], 30, 'CB5-16_M07K_NZ:24', 'rest'), ('PRB_COL_31', [1305, 67, -341], [0, 0, -1], 30, 'CB5-16_M07K_NZ:31', 'rest'),
      ('PRB_COL_23', [1290, 109, -220], [0, -1, 0], 30, 'CB5-16_M07K_NZ:23', 'rest'), ('PRB_COL_25', [1290, 109, -360], [0, -1, 0], 30, 'CB5-16_M07K_NZ:25', 'rest')]
for i, z in enumerate((-310, -270, -72, -32)):
    P.append(('PRB_LC_PX%d' % (i + 1), [349, -1580, z], [-1, 0, 0], 30, 'CB5-16_M08_PX_DP2:%d' % (5 + i), 'rest'))
    P.append(('PRB_LC_PY%d' % (i + 1), [315, -1531, z], [0, -1, 0], 30, 'CB5-16_M08_PY_DP2', 'rest'))
for i, x in enumerate((1048, 1072)):
    P.append(('PRB_GS_B%d' % (i + 1), [x, -1265, -28], [0, -1, 0], 50, 'STEP대기_CB5-45_DP6', 'rest'))
P.append(('PRB_STOP_X', [1138, -1103, -46], [0, 1, 0], 30, 'CB5-20_DP2:11 조임 볼트', 'rest'))
P.append(('PRB_STOP_Z', [1128, -1120, -23.12], [0, 0, 1], 30, 'CB5-20_RX12C1_UPSTOP 멈춤 볼트(플랩 -90)', 'flap-90'))


def pbox(base, axis, h, r=4.25):
    lo = [min(base[i], base[i] + axis[i] * h) - (0 if axis[i] else r) for i in range(3)]
    hi = [max(base[i], base[i] + axis[i] * h) + (0 if axis[i] else r) for i in range(3)]
    return lo + hi


def hit(b, box):
    mn, mx = b['bbox']['min'], b['bbox']['max']
    return all(mn[i] <= box[i + 3] and box[i] <= mx[i] for i in range(3))


cmds = [C('solid.cylinder', radius=4.25, height=h, base=base, axis=axis, operation='new', name=n, body_name=n) for n, base, axis, h, _, _ in P]
r = fx.run('probe_mk', cmds, rec=False)
OUT = {}
for pose in ('rest', 'flap-90'):
    if pose == 'flap-90':
        fx.drive('J_U2_FLAP', -90.0)
    for n, base, axis, h, what, ps in P:
        if ps != pose:
            continue
        box = pbox(base, axis, h)
        nb = sorted(k for k, b in M.items() if hit(b, box))
        if pose == 'flap-90':      # 플랩에 실린 바디는 자리가 달라졌다: 고정 쪽 이웃만 bbox 로 고르고 플랩 쪽은 넓게
            nb = sorted(set(nb) | set(k for k in M if 'UPSTOP' in k or 'XP' in k and hit(M[k], [1000, -1200, -200, 1200, -1050, 100])))
        d = fx.ex('c_prb', 'inspect.clearance', bodies=[n], against=nb, clearance=0.5)['data'] if nb else {'overlaps': [], 'near': [], 'pairs_checked': 0, 'pairs_pruned': 0, 'unchecked': []}
        if not isinstance(d, dict):
            OUT[n] = dict(what=what, error=str(d)[:200]); print(n, 'ERR', str(d)[:200]); continue
        ov = [(p['b'] if p['a'] == n else p['a'], round(p.get('volume_mm3', 0), 2)) for p in d.get('overlaps', [])]
        OUT[n] = dict(what=what, pose=pose, base=base, axis=axis, length=h, neighbours=len(nb), overlaps=ov, near=[(p['b'] if p['a'] == n else p['a'], round(p['distance_mm'], 3)) for p in d.get('near', [])][:6], unchecked=d.get('unchecked'))
        print(n, what, 'nb', len(nb), 'OV', ov)
    if pose == 'flap-90':
        fx.ex('rest', 'motion.play', study='REST', step=0)
r = fx.run('probe_rm', [C('timeline.delete', features=[n for n, *_ in P])], verbose=True, rec=False)
print('deleted', len(r[0].get('deleted', [])), 'of', len(P))
json.dump(OUT, open(fx.WD + '/probe.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
