"""REG 모델 2: U6 관 받침 P_M08_TUBE_BRKT_U6 를 '관을 Y로 무는 받침(블록 -X 면, 캐리지와 같이 움직여 고정 관을 가로지름)'에서
'관이 X로 지나가는 미끄럼 안내(블록 선반 윗면)'로 다시 그린다. 고정 관 TU0604_M08P_U6 의 곧은 X 구간(Y 32, Z 262, X -332~-99)이 Ø7 구멍을 지나고,
J_U4_X 0~95 에서 안내가 관을 따라 미끄러진다(안내 X -226~-194 -> -321~-289, 곧은 구간 끝까지 11 남음).
발을 -Y 로 넓혀(볼트 줄 Y 20.5 에서 -Y 쪽 26.5, +Y 쪽 17.5) 180도 돌려 끼우면 블록 발 앞면(Y 45)에 2 mm 걸리게 했다(M-12 잘못 끼움).
볼트 CB5-16_M08_PX :4 :5 는 같은 occurrence 를 새 자리(위에서 아래로, 좌면 Z 258)로 옮긴다.
피처는 받침의 컴포넌트를 활성으로 두고 만든다(J_U4_X 를 따라가게).
usage: python -X utf8 -B tools/gen_detail_reg/m2_guide.py"""
import json, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rg
from rg import C
G = 'P_M08_TUBE_BRKT_U6'
XG = -210.0; HALF = 16.0
X0, X1 = XG - HALF, XG + HALF          # -226 ~ -194
YF0, YR0, YR1 = -6.0, 26.5, 38.0       # 발 Y -6~26.5, 세움 Y 26.5~38
Z0, ZF, Z1 = 250.0, 258.0, 270.0       # 선반 윗면 250, 발 윗면 258, 세움 윗면 270
TY, TZ, TR = 32.0, 262.0, 3.5          # 관 축 · 구멍 반지름(Ø7.0: 관 Ø6 + 반지름 틈 0.5, 미끄럼)
BX = (XG - 8.0, XG + 8.0); BY = 20.5   # 볼트 2 (간격 16)
RF = 1.5                               # 발-세움 구석 R
vol = (X1 - X0) * (YR1 - YF0) * (Z1 - Z0) - (X1 - X0) * (YR0 - YF0) * (Z1 - ZF) - math.pi * TR ** 2 * (X1 - X0) - 2 * math.pi * 2.75 ** 2 * (ZF - Z0)
cham = 2 * (math.pi * 0.5 / 3 * (4.0 ** 2 + 4.0 * 3.5 + 3.5 ** 2) - math.pi * 3.5 ** 2 * 0.5)
fil = (1 - math.pi / 4) * RF ** 2 * (X1 - X0)
EXP = vol - cham + fil
DESC = ('U6 tube slide guide on the U4 X-carriage shelf top (PET-CF 3D print, L section 32 x 44 x 20, print with the mounting face down): the fixed tube TU0604_M08P_U6 runs along X through the D7.0 hole '
        '(axis Y 32, Z 262) and the guide slides along it over J_U4_X 0..95; 2x CB5-16 from above (Y 20.5) into M5 taps in the P_RX19_BLOCK shelf; foot widened to -Y so a 180 deg turned part hits the block foot face Y 45 '
        '(REG detailing: replaces the clamp on the block -X face that crossed the fixed tube)')
body = [
    C('component.activate', component=G),
    C('solid.remove', bodies=[G]),
    C('solid.box', corner=[X0, YF0, Z0], length=X1 - X0, width=YR1 - YF0, height=Z1 - Z0, operation='new', body_name=G, name='REG_U6G_BODY'),
    C('solid.box', corner=[X0 - 1, YF0 - 1, ZF], length=X1 - X0 + 2, width=YR0 - YF0 + 1, height=Z1 - ZF + 1, operation='cut', targets=[G], name='REG_U6G_STEP'),
    C('solid.cylinder', radius=TR, height=X1 - X0 + 2, base=[X0 - 1, TY, TZ], axis='X', operation='cut', targets=[G], name='REG_U6G_TUBE_HOLE'),
    C('solid.cylinder', radius=2.75, height=ZF - Z0 + 2, base=[BX[0], BY, Z0 - 1], axis='Z', operation='cut', targets=[G], name='REG_U6G_BOLT_HOLE_1'),
    C('solid.cylinder', radius=2.75, height=ZF - Z0 + 2, base=[BX[1], BY, Z0 - 1], axis='Z', operation='cut', targets=[G], name='REG_U6G_BOLT_HOLE_2'),
    C('solid.fillet', edges=[[XG, YR0, ZF]], radius=RF, name='REG_U6G_ROOT_R'),
    C('solid.chamfer', edges=[[X0, TY + TR, TZ], [X1, TY + TR, TZ]], distance=0.5, name='REG_U6G_HOLE_C05'),
    C('material.assign', bodies=[G], material='PET-CF'),
    C('component.activate', component='root'),
    C('component.metadata.set', component=G, description=DESC),
]
A = [[0, 0, 1], [0, 1, 0], [-1, 0, 0]]      # 축 +X(머리 -> 끝) 를 -Z 로: world' = A world + t


def mv(p_old, p_new):
    Ap = [sum(A[i][k] * p_old[k] for k in range(3)) for i in range(3)]
    t = [p_new[i] - Ap[i] for i in range(3)]
    return [A[0][0], A[0][1], A[0][2], t[0], A[1][0], A[1][1], A[1][2], t[1], A[2][0], A[2][1], A[2][2], t[2]]


bolts = [
    C('occurrence.move', occurrence='CB5-16_M08_PX:4', space='world', matrix=mv([-338, -8, 236], [BX[0], BY, ZF])),
    C('occurrence.move', occurrence='CB5-16_M08_PX:5', space='world', matrix=mv([-338, 8, 236], [BX[1], BY, ZF])),
]
if __name__ == '__main__':
    r = rg.run('m2_guide', body)
    for x in r: print(json.dumps(x, ensure_ascii=False)[:200])
    r = rg.run('m2_bolts', bolts, verbose=True)
    for x in r: print(json.dumps(x, ensure_ascii=False)[:300])
    m = rg.meas([G], 'meas_guide')
    print(m[G], 'expected', round(EXP, 3), 'diff', round(m[G]['volume'] - EXP, 3))
    res = {'guide': m[G], 'expected_volume': round(EXP, 3), 'occ': {}}
    for occ in ('CB5-16_M08_PX:4', 'CB5-16_M08_PX:5', G + ':1'):
        x = rg.ex('occ', 'occurrence.properties', occurrence=occ)['data']
        res['occ'][occ] = [round(v, 3) for v in x['total']['bbox']['min'] + x['total']['bbox']['max']]
        print(occ, res['occ'][occ], [(b['name'], round(b['volume_mm3'], 3), b.get('material')) for b in x['bodies']])
    json.dump(res, open(rg.WD + '/m2_result.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
