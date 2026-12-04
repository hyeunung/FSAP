"""진단: 지금 자세(J_U4_X 값)에서 블록 부피·탭 원통 자리·볼트 자리"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rg
from rg import ex, tool
j = ex('jl1', 'joint.list', occurrences=['U4_XCAR:1'], quiet=True, moving_only=True)['data']
print([(x.get('name'), x.get('values')) for x in j.get('joints', [])][:6])
m = rg.meas(['P_RX19_BLOCK_밀링', 'P_M08_TUBE_BRKT_U6'], 'meas_d')
print(m)
t = tool('topo_block2', 'body_topology', body='P_RX19_BLOCK_밀링')
for f in t['data']['faces']:
    c = f.get('cylinder')
    if c and abs(c['radius'] - 2.1) < 0.01: print('cyl r2.1', [round(v, 3) for v in c['origin']], c['axis'])
