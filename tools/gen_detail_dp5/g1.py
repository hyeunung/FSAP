"""DP-5 단계 G1: 덮개 P_M03_GCOV_SM 제자리 편집(마커를 RX05_B4_TAP_P 뒤로 내리고 고친 뒤 끝까지 올림)
usage(작업 폴더 tools/out/detail/DP-5/m0): python -X utf8 -B ../../../../gen_detail_dp5/g1.py <stage>"""
import json, sys, time, fx
from fx import ex, C, run
E = lambda f, **s: C('timeline.edit', feature=f, set=s)
st = sys.argv[1]
if st == 'roll':
    print(ex('roll_g', 'timeline.roll_to', feature='RX05_B4_TAP_P')['data'])
if st == 'cover':
    r = run('g1_cover', [
        E('RX05_GCOV_WIN', corner=[-2015.0, 49.25, 465.0], width='40.25'),
        E('RX05_GCOV_LIP', corner=[-2005.0, 47.25, 455.0], length='1480', height='11'),
        E('RX05_GCOV_FRONT', corner=[-2180.0, 27.0, 286.0], height='180'),
        E('RX05_GCOV_BOT', corner=[-2180.0, 29.0, 286.0]),
        E('RX05_GCOV_TOP_H', base=[-2015.0, 38.25, 465.8], radius='3.2'),
        E('RX05_GCOV_TOP_H_P', **{'pattern.spacing2': '57.5'}),
        E('RX05_GCOV_FRONT_H', radius='2.75'),
        E('RecognizeSheetMetal1', bends=[[-1300.0, 27.0, 468.0], [-1300.0, 27.0, 286.0], [-1300.0, 120.0, 466.0], [-1300.0, 49.25, 468.0]]),
    ], verbose=True)
    for x in r: print(json.dumps(x, ensure_ascii=False)[:260])
if st == 'end':
    t = time.time(); print(ex('roll_e', 'timeline.roll_to_end')['data'], round(time.time() - t, 1))
m = fx.meas(['P_M03_GCOV_SM'])
for k, v in m.items(): print(k, v)
