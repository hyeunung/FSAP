"""DP-5 저장: 문서 설명 · 대기 자세 · 표시 끔 -> 전수 측정 -> save {path: 새 번호}(한 번, 저장 뒤 편집 없음) -> 임시 STEP
usage(작업 폴더 tools/out/detail/DP-5/m0): python -X utf8 -B ../../../../gen_detail_dp5/save.py <새 .sc 절대 경로>"""
import json, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fx
from fx import C, ex, tool
dst = sys.argv[1]
assert not os.path.exists(dst), 'already exists: ' + dst
DESC = ('DP-5 detailing: U5 groove cover P_M03_GCOV_SM (A5052 t2 R2) window lip height 28 -> 13 and lip Y 44-46 -> 47.25-49.25, window Y 46-90 -> 49.25-88.5, front wall bottom Z 290 -> 286, front holes D4.5 -> D5.5, clinch nut holes D5.4 -> D6.4 (rows Y 38.25 / 95.75); '
        'P_M03_GCOV_RBRKT_SM t3 R3 -> t2 R2 (top flange Y 99-116, Z 259-261); brush holder bolts M4 -> M5 (CB4-12 x18 -> CB5-12, CB4-20 x18 -> CB5-20, clinch nut M4 -> M5 x18 temp shape); '
        'P_M03_CAR_PLATE seat D11 x 1.5 at 4 MGPM bolts (CB6-20 engagement 7.75 -> 9.24); CB6-20_M03_LIFT x2 -> CB6-16 seated on P_M03_LIFT_TOP (engagement 7.74); '
        'P_M03_CHAIN_ARM two tapped tabs (M5 through taps x4) for tube bracket bolts CB5-16_M08_PX, bracket ARM_1 bolt holes Y 92 -> 94, bracket ARM_2 tube holes Z 824/812 -> 828/808, tubes TU0604_M08P_U5C_1/_2 rerouted inside the arm; '
        'idler shaft one piece with D13 flange at the beam end + spacer P_M03_IDLER_SPACER, P_M03_IDLER_WASHER_I and SFB5-12_M03_IDL removed; P_M08_TUBE_BRKT_ARM_1/_2 and P_M08_TUBE_CLAMP_CAR material A5052 -> PET-CF. '
        'Base: v2.31.3 DP-4 detailing fix1')
shot = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/tools/out/detail/DP-5/dp5_iso.png'
try:
    fx.q.ask({'tool': 'screenshot', 'arguments': {'source': 'model', 'view': 'iso', 'width': 700, 'height': 500, 'path': shot}, 'save': fx.WD + '/r_shot.json'}, 470, fx.PORT)
    print('screenshot', os.path.exists(shot))
except Exception as e:
    print('screenshot fail', repr(e)[:200])
cmds = [C('component.activate', component='root'), C('document.metadata.set', key='description', value=DESC), C('motion.play', study='REST', step=0),
        C('browser.visibility', visible=False, folder='joints'), C('browser.visibility', visible=False, folder='sketches')]
r = fx.run('presave', cmds, verbose=True, rec=False)
print('presave ok', 'rest moved', r[2].get('moved'), 'conflicts', r[2].get('conflicts'))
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
           suppressed=[f['name'] for f in fe if f.get('suppressed')], bodies=len(i1.get('bodies', [])))
print('after save', res['after'], 'features', res['features'], 'errors', res['errors'], 'warnings', res['warnings'], 'bodies', res['bodies'])
json.dump(res, open('save_result.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
SO = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/tools/out/detail/DP-5/stepout/'
for n in ('P_M03_GCOV_SM', 'P_M03_GCOV_RBRKT_SM', 'P_M03_CAR_PLATE', 'P_M03_CHAIN_ARM', 'P_M03_IDLER_SHAFT', 'P_M03_IDLER_SPACER', 'P_M08_TUBE_BRKT_ARM_1', 'P_M08_TUBE_BRKT_ARM_2'):
    u = tool('exp_' + n[-6:], 'export', path=SO + n + '.step', bodies=[n])
    print('export', json.dumps(u['data'], ensure_ascii=False)[:160])
i2 = tool('insp_exp', 'inspect_design', measure=False, sketches=False, timeline=False, bodies=False, joints=False)['data']
print('after export', {k: i2.get(k) for k in ('name', 'dirty', 'path')})
