# -*- coding: utf-8 -*-
"""fea/models.json — 디테일링 DP-5 수정 1회차(v2.32.1). 모델(고정 · 접촉 · 하중의 뜻)은 바꾸지 않는다. 자리 좌표 · status · version만 지금 형상으로.
 - P_M03_CHAIN_ARM: fixed · contact 좌표(t5, 발 Z 420~425, 귀 Y 83~110 / 136~184, 릴리프 5 x 10 R1.5), load에 '팔 자중 1 g' 한 마디, status
 - P_M03_CAR_PLATE · P_M08_TUBE_FIXTURES(…) · P_M03_LIFT_TOP: 메모 note_detail_DP-5_fea1 한 줄
다시 돌려도 같은 결과(같은 키를 덮어씀). 실행: python -X utf8 -B fea/cases/detail_DP-5_fea1_models_update.py"""
import json
ROOT = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP'
P = ROOT + '/fea/models.json'
R = json.load(open(ROOT + '/fea/results/detail_DP-5_fea1_handcalc.json', encoding='utf-8'))
m = json.load(open(P, encoding='utf-8')); parts = m['parts']
HEAD = '2026-11-29 DP-5 수정 1회차(v2.32.1, 서명 1358403308d01328) 손계산 fea/results/detail_DP-5_fea1_handcalc.json · 형상 detail_DP-5_fea1_stepgeo.json. FEA 못 함 — 환경 없음(D-16). '
STEP = 'tools/out/detail/DP-5/stepout/'

# ---- 체인 팔
r = R['P_M03_CHAIN_ARM']; n = r['관 손 당김 50 N']
k1 = [k for k in n if k.startswith('팔 1 관을 Y로')][0]
kf = [k for k in n if k.startswith('발 볼트 줄 순단면')][0]
c = parts['P_M03_CHAIN_ARM']
c['case'] = 'cases/detail_DP-5_fea1_handcalc.py (옛 cases/detail_DP-5_handcalc.py · mech_M03_handcalc.py)'
c['fixed'] = 'v2.32.1(t5): 발 Z 420~425(Y 78~92)이 대차판 윗면 Z 420에 CB5-16 x2(X -1940 · -1920, Y 88, 대차판 M5 탭 물림 11.0). 받침점 = 발 끝 Y 92(+Y로 넘어갈 때) · 대차판 -Y 모서리 Y 80(-Y로)'
c['contact'] = ('체인 가동 끝 (-1937.5, 236.5, 845) — 윗판 밑면 Z 845 그대로(윗판 Z 845~850, CB5-16 x2 Y 215 · 258). v2.32.1: 웨브 Y 78~83 · Z 425~845, '
                '탭 귀 1(X -1950~-1945 · Y 83~110 · Z 600~648, M5 탭 Y 100 · Z 612/636)에 P_M08_TUBE_BRKT_ARM_1, 탭 귀 2(Y 136~184 · Z 800~845, M5 탭 Y 146/174 · Z 818)에 P_M08_TUBE_BRKT_ARM_2가 CB5-16 x2씩(물림 5.0). '
                '굽힘 끝 릴리프 5 x 10 구석 R1.5 x4(웨브 Z 595~600 · 648~653, 윗판 Y 131~136 · 184~189 — 순폭 30)')
if '팔 자중' not in c['load']:
    c['load'] += ' / v2.32.1 더함: 팔 자중 1 g(윗판 · 귀 2 · 팔 2, 웨브 가운데 기준 %s N·mm)을 체인 끝 무게와 같이 — t5로 무거워져 넣는다(모델의 뜻은 그대로)' % r['형상(STEP)']['팔 자중 1 g 모멘트(웨브 가운데 기준) N·mm']
c['status'] = HEAD + ('t3 -> t5(한 덩어리, %s g). 팔 1 관 Y 50 N + 체인 1 g + 자중: 웨브 밑동 Z 425(팔 195) %s MPa SF %s(t3 1.13, 손만 %s, 3 g 합 %s) · 판금 변환 뒤 굽힘 안쪽 겉면 %s · '
                      '발 볼트 줄 순단면(순폭 29, 머리 누름 무시) %s. 소성 모멘트 비 %s, 팔 자리 처짐 %s mm. 팔 2 관 Z 릴리프(순폭 30) %s. 옛 모델(체인 3 g + X 관성) 운전 %s · 오조작 %s. '
                      '귀 M5 탭 물림 5.0: 1.5 N·m 조임 암나사 전단 %s, 뭉개지는 토크 %s N·m. 발 볼트 당김 %s N/개 — 외력 암나사 전단 %s. t4면 밑동 %s(미달) — t5가 가장 얇은 두께' % (
                          r['형상(STEP)']['서명 부피 mm3 · 질량 g'][1], n[k1]['손 + 체인 1 g + 팔 자중 1 g']['vm'], n[k1]['손 + 체인 1 g + 팔 자중 1 g']['SF'], n[k1]['손만']['SF'],
                          n[k1]['손 + 체인 3 g + 자중 3 g(보수)']['SF'], n['판금 변환(SH-10, 안쪽 R = t) 뒤 굽힘 안쪽 겉면']['손 + 체인 1 g + 자중 SF'], n[kf]['손 + 체인 1 g + 자중 MPa · SF'][1],
                          n['밑동 소성 모멘트 / (손 + 체인 1 g + 자중) 모멘트'], n['팔 1 Y 50 N 처짐 mm(팔 자리 · 윗판 Z 845)'][0],
                          n['팔 2 관을 Z로 50 N — 웨브 릴리프 순폭 30']['손 + 체인 1 g + 팔 자중 1 g']['SF'],
                          min(r['옛 모델을 새 형상에']['운전'][k][1] for k in ('밑동 Z 425 vm · SF', '웨브 릴리프 Z 595(순폭 30) vm · SF')),
                          min(r['옛 모델을 새 형상에']['오조작'][k][1] for k in ('밑동 Z 425 vm · SF', '웨브 릴리프 Z 595(순폭 30) vm · SF')),
                          r['탭 귀 · 탭']['M5 탭(귀 t5, 물림 5.0, SUS304)']['1.5 N·m']['sf_tightening']['조임 암나사 전단'], r['탭 귀 · 탭']['나사가 뭉개지는 조임 토크 N·m(K 0.2 · 나사 고정제 K 0.14)'][0],
                          r['발 볼트 CB5-16_M03_ARM_3 · _4 -> 대차판 탭(물림 11.0, A5052)']['당김 N/개(받침점 Y 92 · 받침점 Y 91.5)'][0],
                          r['발 볼트 CB5-16_M03_ARM_3 · _4 -> 대차판 탭(물림 11.0, A5052)']['4.0 N·m']['sf_operating']['암나사 전단'], n['두께 대조']['t4']['밑동 SF(손 + 체인 1 g + 자중)']))
