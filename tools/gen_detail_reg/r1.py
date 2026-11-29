"""REG 원복 2: edit.restore_checkpoint {checkpoint: 1} -> 처음 상태 확인"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rg
from rg import ex, tool
print('restore', json.dumps(ex('restore', 'edit.restore_checkpoint', checkpoint=1)['data'], ensure_ascii=False)[:300])
i = tool('insp_r1', 'inspect_design', measure=False, sketches=False, timeline='summary', bodies=False, joints=False)['data']
fe = i['timeline']['features'] if isinstance(i['timeline'], dict) else i['timeline']
print({k: i.get(k) for k in ('name', 'dirty', 'marker', 'undo')}, 'features', len(fe), 'REG', [f['name'] for f in fe if f['name'].startswith('REG_')], 'errors', [f['name'] for f in fe if f.get('error')], 'warn', sum(1 for f in fe if f.get('warning')))
m = rg.meas(['P_M08_TUBE_BRKT_U6', 'P_RX19_BLOCK_밀링', 'CB5-16_M08_PX (U4_WHEEL_N:1/CB5-16_M08_PX:4)'])
for k, v in m.items(): print(k, v['volume'], v['bbox'])
j = ex('jl1', 'joint.list', occurrences=['U4_XCAR:1'], quiet=True, moving_only=True)['data']
print([(x.get('name'), x.get('values')[0]['value']) for x in j.get('joints', [])][:6])
