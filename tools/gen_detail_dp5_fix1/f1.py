"""DP-5 수정 1회차(v2.32.0 -> v2.32.1) 도우미 - 헤드리스 세션 41086, 작업 폴더 tools/out/detail/DP-5/m1.
gen_detail_dp5/fx.py 를 그대로 쓰고 포트 · 폴더만 바꾼다."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gen_detail_dp5'))
import fx, q
fx.PORT = 41086
fx.WD = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/tools/out/detail/DP-5/m1'
os.chdir(fx.WD)
C, ex, run, tool, call, meas, clr, comps, tm, drive = fx.C, fx.ex, fx.run, fx.tool, fx.call, fx.meas, fx.clr, fx.comps, fx.tm, fx.drive
IDENT = [[1.0, 0, 0, 0], [0, 1.0, 0, 0], [0, 0, 1.0, 0], [0, 0, 0, 1.0]]


def props(ids):
    u = call('props', {'commands': [C('occurrence.properties', occurrence=i) for i in ids], 'rollback': False, 'verbose': True})
    return [dict(name=x['name'], bbox=[round(v, 3) for v in x['total']['bbox']['min'] + x['total']['bbox']['max']],
                 bodies=[(b['name'], round(b['volume_mm3'], 3), b.get('material')) for b in x['bodies']]) for x in u['data']['results']]


def cyls(body, tag='topo'):
    d = tool(tag, 'body_topology', body=body, faces='cylinders')['data']
    return d.get('cylinders', d) if isinstance(d, dict) else d


def box(n, tgt, x0, x1, y0, y1, z0, z1, op='join'):
    return C('solid.box', corner=[x0, y0, z0], length=round(x1 - x0, 4), width=round(y1 - y0, 4), height=round(z1 - z0, 4), operation=op, targets=[tgt], name=n)


def nbox(n, body, x0, x1, y0, y1, z0, z1):
    return C('solid.box', corner=[x0, y0, z0], length=round(x1 - x0, 4), width=round(y1 - y0, 4), height=round(z1 - z0, 4), operation='new', name=n, body_name=body)


def cyl(n, tgt, r, base, axis, h, op='cut'):
    return C('solid.cylinder', radius=r, height=h, base=base, axis=axis, operation=op, targets=[tgt], name=n)
