"""DP-6 저장: 문서 설명 · 대기 자세 · 표시 끔 -> 전수 측정 -> save {path: 새 번호}(한 번, 저장 뒤 편집 없음) -> 임시 STEP
usage(작업 폴더 tools/out/detail/DP-6/m0): python -X utf8 -B ../../../../gen_detail_dp6/save.py <새 .sc 절대 경로>"""
import json, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fx
from fx import C, ex, tool
dst = sys.argv[1]
assert not os.path.exists(dst), 'already exists: ' + dst
DESC = ('DP-6 detailing: HMI plate P_M08_HMI_PLATE_SM t2 -> t4 R4 (panel face Y -465 and arm face X 1165 kept, 4 flange bolts CB5-16 + HNTT8-5 at Y -446/-416, Z 420/460); '
        'HMI arm HFS8-4080-570 -> HFS8-4080-567 (-Y end Y -460 -> -457, tangent to inner bend R4, root end Y 110 kept); arm root: 2 x P_M07_LBRKT_PX_PZ on the +X slots (CB5-16 + HNTT8-5 at Y 50, CB5-16 into mount taps X 1235), '
        'P_M08_HMI_MOUNT_ML widened X 1160-1225 -> 1160-1255 with 2 M5 taps; P_M08_LC_BRKT_FR_SM_1/_2 t4 -> t6 R6 (outer size and hole positions kept); '
        'P_RX12C2_LBRK_COL_U/_L t4 -> t6 R6 (width 40, receiver leg 40 -> 65 with 2 round holes D5.5 at Y 93/67, column leg 40 -> 45 with 1 hole; mirror pair, same flat blank bent opposite ways; round holes instead of slots because the head seat on a 5.5 slot is 41 % of standard); '
        'levelers STEP-wait LEVELER_M8_M07 :13-:15 moved X +120 under the +X column; gas spring plate-side pin P_RX12C1_GS_PIN_P supported on both sides (outer lug P_RX12C1_GS_LUG_O t6 + spacer block P_RX12C1_GS_SPC_BLK 24 + ring P_RXDC02_GS_SPACER_PO, '
        '2 x CB5-45 through the stack (temp shape) + 2 dowel pins D5 x 45 (temp shape) into P_RX12C1_GS_ARM_BLK); bump pads t5 -> t8 with bracket ledge 3 thinner (closed height kept); '
        'upper stop block: stop screw CB6-20 -> CB5-20 (M5 tap depth 12), clamp slit width 1 + cross bolt CB5-20. Base: v2.32.1 DP-5 detailing fix1 (v2.33.0 = first save of this bundle with the slotted one-part bracket, superseded)')
shot = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/tools/out/detail/DP-6/dp6_iso.png'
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
           suppressed=[f['name'] for f in fe if f.get('suppressed')], bodies=len(i1.get('bodies', [])), floating=j.get('floating'), joints=len(j['joints']))
print('after save', res['after'], 'features', res['features'], 'errors', res['errors'], 'warnings', res['warnings'], 'bodies', res['bodies'])
json.dump(res, open('save_result.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
SO = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/tools/out/detail/DP-6/stepout/'
EXP = ['P_M08_HMI_PLATE_SM', 'P_M08_HMI_MOUNT_ML', 'P_M08_LC_BRKT_FR_SM_1', 'P_M08_LC_BRKT_FR_SM_2', 'P_RX12C2_LBRK_COL_U', 'P_RX12C2_LBRK_COL_L', 'P_RX12C1_GS_LUG_O', 'P_RX12C1_GS_SPC_BLK', 'P_RXDC02_GS_SPACER_PO',
       'P_RX12C1_GS_LUG', 'P_RX12C1_GS_ARM_BLK', 'P_RX12C1_GS_PIN_P', 'P_RX12C1_BUMP_BRKT_A', 'P_RX12C1_BUMP_BRKT_B', 'P_RX12C1_BUMP_PAD_A', 'P_RX12C1_BUMP_PAD_B', 'P_RX12C1_UPSTOP_BLK']
ev = {}
for n in EXP:
    u = tool('exp', 'export', path=SO + n + '.step', bodies=[n])
    ev[n] = u['data'].get('bytes') if isinstance(u['data'], dict) else str(u['data'])[:120]
print('export', ev)
i2 = tool('insp_exp', 'inspect_design', measure=False, sketches=False, timeline=False, bodies=False, joints=False)['data']
print('after export', {k: i2.get(k) for k in ('name', 'dirty', 'path')})
