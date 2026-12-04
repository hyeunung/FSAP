"""수정 1회차 편집 (v2.32.0 -> v2.32.1), 이력 끝에 새 피처로.
usage: python -X utf8 -B b1_edit.py <arm|car|brkt>
arm   P_M03_CHAIN_ARM t3 -> t5: 옛 바디 solid.remove, 같은 이름으로 한 덩어리 다시(웨브 Y 78~83 · 발 Z 420~425 · 윗판 Z 845~850 · 귀 2 · 릴리프 4(5 x 10, 구석 R1.5) · 구멍 4 · M5 탭 4)
car   P_M03_CAR_PLATE 발 볼트 탭 밑구멍 깊이 12 -> 16 (CB5-16, 물림 11)
brkt  P_M08_TUBE_BRKT_ARM_1 다시: 플랜지 Y 46~100 -> 46~106, 볼트 구멍 Y 94 -> 100
볼트는 b3_bolts.py · b2_lift.py (occurrence 하나짜리 옛 볼트 컴포넌트를 지우는 방식은 이력 앞쪽 피처가 없어져 16분 넘게 끝나지 않았다 - 쓰지 않는다)"""
import json, sys, math, f1
from f1 import C, ex, run, box, nbox, cyl, tm
st = sys.argv[1]
A = 'P_M03_CHAIN_ARM'
X0, X1 = -1950, -1910
if st == 'arm':
    before = f1.meas([A])
    c = [C('solid.remove', bodies=[A], name='DP5F1_RM_CHAIN_ARM_T3'),
         C('component.activate', component='U5_CAR'),
         nbox('DP5F1_ARM_WEB', A, X0, X1, 78, 83, 420, 850),
         box('DP5F1_ARM_FOOT', A, X0, X1, 83, 92, 420, 425),
         box('DP5F1_ARM_TOP', A, X0, X1, 83, 275, 845, 850),
         box('DP5F1_ARM_TAB1', A, -1950, -1945, 83, 110, 600, 648),
         box('DP5F1_ARM_TAB2', A, -1950, -1945, 136, 184, 800, 845),
         box('DP5F1_ARM_TAB1_RELIEF_L', A, -1951, -1940, 77, 84, 595, 600, 'cut'),
         box('DP5F1_ARM_TAB1_RELIEF_U', A, -1951, -1940, 77, 84, 648, 653, 'cut'),
         box('DP5F1_ARM_TAB2_RELIEF_A', A, -1951, -1940, 131, 136, 844, 851, 'cut'),
         box('DP5F1_ARM_TAB2_RELIEF_B', A, -1951, -1940, 184, 189, 844, 851, 'cut'),
         C('solid.fillet', body=A, radius=1.5, tangent_chain=False, name='DP5F1_ARM_RELIEF_R1.5',
           edges=[[-1940, 80.5, 595], [-1940, 80.5, 600], [-1940, 80.5, 648], [-1940, 80.5, 653],
                  [-1940, 131, 847.5], [-1940, 136, 847.5], [-1940, 184, 847.5], [-1940, 189, 847.5]])]
    for i, (x, y) in enumerate([(-1940, 88), (-1920, 88)]):
        c.append(cyl('DP5F1_ARM_FOOT_H%d' % (i + 1), A, 2.75, [x, y, 419.9], [0, 0, 1], 5.2))
    for i, (x, y) in enumerate([(-1940, 215), (-1940, 258)]):
        c.append(cyl('DP5F1_ARM_TOP_H%d' % (i + 1), A, 2.75, [x, y, 844.9], [0, 0, 1], 5.2))
    for i, (y, z) in enumerate([(100, 612), (100, 636), (146, 818), (174, 818)]):
        c.append(cyl('DP5F1_ARM_TAP_M5_%d' % (i + 1), A, 2.1, [-1950.1, y, z], [1, 0, 0], 5.2))
    c += [C('material.assign', bodies=[A], material='SUS304'), C('component.activate', component='root')]
    run('b_arm', c)
    after = f1.meas([A])
    exp = 40 * 5 * 430 + 40 * 9 * 5 + 40 * 192 * 5 + 5 * 27 * 48 + 5 * 48 * 45 - 4 * 250 + 8 * (1 - math.pi / 4) * 1.5 ** 2 * 5 - 4 * math.pi * 2.75 ** 2 * 5 - 4 * math.pi * 2.1 ** 2 * 5
    print('arm before', before[A]); print('arm after ', after[A], 'exp V %.3f' % exp)
    cs = f1.cyls(A, 'topo_arm1')
    for k in cs: print('   r', round(k['radius'], 3), 'o', [round(v, 3) for v in k['origin']], 'axis', [round(v, 3) for v in k['axis']], 'ext', [round(v, 3) for v in k['extent']])
if st == 'car':
    PL = 'P_M03_CAR_PLATE'
    before = f1.meas([PL])
    c = [C('component.activate', component='U5_CAR'),
         cyl('DP5F1_CAR_TAP_M5_DEEP_1', PL, 2.1, [-1940, 88, 404], [0, 0, 1], 16.1),
         cyl('DP5F1_CAR_TAP_M5_DEEP_2', PL, 2.1, [-1920, 88, 404], [0, 0, 1], 16.1),
         C('component.activate', component='root')]
    run('b_car', c)
    after = f1.meas([PL])
    print('car plate dV %.3f exp %.3f' % (before[PL]['volume'] - after[PL]['volume'], 2 * math.pi * 2.1 ** 2 * 4), after[PL])
    for k in f1.cyls(PL, 'topo_car1'):
        o = k['origin']
        if abs(abs(k['axis'][2]) - 1) < 1e-6 and 85 < o[1] < 91: print('   r', round(k['radius'], 3), 'o', [round(v, 3) for v in o], 'ext', [round(v, 3) for v in k['extent']])
if st == 'brkt':
    B1 = 'P_M08_TUBE_BRKT_ARM_1'
    before = f1.meas([B1])
    c = [C('solid.remove', bodies=[B1], name='DP5F1_RM_TUBE_BRKT_ARM_1'),
         C('component.activate', component=B1),
         nbox('DP5F1_BRKT_ARM_1_PLATE', B1, -1990, -1956, 46, 78, 616, 624),
         nbox('DP5F1_BRKT_ARM_1_FLANGE', B1 + '_E', -1956, -1950, 46, 106, 604, 644),
         C('solid.combine', target=B1, tools=[B1 + '_E'], operation='join', touching='one_body', name='DP5F1_BRKT_ARM_1_JOIN'),
         cyl('DP5F1_BRKT_ARM_1_TUBE_1', B1, 3.25, [-1965, 68, 614.5], [0, 0, 1], 11),
         cyl('DP5F1_BRKT_ARM_1_TUBE_2', B1, 3.25, [-1979, 56, 614.5], [0, 0, 1], 11),
         cyl('DP5F1_BRKT_ARM_1_BOLT_1', B1, 2.75, [-1956.5, 100, 612], [1, 0, 0], 7),
         cyl('DP5F1_BRKT_ARM_1_BOLT_2', B1, 2.75, [-1956.5, 100, 636], [1, 0, 0], 7),
         C('material.assign', bodies=[B1], material='PET-CF'),
         C('component.activate', component='root')]
    run('b_brkt', c)
    after = f1.meas([B1])
    exp = 34 * 32 * 8 + 6 * 60 * 40 - 2 * math.pi * 3.25 ** 2 * 8 - 2 * math.pi * 2.75 ** 2 * 6
    print(B1, 'before', before[B1]); print(B1, 'after ', after[B1], 'exp V %.3f' % exp)
