"""바디의 원통면(축 · 반지름 · 범위)을 짧게. usage: python -X utf8 -B topo.py <바디 이름> [최소 r] [최대 r]"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fx
n = sys.argv[1]; r0 = float(sys.argv[2]) if len(sys.argv) > 2 else 0; r1 = float(sys.argv[3]) if len(sys.argv) > 3 else 1e9
d = fx.tool('topo', 'body_topology', body=n, faces='cylinders')['data']
cy = d.get('cylinders', []) if isinstance(d, dict) else []
print(n, 'cylinders', len(cy) if cy else str(d)[:300])
for c in cy:
    if r0 <= c['radius'] <= r1:
        print(' r', round(c['radius'], 3), 'o', [round(v, 2) for v in c['origin']], 'ax', [round(v, 2) for v in c['axis']], 'ext', [round(v, 2) for v in c['extent']])
