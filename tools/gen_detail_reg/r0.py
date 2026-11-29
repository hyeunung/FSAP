"""REG 원복: 대기 자세 -> edit.restore_checkpoint -> 처음 상태 확인 -> 새 checkpoint. (첫 시도 폐기: 루트 피처가 조인트를 안 따라감)"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rg
from rg import ex, tool
print('rest', ex('rest', 'motion.play', study='REST', step=0)['data'].get('moved'))
print('restore', json.dumps(ex('restore', 'edit.restore_checkpoint')['data'], ensure_ascii=False)[:300])
i = tool('insp_r0', 'inspect_design', measure=False, sketches=False, timeline='summary', bodies=False, joints=False)['data']
fe = i['timeline']['features'] if isinstance(i['timeline'], dict) else i['timeline']
print({k: i.get(k) for k in ('name', 'dirty', 'marker', 'undo')}, 'features', len(fe), 'REG', [f['name'] for f in fe if f['name'].startswith('REG_')])
print(rg.meas(['P_M08_TUBE_BRKT_U6', 'P_RX19_BLOCK_밀링', 'CB5-16_M08_PX (U4_WHEEL_N:1/CB5-16_M08_PX:4)']))
print('checkpoint', ex('ckpt', 'edit.checkpoint')['data'])
for occ in ('U4_XCAR:1', 'U4_WHEEL_N:1', 'P_M08_TUBE_BRKT_U6:1'):
    x = ex('occ', 'occurrence.properties', occurrence=occ, descendants=False)['data']
    print(occ, json.dumps({k: x.get(k) for k in x if k not in ('bodies', 'total', 'children')}, ensure_ascii=False)[:400])
p = rg.WD + '/cmds_all.json'
if os.path.exists(p): os.replace(p, rg.WD + '/cmds_all_try1_discarded.json')
