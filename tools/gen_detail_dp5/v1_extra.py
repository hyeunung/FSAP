"""DP-5 검도 수정 1회차 보충: 체인 팔 +Z 길(덮개 윗판 통과) · -Y 4 뒤 +Z, 원복(checkpoint 1) · 대기 · 끝 상태 · joint.list. 세션 41087"""
import sys, os, json, re
import fx
fx.PORT = 41087
fx.WD = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/tools/out/detail/DP-5/v1'
os.chdir(fx.WD)
from fx import ex, tool, C, clr, run
OUT = {}
cm = []; names = []
for tag, tr in (('z98', [0, 0, 98]), ('z140', [0, 0, 140]), ('y4z98', [0, -4.5, 98]), ('y4z140', [0, -4.5, 140]), ('y4', [0, -4.5, 0]), ('y4z50', [0, -4.5, 50])):
    nm = 'PP_CHARM2_' + tag; names.append(nm)
    cm.append(C('solid.move', bodies=['P_M03_CHAIN_ARM'], translate=tr, copy=True, name=nm, body_names=[nm]))
run('pp_charm2', cm, rec=False, die=False)
hard = ['P_M03_GCOV_SM', 'P_M07_BEAM', 'P_M03_CAR_PLATE', 'P_M08_TUBE_CLAMP_CAR', 'STEP대기_BRSEAL_B25_1_HOLDER', 'STEP대기_BRSEAL_B25_2_HOLDER', 'P_M03_GCOV_RBRKT_SM']
ALL = json.load(open('names_now.json', encoding='utf-8'))
hard += [n for n in ALL if n.startswith(('CB5-20_RX05_TOP', 'STEP대기_NFPS-M5-1_RX05', 'CB5-16_M08_PY (U5_CAR'))]
OUT['charm2'] = clr('pp_h_CHARM2', names, hard, 0.3, 10)
print('restore', json.dumps(ex('rst', 'edit.restore_checkpoint', checkpoint=1)['data'], ensure_ascii=False)[:300])
r = ex('rest', 'motion.play', study='REST', step=0)['data']
print('rest moved', r.get('moved'), 'conflicts', r.get('conflicts'))
i = tool('insp_end', 'inspect_design', measure=False, sketches=False, timeline='summary', bodies='names', joints=False)['data']
fe = i['timeline']['features'] if isinstance(i['timeline'], dict) else i['timeline']
bn = [b if isinstance(b, str) else b.get('name') for b in i.get('bodies', [])]
OUT['end'] = dict(features=len(fe), bodies=len(bn), left=[b for b in bn if b.startswith(('PRB_', 'PP_', 'MIS_'))], errors=sum(1 for f in fe if f.get('error')), warnings=sum(1 for f in fe if f.get('warning')), dirty=i.get('dirty'), rest_moved=r.get('moved'))
print('end', OUT['end'])
j = ex('jl', 'joint.list')['data']
if isinstance(j, dict):
    OUT['joints'] = {k: (v if not isinstance(v, (list, dict)) else len(v)) for k, v in j.items()}
    print('joint.list', OUT['joints'], 'floating', j.get('floating'))
else: print('jl', str(j)[:300])
old = json.load(open('v1p.json', encoding='utf-8')); old.update(OUT)
json.dump(old, open('v1p.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
