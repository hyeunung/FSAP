"""DP-5 단계 G2: 창 +Y 변 88.5, 받침 P_M03_GCOV_RBRKT_SM t3 -> t2 R2, 솔 홀더 구멍 M5 (마커는 RX05_B4_TAP_P 뒤)"""
import json, sys, time, fx
from fx import ex, C, run
E = lambda f, **s: C('timeline.edit', feature=f, set=s)
st = sys.argv[1]
if st == 'win':
    r = run('g2_win', [E('RX05_GCOV_WIN', width='39.25')], verbose=True); print(r)
    names = ['P_M03_GCOV_SM']
if st == 'rbrkt':
    r = run('g2_rbrkt', [
        E('SK_RX05_RBRKT', **{'plane.plane.origin': [0.0, 0.0, 248.0]}),
        E('RX05_RBRKT_FOOT', rule='A5052_t2_R2'),
        E('RX05_RBRKT_WALL', height='13'),
        E('EdgeFlange6', edges=[[-1300.0, 116.0, 261.0]], height='17'),
        E('RX05_RBRKT_TOP_H', radius='2.75'),
    ], verbose=True)
    for x in r: print(json.dumps(x, ensure_ascii=False)[:260])
    names = ['P_M03_GCOV_RBRKT_SM']
if st == 'holders':
    r = run('g2_holders', [
        E('RX05_B12_TAP', base=[-2015.0, 38.25, 467.8], radius='2.65'),
        E('RX05_B12_TAP_P', **{'pattern.spacing2': '57.5'}),
        E('RX05_B3_TAP', radius='2.1'),
        E('RX05_B4_TAP', radius='2.1'),
    ], verbose=True)
    for x in r: print(json.dumps(x, ensure_ascii=False)[:260])
    names = ['STEP대기_BRSEAL_B25_1B_HOLDER', 'STEP대기_BRSEAL_B25_2B_HOLDER', 'STEP대기_BRSEAL_B40_1_HOLDER', 'STEP대기_BRSEAL_B25_3_HOLDER']
m = fx.meas(names)
for k, v in m.items(): print(k, v)
