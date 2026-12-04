"""DP-6 모델링 단계 4 (v2.33.0 -> v2.33.1): R2 받이 L 을 장공 한 품번에서 둥근 구멍 거울 짝 2품번(_U · _L)으로 되돌림
 이유: 장공 5.5 x 20.5 위 CB5 머리 좌면 13.5 mm2 = 표준 구멍의 40.9 % (< 50 %), 조임 좌면 SF 0.63 (handcalc.py slot, M-01 '좌면(장공·홈)').
       평와셔를 넣으면 CB5-16 물림이 8.06 -> 7.06 (< 7.5), CB5-20 은 홈 바닥보다 0.5 길다. 뒤집어 같은 한 품번은 둥근 구멍으로는 안 된다
       (받이 홈 X 1305 · 기둥 홈 X 1290 · 1330 — 받이 구멍 치우침 u 에 상관없이 기둥 구멍 자리가 위 -15 + u / 아래 +15 + u 로 갈린다).
usage(작업 폴더 m0): python -X utf8 -B ../../../../gen_detail_dp6/m4.py colS"""
import json, sys, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fx
from fx import ex, C, run, tm
st = sys.argv[1]
Cs = fx.comps('cl_' + st); BYNAME = {c['name']: c for c in Cs}
cyl = lambda n, tgt, r, base, axis, h, op='cut': C('solid.cylinder', radius=r, height=h, base=base, axis=axis, operation=op, targets=[tgt], name=n)
U1 = 2


def lbody(tag, body, zs, bend_z, holes):
    """L t6 R6: 스케치(YZ, X 1278 에서 +X 로 40) -> 돌출 -> 판금 인식 -> 구멍"""
    c = [C('sketch.create', plane=dict(origin=[1278.0, 0, 0], x_dir=[0, 1, 0], y_dir=[0, 0, 1]), name='SK_' + tag),
         C('sketch.line', points=[[55, zs[0]], [120, zs[0]], [120, zs[1]], [114, zs[1]], [114, zs[2]], [55, zs[2]]], closed=True), C('sketch.finish'),
         C('solid.extrude', distance=40, operation='new', body_name=body, name=tag),
         C('sheet.convert', body=body, rule='SUS304_t6', bends=[[1298.0, 120, bend_z]], face=[1298.0, 80, bend_z], name=tag + '_SM'),
         C('material.assign', bodies=[body], material='SUS304')]
    for i, (base, axis) in enumerate(holes):
        c.append(cyl('%s_H%d' % (tag, i + 1), body, 2.75, base, axis, 7))
    return c


if st == 'colS':
    SM = BYNAME['P_RX12C2_LBRK_COL_SM']; cid = SM['id']
    log = json.load(open(fx.WD + '/log_col.json'))
    r = run('colS_del', [C('selection.delete', occurrences=[log['new_bracket']]),
                         C('timeline.delete', features=['DP6_LBRK_COL_SM', 'DP6_LBRK_COL_SLOT3', 'SK_DP6_LBRK_COL_SLOT3', 'DP6_LBRK_COL_SLOT2', 'SK_DP6_LBRK_COL_SLOT2', 'DP6_LBRK_COL_SLOT1', 'SK_DP6_LBRK_COL_SLOT1',
                                                       'DP6_LBRK_COL', 'SK_DP6_LBRK_COL'])], verbose=True, rec=False)
    print('deleted', json.dumps(r)[:300])
    NU, NL = 'P_RX12C2_LBRK_COL_U', 'P_RX12C2_LBRK_COL_L'
    c = [C('component.activate', component=cid)]
    c += lbody('DP6_LBRK_COL_U', NU, (-250, -205, -244), -250, [([1305, 93, -250.5], [0, 0, 1]), ([1305, 67, -250.5], [0, 0, 1]), ([1290, 113.5, -220], [0, 1, 0])])
    c += [C('component.activate', component='root'), C('component.rename', component=cid, name=NU),
          C('component.metadata.set', component=cid, part_number=NU, description='DP-6: frame R2 receiver corner bracket (upper), SUS304 t6 R6 sheet metal, width 40, receiver leg 65 with 2 holes D5.5 (X 1305, Y 93 / 67), column leg 45 with 1 hole D5.5 (X 1290, Z -220). Same flat blank as _L, bent the other way')]
    run('colS_U', c)
    r = run('colS_Lc', [C('component.create', name=NL, parent='U1_FRAME', activate=True)], verbose=True)
    lc = r[0]; lid, lo = lc.get('component'), lc.get('occurrence')
    print('new comp', lid, lo)
    c = lbody('DP6_LBRK_COL_L', NL, (-330, -375, -336), -330, [([1305, 93, -336.5], [0, 0, 1]), ([1305, 67, -336.5], [0, 0, 1]), ([1290, 113.5, -360], [0, 1, 0])])
    c += [C('component.activate', component='root'),
          C('component.metadata.set', component=lid, part_number=NL, description='DP-6: frame R2 receiver corner bracket (lower, mirror of _U), SUS304 t6 R6 sheet metal, width 40, receiver leg 65 with 2 holes D5.5 (X 1305, Y 93 / 67), column leg 45 with 1 hole D5.5 (X 1290, Z -360). Same flat blank as _U, bent the other way'),
          C('joint.rigid_group', occurrences=[U1, lo])]
    run('colS_L', c)
    m = fx.meas([NU, NL])
    for k in m: print(k, m[k])
    print('exp V %.2f' % ((65 * 6 + 39 * 6 - (144 - math.pi * 144 / 4 + math.pi * 36 / 4 - 36) * 1.0) * 40 - 3 * math.pi * 2.75 ** 2 * 6))
    for b in (NU, NL):
        d = ex('flat_' + b[-1], 'sheet.flat_pattern', body=b)['data']
        print(b, d.get('flat_size_mm') if isinstance(d, dict) else str(d)[:200], [(x['radius'], x['angle_deg'], x['direction'], [round(v, 2) for v in x['start']]) for x in d.get('bends', [])] if isinstance(d, dict) else '',
              [(round(s['circle']['center'][0], 2), round(s['circle']['center'][1], 2)) for s in d.get('cutout_shapes', []) if 'circle' in s] if isinstance(d, dict) else '')
    json.dump(dict(upper_comp=cid, lower_comp=lid, lower_occ=lo), open(fx.WD + '/log_colS.json', 'w'))
