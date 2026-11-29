"""REG 1단계(읽기): 선반 위·관 가로 구간 둘레 바디, 블록 원통 면(탭 자리), 브래킷·볼트 위치"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rg
from rg import C, ex, tool
u = tool('near_shelf', 'measure', summary=True, within={'min': [-440, -50, 236], 'max': [-80, 64, 300]})
d = u['data']
for b in d['bodies']:
    bb = b['bbox']; print(b['name'][:70].ljust(70), [round(v, 1) for v in bb['min'] + bb['max']], round(b['volume_mm3'], 1))
t = tool('topo_block', 'body_topology', body='P_RX19_BLOCK_밀링')
td = t['data']
print('topo keys', list(td.keys()) if isinstance(td, dict) else str(td)[:300])
json.dump(td, open(rg.WD + '/topo_block.json', 'w', encoding='utf-8'), ensure_ascii=False)
