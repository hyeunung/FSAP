"""view.pick 광선 도우미: python rays.py <tag> '<json list of [ox,oy,oz,dx,dy,dz]>' — 광선마다 (바디, 축 방향 거리) 목록"""
import sys, json
sys.path.insert(0, 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/tools/gen_detail_dp6')
import fx
def pick(tag, rays, show=14, skip=()):
    rr = [{'origin': r[:3], 'dir': r[3:6]} for r in rays]
    d = fx.ex('pick_' + tag, 'view.pick', rays=rr, all=True)['data']
    hits = d.get('hits', d.get('results', d)) if isinstance(d, dict) else d
    out = []
    for r, h in zip(rays, hits):
        hs = h if isinstance(h, list) else (h.get('hits') if isinstance(h, dict) and 'hits' in h else [h])
        ax = max(range(3), key=lambda i: abs(r[3 + i]))
        L = [(x.get('body'), round(x['point'][ax], 3)) for x in hs if x and not any(s in (x.get('body') or '') for s in skip)]
        out.append(L)
        print(r, L[:show])
    return out
if __name__ == '__main__':
    pick(sys.argv[1], json.loads(sys.argv[2]))
