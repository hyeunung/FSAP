"""DP-6 수정 1회차 저장: 문서 설명 · 대기 자세 · 표시 끔 -> 전수 측정 -> save {path: 새 번호}(한 번, 저장 뒤 편집 없음) -> 임시 STEP
usage: python -X utf8 -B tools/gen_detail_dp6_fix1/save1.py <새 .sc 절대 경로>"""
import json, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import f1
from f1 import fx, C
from fx import ex, tool
dst = sys.argv[1]
assert not os.path.exists(dst), 'already exists: ' + dst
DESC = ('DP-6 detailing fix1: HMI plate P_M08_HMI_PLATE_SM t4 R4 -> t5 R5 (panel face Y -465 and arm face X 1165 kept, flange 65 -> 70, flange bolts 4 x CB5-16 + HNTT8-5 moved to Y -429/-409 = first row 26 from the inner bend end, Z 420/460); '
        'HMI arm HFS8-4080-567 -> HFS8-4080-562 (-Y end Y -457 -> -452 = inner bend R5 end + 3, root end Y 110 kept) with end cap HFC8-4080-B on the -Y end (cap plate Y -455..-452, PM decision DP6-EX1); '
        'arm root: the 2 x P_M07_LBRKT_PX_PZ (:10/:11) replaced by one L bracket P_M08_HMI_LBRK_RT_SM (SUS304 t6 R6, height 80 Z 400-480, long leg 75 on the arm +X face with 4 holes Y 50/84 x Z 420/460 into both side slots, '
        'short leg 45 on the mount plate with 2 holes X 1231, Z 410/470; hole positions 26 from the outer corner so hole edge to bend line >= 2t + R); P_M08_HMI_MOUNT_ML taps moved X 1235 -> 1231, Z 420/460 -> 410/470; '
        'bump pads P_RX12C1_BUMP_PAD_A/B D10 t8 -> 10 x 16 t8 rectangle (strain 0.284/0.423 -> 0.186/0.279); dowel pins STEP-wait MSTH5-45 material S45C -> hardened steel (shape unchanged). '
        'P_RX12C2_LBRK_COL_U/_L kept as a mirror pair (PM decision DP6-EX2). Base: v2.33.1')
shot = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/tools/out/detail/DP-6/dp6_fix1_iso.png'
try:
    fx.q.ask({'tool': 'screenshot', 'arguments': {'source': 'model', 'view': 'iso', 'width': 700, 'height': 500, 'path': shot}, 'save': fx.WD + '/r_shot.json'}, 470, fx.PORT)
    print('screenshot', os.path.exists(shot))
except Exception as e:
    print('screenshot fail', repr(e)[:200])
cmds = [C('component.activate', component='root'), C('document.metadata.set', key='description', value=DESC), C('motion.play', study='REST', step=0),
        C('browser.visibility', visible=False, folder='joints'), C('browser.visibility', visible=False, folder='sketches')]
r = f1.run('presave', cmds, verbose=True, rec=False)
print('presave ok', 'rest moved', r[2].get('moved'), 'conflicts', r[2].get('conflicts'))
t = time.time()
m = tool('meas_final', 'measure')['data']
print('measure all', len(m['bodies']), '%.1f s' % (time.time() - t), 'open bodies', [b['name'] for b in m['bodies'] if not b.get('closed')][:5])
j = ex('joints_final', 'joint.list')['data']
print('floating', j.get('floating'), 'errors', j.get('errors'), 'conflicts', j.get('conflicts'), 'joints', len(j['joints']), 'rigid', sum(1 for x in j['joints'] if x.get('type') == 'rigid'))
i0 = tool('insp_pre', 'inspect_design', measure=False, sketches=False, timeline='summary', bodies=False, joints=False)['data']
fe = i0['timeline']['features'] if isinstance(i0['timeline'], dict) else i0['timeline']
err = [f['name'] for f in fe if f.get('error')]
print('before save', {k: i0.get(k) for k in ('name', 'dirty', 'marker', 'path')}, 'features', len(fe), 'errors', err, 'warnings', sum(1 for f in fe if f.get('warning')))
assert not err and not j.get('floating'), (err, j.get('floating'))
t = time.time()
s = tool('save', 'save', path=dst)
print('save', json.dumps(s, ensure_ascii=False)[:400], '%.1f s' % (time.time() - t))
i1 = tool('insp_end', 'inspect_design', measure=False, sketches=False, timeline='summary', bodies='names', joints=False)['data']
tl = i1.get('timeline') or []
fe = tl.get('features') if isinstance(tl, dict) else tl
res = dict(dst=dst, save=s, before={k: i0.get(k) for k in ('name', 'dirty', 'marker', 'path')}, after={k: i1.get(k) for k in ('name', 'dirty', 'marker', 'path')},
           features=len(fe), errors=sum(1 for f in fe if f.get('error')), warnings=sum(1 for f in fe if f.get('warning')),
           suppressed=[f['name'] for f in fe if f.get('suppressed')], bodies=len(i1.get('bodies', [])), floating=j.get('floating'), joints=len(j['joints']), rigid=sum(1 for x in j['joints'] if x.get('type') == 'rigid'))
print('after save', res['after'], 'features', res['features'], 'errors', res['errors'], 'warnings', res['warnings'], 'bodies', res['bodies'])
json.dump(res, open(fx.WD + '/save_result.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
SO = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/tools/out/detail/DP-6/stepout/'
EXP = ['P_M08_HMI_PLATE_SM', 'P_M08_HMI_MOUNT_ML', 'P_M08_HMI_LBRK_RT_SM', 'P_RX12C1_BUMP_PAD_A', 'P_RX12C1_BUMP_PAD_B']
ev = {}
for n in EXP:
    u = tool('exp', 'export', path=SO + n + '.step', bodies=[n])
    ev[n] = u['data'].get('bytes') if isinstance(u['data'], dict) else str(u['data'])[:120]
print('export', ev)
i2 = tool('insp_exp', 'inspect_design', measure=False, sketches=False, timeline=False, bodies=False, joints=False)['data']
print('after export', {k: i2.get(k) for k in ('name', 'dirty', 'path')})
