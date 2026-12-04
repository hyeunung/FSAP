"""수정 1회차 1단계: 그리기 전에 늘어나는 살의 X 행정(J_U5_X 0~1380) 쓸림 상자를 프로브로 세워 고정 쪽 바디와 틈을 잰다. 재고 프로브는 지운다.
usage: python -X utf8 -B a1_sweep.py"""
import json, f1
from f1 import C, ex, run
S = json.load(open('C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/tools/out/signatures.json', encoding='utf-8'))['parts']
PR = {'F1SW_EAR1': [-1961, -565, 98, 110, 600, 648],      # 귀 1(Y 102 -> 110) · 팔 1 플랜지(100 -> 106) · 볼트 머리(-> 104.25)
      'F1SW_WEB': [-1950, -530, 78, 80, 425, 850],         # 웨브 바깥면 Y 80 -> 78
      'F1SW_TOP': [-1950, -530, 78, 275, 848, 855.5],      # 윗판 Z 848 -> 850, 볼트 머리 853 -> 855
      'F1SW_FOOT': [-1950, -530, 78, 92.25, 423, 430],     # 발 Z 423 -> 425, 볼트 머리 428 -> 430
      'F1SW_EAR2': [-1950, -525, 136, 184, 800, 845]}      # 귀 2 X -1947 -> -1945(쓸림은 X 방향이라 귀 전체 상자)
def hit(B, A, m=3.0):
    return all(B[2 * i] <= A[2 * i + 1] + m and B[2 * i + 1] >= A[2 * i] - m for i in range(3))
cmds = [C('component.activate', component='root')]
for n, A in PR.items():
    cmds.append(C('solid.box', corner=[A[0], A[2], A[4]], length=A[1] - A[0], width=A[3] - A[2], height=A[5] - A[4], operation='new', name=n, body_name=n))
run('sweep_mk', cmds, rec=False)
out = {}
for n, A in PR.items():
    ag = sorted({v['name'] for k, v in S.items() if hit(v['bbox'], A) and v['component'] != 'U5_CAR'})
    r = f1.clr('sw_' + n, [n], ag, c=3.0, show=12)
    out[n] = dict(box=A, against=ag, res=r)
json.dump(out, open('sweep.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
d = run('sweep_rm', [C('timeline.delete', features=list(PR))], rec=False, die=False)
if d is None:
    for n in PR: print('del', n, json.dumps(ex('swdel', 'timeline.delete', feature=n)['data'], ensure_ascii=False)[:200])
i = f1.tool('insp_sw', 'inspect_design', measure=False, sketches=False, timeline='summary', bodies='names', joints=False)['data']
tl = i.get('timeline'); fe = tl.get('features') if isinstance(tl, dict) else tl
print('after probes: features', len(fe), 'bodies', len(i.get('bodies', [])), 'left', [b for b in i.get('bodies', []) if str(b).startswith('F1SW')])
