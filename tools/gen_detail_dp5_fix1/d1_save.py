"""수정 1회차 저장: 갇힌 빈 공간 확인 -> 문서 설명 · 대기 자세 · 표시 끔 -> 전수 측정 -> save {path: 새 번호}(한 번, 저장 뒤 편집 없음) -> 임시 STEP
usage: python -X utf8 -B d1_save.py <새 .sc 절대 경로>"""
import json, sys, os, time, subprocess, f1
from f1 import C, ex, tool, fx
dst = sys.argv[1]
assert not os.path.exists(dst), 'already exists: ' + dst
MADE = ('P_M03_CHAIN_ARM', 'P_M03_CAR_PLATE', 'P_M08_TUBE_BRKT_ARM_1')
os.makedirs('pre', exist_ok=True)
for n in MADE:
    u = tool('exp_pre', 'export', path=fx.WD + '/pre/' + n + '.step', bodies=[n]); print('pre export', json.dumps(u['data'], ensure_ascii=False)[:120])
rc = subprocess.call([sys.executable, '-B', 'C:/Users/hyeun/OneDrive/Documents/workspace/MechDesign_Engine/engine/tools/stepinfo.py', 'voids', fx.WD + '/pre'])
print('voids rc', rc); assert rc == 0, 'trapped void'
DESC = ('DP-5 detailing fix1: P_M03_CHAIN_ARM t3 -> t5 (SUS304, width 40 kept; web Y 78-83, foot Z 420-425, top plate Z 845-850; chain end face Z 845, foot face Z 420 and bolt positions kept), '
        'tapped tab 1 X -1950..-1945 Y 83-110 Z 600-648 with M5 taps moved Y 94 -> 100, tab 2 Y 136-184, bend reliefs 5 x 10 with R1.5 corners; '
        'P_M08_TUBE_BRKT_ARM_1 flange Y 46-100 -> 46-106 and bolt holes Y 94 -> 100, CB5-16_M08_PX:6/:7 +6 Y; '
        'foot and chain end bracket bolts CB5-12_M03_3..6 -> CB5-16 (CB5-16_M03_ARM_3..6), P_M03_CAR_PLATE top edge M5 tap drill depth 12 -> 16; '
        'CB6-16_M03_LIFT x4 -> CB6-20 (CB6-20_M03_LIFT_TOP, decision DP5-EX1: MGPM25-40Z end plate through tap, engagement 8.48). Base: v2.32.0 DP-5 detailing')
shot = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/tools/out/detail/DP-5/dp5_fix1_iso.png'
try:
    fx.q.ask({'tool': 'screenshot', 'arguments': {'source': 'model', 'view': 'iso', 'width': 700, 'height': 500, 'path': shot}, 'save': fx.WD + '/r_shot.json'}, 470, fx.PORT)
    print('screenshot', os.path.exists(shot))
except Exception as e:
    print('screenshot fail', repr(e)[:200])
cmds = [C('component.activate', component='root'), C('document.metadata.set', key='description', value=DESC), C('motion.play', study='REST', step=0),
        C('browser.visibility', visible=False, folder='joints'), C('browser.visibility', visible=False, folder='sketches')]
r = fx.run('presave', cmds, verbose=True, rec=False)
print('presave ok', 'rest moved', r[2].get('moved'), 'conflicts', r[2].get('conflicts'))
jl = ex('jl_end', 'joint.list')['data']
print('joint.list floating', jl.get('floating'), 'conflicts', jl.get('conflicts'), 'rigid_groups', len(jl.get('rigid_groups', [])) if isinstance(jl.get('rigid_groups'), list) else jl.get('rigid_groups'), 'joints', len(jl.get('joints', [])))
assert not jl.get('floating') and not jl.get('conflicts')
t = time.time()
m = tool('meas_final', 'measure')['data']
print('measure all', len(m['bodies']), '%.1f s' % (time.time() - t), 'open bodies', [b['name'] for b in m['bodies'] if not b.get('closed')][:5])
i0 = tool('insp_pre', 'inspect_design', measure=False, sketches=False, timeline=False, bodies=False, joints=False)['data']
print('before save', {k: i0.get(k) for k in ('name', 'dirty', 'marker', 'path')})
t = time.time()
s = tool('save', 'save', path=dst)
print('save', json.dumps(s, ensure_ascii=False)[:400], '%.1f s' % (time.time() - t))
i1 = tool('insp_end', 'inspect_design', measure=False, sketches=False, timeline='summary', bodies='names', joints=False)['data']
tl = i1.get('timeline') or []
fe = tl.get('features') if isinstance(tl, dict) else tl
res = dict(dst=dst, save=s, before={k: i0.get(k) for k in ('name', 'dirty', 'marker', 'path')}, after={k: i1.get(k) for k in ('name', 'dirty', 'marker', 'path')},
           features=len(fe), errors=sum(1 for f in fe if f.get('error')), warnings=sum(1 for f in fe if f.get('warning')),
           suppressed=[f['name'] for f in fe if f.get('suppressed')], bodies=len(i1.get('bodies', [])), floating=jl.get('floating'))
print('after save', res['after'], 'features', res['features'], 'errors', res['errors'], 'warnings', res['warnings'], 'bodies', res['bodies'])
json.dump(res, open('save_result.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
SO = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/tools/out/detail/DP-5/stepout/'
for n in MADE:
    u = tool('exp_' + n[-6:], 'export', path=SO + n + '.step', bodies=[n])
    print('export', json.dumps(u['data'], ensure_ascii=False)[:160])
i2 = tool('insp_exp', 'inspect_design', measure=False, sketches=False, timeline=False, bodies=False, joints=False)['data']
print('after export', {k: i2.get(k) for k in ('name', 'dirty', 'path')})
