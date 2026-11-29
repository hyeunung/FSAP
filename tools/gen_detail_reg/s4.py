"""REG 4단계(읽기): 볼트·브래킷 occurrence, 리지드 묶음, L_5·L_6 이 잡는 관, 옛 브래킷 구멍"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rg
from rg import C, ex, tool
o = json.load(open(rg.WD + '/r_doc_open.json', encoding='utf-8'))
d = json.loads(o['result']['content'][0]['text'])
names = [b if isinstance(b, str) else b.get('name') for b in d['bodies']]
tubes = [n for n in names if n.startswith('TU0604')]
print('tubes', len(tubes))
for occ in ('CB5-16_M08_PX:4', 'CB5-16_M08_PX:5', 'P_M08_TUBE_BRKT_U6:1'):
    u = ex('occ', 'occurrence.properties', occurrence=occ)
    x = u['data']
    if isinstance(x, dict):
        print(occ, {k: x.get(k) for k in ('name', 'path', 'transform', 'grounded')}, [round(v, 3) for v in x['total']['bbox']['min'] + x['total']['bbox']['max']])
    else: print(occ, str(x)[:300])
j = ex('jl', 'joint.list', occurrences=['CB5-16_M08_PX:4', 'CB5-16_M08_PX:5', 'P_M08_TUBE_BRKT_U6:1'], quiet=True)
jd = j['data']
print('joints', json.dumps(jd.get('joints'), ensure_ascii=False)[:1500])
print('floating', jd.get('floating'), 'conflicts', jd.get('conflicts'))
c = ex('cl_L', 'inspect.clearance', bodies=['P_M08_TUBE_CLAMP_L_5', 'P_M08_TUBE_CLAMP_L_6', 'P_M08_TUBE_CLAMP_L_4'], against=tubes, clearance=3.0)
cd = c['data']
print('L clamp vs tubes', {k: cd.get(k) for k in ('pairs_checked', 'pairs_pruned', 'ms')}, 'overlaps', [(x['a'], x['b'], round(x['volume_mm3'], 3)) for x in cd.get('overlaps', [])], 'near', [(x['a'], x['b'], round(x['distance_mm'], 3)) for x in cd.get('near', [])], 'unchecked', cd.get('unchecked'))
t = tool('topo_brkt', 'body_topology', body='P_M08_TUBE_BRKT_U6')
for f in t['data']['faces']:
    if f.get('cylinder'): print('cyl', f['cylinder'])