c['step'] = STEP + 'P_M03_CHAIN_ARM.step'; c['version'] = 'v2.32.1'

# ---- 대차판
r = R['P_M03_CAR_PLATE']
kh = [k for k in r if k.startswith('얇은 벽 고리 응력')][0]
parts['P_M03_CAR_PLATE']['note_detail_DP-5_fea1'] = HEAD + (
    '윗변 M5 탭 2자리(X -1940 · -1920, Y 88) 밑구멍 깊이 12 -> 16(Z 404~420) — 발 볼트 CB5-16 물림 11.0. 지배 단면 Z 279 · 좌면 줄 Z 241은 그대로(30.5 · %s). '
    '체인 팔 손 당김 모멘트를 오조작에 더해도 Z 279 %s. 윗변 탭 +Y 벽 1.9(밑구멍) · 1.5(나사 큰지름) — 고리 응력 어림 %s MPa SF %s. t12 과사양(FEA-22)은 그대로' % (
        r['좌면 줄 단면 Z 241']['운전 SF(첫 회차 값, 형상 그대로)'], r['지배 단면 Z 279(폭 220)']['오조작 + 체인 팔 손 당김 모멘트(같이 걸린다고 본 보수 값) SF'],
        r[kh]['벽 1.5 고리 응력 MPa'], r[kh]['SF(A5052 195)']))

# ---- 관 고정품(팔 1)
r = R['P_M08_TUBE_BRKT_ARM_1']
kb = '플랜지 볼트 줄 순단면(-X 당김, 받침점 플랜지 끝 Y 106, 볼트 Y 100) MPa · 층간 SF · 항복 SF'
parts['P_M08_TUBE_FIXTURES(RISER·SO·KDM·CAR·ARM·U6·COMB_ML·CLAMP_F/L)']['note_detail_DP-5_fea1'] = HEAD + (
    'ARM_1 플랜지 Y 46~106 · 볼트 구멍 Y 100(전 100 · 94) — 받침 면은 체인 팔 웨브 · 귀 1(Y 78~110). 고정 · 하중 그대로. 오조작 층간 기준: 플랜지 볼트 줄 순단면 %s MPa SF %s(전 2.75, 항복 60이면 %s) · 판 뿌리 %s. '
    '볼트 당김 %s N/개(전 183.3). PET-CF 머리 좌면 1.5 N·m 예압 + 당김 %s(예압만 1.32). ARM_2 · CLAMP_CAR는 형상 그대로(4.72 · 4.4)' % (
        r[kb][0], r[kb][1], r[kb][2], r['판 뿌리(Z 하중, 팔 40) MPa · 층간 SF · 항복 SF'][1], r['볼트 당김 N/개'], r['머리 좌면(PET-CF 한계 면압 60) 1.5 N·m 예압 1,500 + 당김']))

# ---- 승강판(끝판 볼트)
r = R['CB6-20_M03_LIFT_TOP']['물림 8.48']
parts['P_M03_LIFT_TOP']['note_detail_DP-5_fea1'] = HEAD + (
    'MGPM 끝판 볼트 CB6-16 -> CB6-20_M03_LIFT_TOP x4(끝판 t9 관통 탭, 물림 8.48 = 1.41d, 결정로그 DP5-EX1). 하중 G1 그대로(오조작 681.7 N/개). '
    '조임 암나사 전단: 목표 6.0 N·m %s · 상한 8.0 N·m %s(CB6-16 물림 7.74 때 1.21). 외력 암나사 전단 오조작 %s. 판 · 구멍 · 좌면은 그대로' % (
        r['6.0 N·m']['오조작']['sf_tightening']['조임 암나사 전단'], r['8.0 N·m']['오조작']['sf_tightening']['조임 암나사 전단'], r['6.0 N·m']['오조작']['sf_operating']['암나사 전단']))

json.dump(m, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('models.json 고침: P_M03_CHAIN_ARM(자리 · status · v2.32.1), 메모 3(P_M03_CAR_PLATE · 관 고정품 · P_M03_LIFT_TOP). 부품 줄 수', len(parts))
print(parts['P_M03_CHAIN_ARM']['status'][:400])
