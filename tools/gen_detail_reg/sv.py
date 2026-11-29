"""REG 저장: (pre) 임시 STEP 2개 내보내기 · 떠 있는 부품 · 타임라인 오류 확인 -> (save) 문서 설명 · 대기 자세 · 표시 끔 -> 전수 측정 -> save {path: 새 번호}(한 번, 저장 뒤 편집 없음)
usage: python -X utf8 -B tools/gen_detail_reg/sv.py pre
       python -X utf8 -B tools/gen_detail_reg/sv.py save <새 .sc 절대 경로>"""
import json, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rg
from rg import C, ex, tool
G = 'P_M08_TUBE_BRKT_U6'; BLK = 'P_RX19_BLOCK_밀링'
SO = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/tools/out/detail/REG/stepout/'
DESC = ('REG detailing: U6 tube support P_M08_TUBE_BRKT_U6 redrawn as a slide guide on the U4 X-carriage shelf top '
        '(PET-CF 3D print, L section X -226..-194, Y -6..38, Z 250..270, D7.0 hole along X at Y 32 / Z 262 around the fixed tube TU0604_M08P_U6, 2 x CB5-16 from above at X -218/-202, Y 20.5, seat Z 258); '
        'the old clamp on the block -X face (hole along Y at X -347) moved with J_U4_X across the fixed tube and overlapped it at J_U4_X 5..15 (501.7/805.8/805.7 mm3) - now the guide slides along the straight X run of the tube, gap 0.5 over J_U4_X 0..95; '
        'P_RX19_BLOCK: old bracket pad (X -330..-318, Y -16..16, Z 226..236) and its 2 M5 taps removed, 2 new M5 through taps in the shelf at (-218, 20.5) and (-202, 20.5); '
        'bolts CB5-16_M08_PX :4 :5 moved to the new seats (axis -Z). Tube path, joints and strokes unchanged. Base: v2.33.2')
st = sys.argv[1]
if st == 'pre':
    ev = {}
    for n in (G, BLK):
        u = tool('exp', 'export', path=SO + n + '.step', bodies=[n])
        ev[n] = u['data'].get('bytes') if isinstance(u['data'], dict) else str(u['data'])[:200]
    print('export', ev)
    j = ex('joints_pre', 'joint.list', quiet=True)['data']
    print('floating', j.get('floating'), 'errors', j.get('errors'), 'conflicts', j.get('conflicts'), 'joints', len(j['joints']), 'rigid', sum(1 for x in j['joints'] if x.get('type') == 'rigid'))
    i0 = tool('insp_pre', 'inspect_design', measure=False, sketches=False, timeline='summary', bodies='names', joints=False)['data']
    fe = i0['timeline']['features'] if isinstance(i0['timeline'], dict) else i0['timeline']
    print({k: i0.get(k) for k in ('name', 'dirty', 'marker')}, 'features', len(fe), 'errors', [f['name'] for f in fe if f.get('error')], 'warnings', sum(1 for f in fe if f.get('warning')),
          'suppressed', [f['name'] for f in fe if f.get('suppressed')], 'bodies', len(i0['bodies']))
    print('new warnings', [(f['name'], f.get('warning')) for f in fe if f['name'].startswith('REG_') and f.get('warning')])
if st == 'save':
    dst = sys.argv[2]
    assert not os.path.exists(dst), 'already exists: ' + dst
    shot = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/tools/out/detail/REG/reg_iso.png'
    cmds = [C('component.activate', component='root'), C('document.metadata.set', key='description', value=DESC), C('motion.play', study='REST', step=0),
            C('browser.visibility', visible=False, folder='joints'), C('browser.visibility', visible=False, folder='sketches')]
    r = rg.run('presave', cmds, verbose=True, rec=False)
    print('presave ok', 'rest moved', r[2].get('moved'), 'conflicts', r[2].get('conflicts'))
    try:
        rg.q.ask({'tool': 'screenshot', 'arguments': {'source': 'model', 'view': 'iso', 'width': 700, 'height': 500, 'path': shot}, 'save': rg.WD + '/r_shot.json'}, 470, rg.PORT)
        print('screenshot', os.path.exists(shot))
    except Exception as e:
        print('screenshot fail', repr(e)[:200])
    t = time.time()
    m = tool('meas_final', 'measure')['data']
    print('measure all', len(m['bodies']), '%.1f s' % (time.time() - t), 'open bodies', [b['name'] for b in m['bodies'] if not b.get('closed')][:5])
    j = ex('joints_final', 'joint.list', quiet=True)['data']
    print('floating', j.get('floating'), 'errors', j.get('errors'), 'conflicts', j.get('conflicts'), 'joints', len(j['joints']))
    i0 = tool('insp_presave', 'inspect_design', measure=False, sketches=False, timeline='summary', bodies=False, joints=False)['data']
    fe = i0['timeline']['features'] if isinstance(i0['timeline'], dict) else i0['timeline']
    err = [f['name'] for f in fe if f.get('error')]
    print('before save', {k: i0.get(k) for k in ('name', 'dirty', 'marker', 'path')}, 'features', len(fe), 'errors', err, 'warnings', sum(1 for f in fe if f.get('warning')))
    assert not err and not j.get('floating'), (err, j.get('floating'))
    t = time.time()
    s = tool('save', 'save', path=dst)
    print('save', json.dumps(s, ensure_ascii=False)[:400], '%.1f s' % (time.time() - t))
    i1 = tool('insp_end', 'inspect_design', measure=False, sketches=False, timeline='summary', bodies='names', joints=False)['data']
    fe = i1['timeline']['features'] if isinstance(i1['timeline'], dict) else i1['timeline']
    res = dict(dst=dst, save=s, before={k: i0.get(k) for k in ('name', 'dirty', 'marker', 'path')}, after={k: i1.get(k) for k in ('name', 'dirty', 'marker', 'path')},
               features=len(fe), errors=sum(1 for f in fe if f.get('error')), warnings=sum(1 for f in fe if f.get('warning')),
               suppressed=[f['name'] for f in fe if f.get('suppressed')], bodies=len(i1.get('bodies', [])), floating=j.get('floating'), joints=len(j['joints']), rigid=sum(1 for x in j['joints'] if x.get('type') == 'rigid'))
    print('after save', res['after'], 'features', res['features'], 'errors', res['errors'], 'warnings', res['warnings'], 'bodies', res['bodies'])
    json.dump(res, open(rg.WD + '/save_result.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
