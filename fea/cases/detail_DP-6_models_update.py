# -*- coding: utf-8 -*-
"""fea/models.json — 디테일링 DP-6(v2.33.1).
 - P_M08_HMI_PLATE_SM · P_M08_HMI_MOUNT_ML · P_M08_LC_BRKT_FR_SM_1·_2 · P_RX12C2_LBRK_COL · P_RX12C1_BUMP_BRKT_A·B · P_RX12C1_BUMP_PAD_A·B · P_RX12C1_UPSTOP_BLK:
   고정 · 접촉 · 하중의 뜻은 그대로, 자리 좌표 · status · step · version만 지금 형상으로
 - P_M08_LBRK_H1·H2_SM + HNTT8-5(HMI 팔 뿌리): 모델 더함(model_change + _old) — T형 L 2개의 형상 길을 L 자체 전달까지
 - P_RX12C1_GS_PIN_P: 모델 바꿈(model_change + _old) — 외팔 -> 양쪽 받침(형상이 바뀜)
 - P_RX12C1_GS_LUG: 고정 바꿈(맞춤 핀 2 + CB5-45 2), 새 줄 P_RX12C1_GS_LUG_O · P_RX12C1_GS_SPC_BLK · P_RXDC02_GS_SPACER_PO · 귀판 맞춤 핀
 - P_RX12C1_GS_ARM_BLK: 메모 note_detail_DP-6
다시 돌려도 같은 결과(같은 키를 덮어씀). 실행: python -X utf8 -B fea/cases/detail_DP-6_models_update.py"""
import json
ROOT = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP'
P = ROOT + '/fea/models.json'
R = json.load(open(ROOT + '/fea/results/detail_DP-6_handcalc.json', encoding='utf-8'))
m = json.load(open(P, encoding='utf-8')); parts = m['parts']
HEAD = '2026-11-29 DP-6(v2.33.1, 서명 947b15bb3d7b095f) 손계산 fea/results/detail_DP-6_handcalc.json · 형상 detail_DP-6_stepgeo.json. FEA 못 함 — 환경 없음(D-16). '
STEP = 'tools/out/detail/DP-6/stepout/'
CASE = 'cases/detail_DP-6_handcalc.py'
CRIT = {'value': '운전 SF 3, 오조작 SF 2, 3배 넘으면 과사양. SF < 1.2 = 동작. A5052 195 · SUS304 205 · SCM435 785 · S45C 345(맞춤 핀 임시)', 'source': '요구서 6-1(M-09 기본값)'}

# ---- HMI 판
h = R['P_M08_HMI_PLATE_SM']; tb = h['표 모델(detail_2026-11-28_handcalc.py 식, 지금 형상)']; sup = h['보충(참고) — 팔 높이 80 밖 플랜지의 비틀림 몫']
c = parts['P_M08_HMI_PLATE_SM']
c['fixed'] = 'v2.33.1(t4 R4): 플랜지(X 1161~1165, Y -457~-400, Z 343~557)가 팔 HFS8-4080-567_M08_HMI -X 면(Z 400~480만)에 CB5-16 x4(Y -446 · -416 x Z 420 · 460) + HNTT8-5. 굽힘 안쪽 끝 Y -457 = 팔 끝면'
c['contact'] = '세운 판(Y -465~-461, X 1161~1442)에 HMI 패널(X 1170~). 팔 끝면과는 틈 4'
c['load'] = '운전: 화면 누름 30 N(설계안 임시) 가운데 X 1306 · 먼 끝 X 1442. 오조작: 손 100 N 같은 자리(밀기 · 당기기 둘 다 — 플랜지 볼트 줄 식은 당김에서 선다). 굽힘선 Kt 1.3(폭 214), 플랜지 유효 폭 = 볼트 2 + 45도(굽힘 끝 ~ 첫 줄 거리 x: 8.5 + 2x 를 볼트마다, 겹치면 이어 붙임) — 모멘트 전부가 첫 줄을 지난다'
c['status'] = HEAD + ('손 100 N 먼 끝: 굽힘 구석 %s · 플랜지 첫 줄 %s(폭 %s, 필요 2 — 미달). 누름 30 N: %s · %s. 옛 t2 한 줄(굽힘 끝에서 26, 폭 100.5) 0.81 · 0.49. '
                      '참고(표 밖): 팔 높이 80 밖 플랜지 비틀림 몫을 넣으면 첫 줄 %s ~ %s, 전부 폭 80으로 몰면 %s, 고르게 퍼지면 %s. '
                      '고칠 안: t5 + 첫 줄 26 이면 %s' % (
                          tb['손 100 N 먼 끝(오조작)']['SF 굽힘 구석'], tb['손 100 N 먼 끝(오조작)']['SF 플랜지'], tb['손 100 N 먼 끝(오조작)']['플랜지 유효 폭'],
                          tb['누름 30 N 먼 끝(운전)']['SF 굽힘 구석'], tb['누름 30 N 먼 끝(운전)']['SF 플랜지'],
                          sup['당김(-Y)']['머리 둘레 국부 더한 어림 MPa · SF'][1], sup['당김(-Y)']['첫 줄(폭 61, 팔 구역 몫만) MPa · SF'][1],
                          sup['전부 팔 높이 80으로(가장 불리)']['첫 줄 폭 80 MPa · SF'][1], sup['고르게 퍼짐(가장 유리 = 붕괴 하한)']['굽힘 구석 MPa · SF'][1],
                          h['고칠 안(표 모델, 손 100 N 먼 끝)']['t5 · 첫 줄 26']['SF 플랜지']))
c['case'] = CASE; c['step'] = STEP + 'P_M08_HMI_PLATE_SM.step'; c['version'] = 'v2.33.1'

# ---- 팔 뿌리
r = R['HMI_arm_root']; g3, hd = r['운전 3 g'], r['오조작 1 g + 손 100 N(패널 끝 Y -522, 아래)']
k85 = '짝 = H형 L 볼트 줄 Y 85'
c = parts['P_M08_LBRK_H1·H2_SM + HNTT8-5(HMI 팔 뿌리)']
c.setdefault('_old', {'fixed': c['fixed'], 'contact': c['contact'], 'load': c['load'], 'status': c['status'], 'version': c.get('version')})
c['fixed'] = ('v2.33.1: H형 L 2(세운 다리 받침판 CB5-16 x1 구석에서 30, 누운 다리 팔 윗 · 밑 홈 CB5-16 + HNTT8-5 Y 85) 그대로 + T형 L P_M07_LBRKT_PX_PZ x2(:10 Z 405~435 · :11 Z 445~475): '
              '긴 다리(X 1205~1211, Y 35~110)가 팔 +X 면 옆 홈(Z 420 · 460)에 CB5-16 + HNTT8-5 x1(Y 50), 짧은 다리(Y 104~110, X 1205~1250)가 받침판 M5 탭(X 1235)에 CB5-16 x1')
c['contact'] = '팔 끝면(Y 110)이 받침판에 맞닿음(누르기만), 받침점 팔 밑 모서리 Z 400. 홈은 모두 팔 축(Y) 방향 — Y 당김은 T너트 3개 마찰(H1 Z 480 · T형 L Z 460 · 420, 600 N/개 D-54), Z 힘은 옆 홈 벽(형상)'
c['load'] = '패널 2.0 kg(설계안 임시) + 판 2.301 + 팔 1.707 kg. 운전 x3 g / 운전 1 g + 누름 30 N / 오조작 1 g + 손 100 N(패널 끝 Y -522)'
c['model_change'] = ('2026-11-29 DP-6 해석부: 형상 길(T형 L 세로 힘 R, 짝 = H형 L 볼트 줄 Y 85)을 더하고 L 자체의 전달을 본다 — 세로 힘은 L 굽힘 선과 나란해서 긴 다리 면 안 굽힘(R x 48)이 '
                     '짧은 다리의 길이 방향 비틀림(R x 57, 30 x t6, β 0.291)으로 넘어간다. 이유: 모델링부 식(볼트 전단 8.2)은 L이 모멘트를 받침판에 넘기는 길을 보지 않는다(E-18 "손계산은 형상 가정을 그대로 믿어 … 좁은 단면을 못 본다"). '
                     '옛 모델(마찰만)을 같은 형상에 푼 값: 3 g %s · 손 %s(맨 위부터 · 셋 다)' % (g3['길 1 마찰만 SF(맨 위부터 · 셋 다)'], hd['길 1 마찰만 SF(맨 위부터 · 셋 다)']))
c['status'] = HEAD + ('3 g M %s N·mm · 손 %s. T형 L 하나 R %s · %s N ↔ 받을 수 있는 힘 %s(탄성 · 소성 · 벌어짐). 형상 길만 %s · %s, 마찰 + 형상(탄성 한도) %s · %s(필요 2 — 미달), 소성까지 %s · %s. '
                      'H2 누운 다리 %s(짝 힘을 볼트 당김으로 다). 고칠 안: 높이 80 한 장 L(팔 쪽 볼트 4, 받침판 쪽 2) 또는 팔 끝면 탭' % (
                          g3['M N·mm'], hd['M N·mm'], g3[k85]['T형 L 하나 세로 힘 R N'], hd[k85]['T형 L 하나 세로 힘 R N'],
                          r['T형 L 하나가 받을 수 있는 세로 힘 N(짧은 다리 비틀림 탄성 · 소성 · 받침판에서 벌어짐)'],
                          g3[k85]['형상 길만 SF(탄성)'], hd[k85]['형상 길만 SF(탄성)'], g3[k85]['마찰(셋 다) + 형상(탄성 한도) SF'], hd[k85]['마찰(셋 다) + 형상(탄성 한도) SF'],
                          g3[k85]['마찰(셋 다) + 형상(소성) SF'], hd[k85]['마찰(셋 다) + 형상(소성) SF'], r['H2 누운 다리(짝 쪽 힘을 볼트 당김으로 다, 3 g)']['SF']))
c['case'] = CASE; c['version'] = 'v2.33.1'
c = parts['P_M08_HMI_MOUNT_ML']
c['fixed'] = 'v2.33.1(X 1160~1255): 보 앞면 Y 120에 CB5-20 x4(X 1170 · 1210, Z 350 · 530). M5 탭 4 — H형 L(1185, Z 370 · 510), T형 L(1235, Z 420 · 460)'
c['status'] = HEAD + '보 볼트 당김 %s N/개. T형 L 탭(X 1235)은 가장 가까운 보 볼트에서 74 — 형상 길이 힘을 다 받으면 판이 보 면에서 당겨진다(팔 뿌리 줄)' % r['받침판 P_M08_HMI_MOUNT_ML']['보 볼트 CB5-20 x4 당김 N/개(레버 180, 2개 — 표와 같은 식)']
c['case'] = CASE; c['step'] = STEP + 'P_M08_HMI_MOUNT_ML.step'; c['version'] = 'v2.33.1'

# ---- 라이트 커튼 받침
l = R['P_M08_LC_BRKT_FR_SM']
c = parts['P_M08_LC_BRKT_FR_SM_1·_2']
c['fixed'] = 'v2.33.1(t6 R6): 레일 쪽 다리(Y -1526~-1520, X 300~360)가 HFS8-4080-2680_M07 · -2555_M04 -Y 면에 CB5-16 x2(X 315, Z 간격 40). 굽힘 구석 t+R 고정 외팔(M07-K1과 같은 모델, Kt 1.3)'
c['contact'] = '기둥 쪽 다리(X 354~360, Y -1595~-1520)가 기둥 HFS8-4080-1175_M08_FR -X 면에 CB5-16 x2(Y -1580)'
c['status'] = HEAD + 't4 -> t6: X 기댐 SM_2 %s · SM_1 %s, -Y 당김 %s(전 %s). 레일 쪽 볼트 홈 방향 마찰 %s' % (
    l['SM_2 X 기댐(기둥 쪽 다리, 구멍 60, 폭 72)']['sf'], l['SM_1 X 기댐(폭 80)']['sf'], l['SM_2 -Y 당김(레일 쪽 다리, 구멍 45)']['sf'], l['전(t4) 같은 식'],
    l['X 기댐 — 레일 쪽 볼트 2개 홈 방향(X) 전단 ↔ 마찰 2 x 600 N'])
c['case'] = CASE; c['step'] = [STEP + 'P_M08_LC_BRKT_FR_SM_1.step', STEP + 'P_M08_LC_BRKT_FR_SM_2.step']; c['version'] = 'v2.33.1'

# ---- 받이 L
q = R['P_RX12C2_LBRK_COL']
c = parts['P_RX12C2_LBRK_COL']
c['fixed'] = ('v2.33.1(t6 R6, 40 x 65 x 45, _U · _L 거울 짝): 세운 다리(Y 114~120)가 기둥 80160 -Y 면에 CB5-16 + HNTT8-5 (1290, Z -220 위 / -360 아래). 누운 다리는 HFS8-4080-140_RX12C2 윗/밑면에 '
              'CB5-16 x2 (1305, Y 93 · 67). 140 +Y 끝면이 기둥 면에 맞대 받침(모서리 Z -330 / -250, 볼트 줄까지 110)')
c['contact'] = '140 끝면-기둥 면 압축만. 세운 다리는 볼트 줄(Z -220)에서 꺾임(Z -250)까지 외팔 30(볼트 중심, 보수)'
c['status'] = HEAD + ('t4 -> t6 · 볼트 구석에서 20 -> 30. 위 L 세운 다리 오조작(손 -Y) %s(전 1.67, 굽힘 구석 고정 모델로는 %s) · 운전 %s, 아래 L %s. 옆 손 100 N 돌림: 볼트 2개 짝힘 %s N(전단 %s), 세운 다리 비틀림 %s' % (
    q['오조작(손 100 N -Y 당김 + 테이프 + 자중 3 g)']['SF'], q['오조작(손 100 N -Y 당김 + 테이프 + 자중 3 g)']['참고: 굽힘 구석 고정 모델(M07-K1 식, 팔 13.75 · Kt 1.3) SF'],
    q['운전(테이프 16 N -Y)']['SF'], q['아래 L — 오조작(손 100 N +Y 밀기)']['SF'], q['옆 손 100 N 돌림(받이 끝, 팔 140)']['볼트 2개 짝힘 N(간격 26, L 하나가 다)'],
    q['옆 손 100 N 돌림(받이 끝, 팔 140)']['볼트 전단 SF'], q['옆 손 100 N 돌림(받이 끝, 팔 140)']['세운 다리 비틀림 MPa · SF(L 하나가 다)'][1]))
c['case'] = CASE; c['step'] = [STEP + 'P_RX12C2_LBRK_COL_U.step', STEP + 'P_RX12C2_LBRK_COL_L.step']; c['version'] = 'v2.33.1'

# ---- 가스 스프링 판 쪽 받이
s = R['GS_plate_side']; pp = s['P_RX12C1_GS_PIN_P']; dw = s['맞춤 핀 Ø5 x2(재질 S45C 임시)']; st = s['겹친 묶음 벌어짐(예압 ↔ 모멘트)']
LOAD = parts['P_RX12C1_GS_LUG']['load'].split('. 눈 치우침')[0]
c = parts['P_RX12C1_GS_PIN_P']
c.setdefault('_old', {'fixed': c['fixed'], 'contact': c['contact']})
c['fixed'] = '[DP-6 v2.33.1] 귀판 2장(안 Y -1230~-1224 · 바깥 Y -1260~-1254) 구멍에 양쪽 받침, 핀 Ø8 Y -1260~-1222. 받침 간격 30(귀판 두께 가운데), 하중점 = 몸통 눈 가운데 Y -1242(한가운데)'
c['contact'] = '몸통 눈 Ø8.2(Y -1247~-1237), 양옆 고리 SPACER_P · _PO(t7)'
c['model_change'] = '2026-11-29 DP-6: 외팔(팔 15) -> 단순 받침 간격 30 가운데 한 점. 이유: 바깥 귀판이 생겨 받침이 둘이 됐다(형상 변경). 옛 모델(외팔 15) 값 1.67 / 1.29는 옛 형상 값이다'
c['status'] = HEAD + '굽힘 운전 %s · 오조작 %s(눈 폭에 고르게 보면 %s · %s), 전단 %s. 빠짐 막음 없음(검도 D3)' % (
    pp['운전']['굽힘 MPa(가운데 한 점) · SF'][1], pp['오조작']['굽힘 MPa(가운데 한 점) · SF'][1], pp['운전']['눈 폭 10에 고르게 SF(참고)'], pp['오조작']['눈 폭 10에 고르게 SF(참고)'], pp['운전']['두 면 전단 MPa · SF'][1])
c['case'] = CASE; c['step'] = STEP + 'P_RX12C1_GS_PIN_P.step'; c['version'] = 'v2.33.1'
c = parts['P_RX12C1_GS_LUG']
c['fixed'] = '[DP-6 v2.33.1] 팔 블록 -Y 면에 맞춤 핀 Ø5 x2(X 1046 · 1074, Z -19, 팔 블록 깊이 9) + CB5-45 x2(X 1048 · 1072, Z -28, 팔 블록 M5 탭 물림 9) — 바깥 귀판 · 사이 블록과 한 묶음'
c['load'] = LOAD + '. 핀 P가 양쪽 받침이라 귀판은 면 안 힘 F/2만 받는다(면 밖 굽힘 없음). 지압은 평균'
c['status'] = HEAD + '핀 P 구멍 지압 %s, 맞춤 핀 구멍 지압 %s(운전, 필요 3)' % (pp['운전']['귀판 핀 구멍 지압 MPa · SF(F/2, Ø8 x t6)'][1], dw['귀판 구멍 지압(Ø5 x t6, SUS304) MPa · SF'][1])
c['case'] = CASE; c['step'] = STEP + 'P_RX12C1_GS_LUG.step'; c['version'] = 'v2.33.1'
parts['P_RX12C1_GS_LUG_O'] = {'case': CASE, 'step': STEP + 'P_RX12C1_GS_LUG_O.step', 'version': 'v2.33.1', 'fixed': '안 귀판과 같은 형상(E-19 한 묶음). 사이 블록 -Y 면(Y -1254)에 맞춤 핀 2 + CB5-45 2',
                              'contact': '핀 P 지압, 고리 SPACER_PO', 'load': LOAD + ' 의 절반(F/2), 면 안', 'criteria': CRIT,
                              'status': HEAD + '면 안 굽힘(사이 블록 밑 모서리에서 13) %s. 안 귀판과 같은 값' % s['바깥 귀판 면 안(X 힘 F/2, 사이 블록 밑 모서리에서 13)']['SF']}
parts['P_RX12C1_GS_SPC_BLK'] = {'case': CASE, 'step': STEP + 'P_RX12C1_GS_SPC_BLK.step', 'version': 'v2.33.1', 'fixed': '두 귀판 사이(Y -1254~-1230, Z -35~-13)에 CB5-45 x2 · 맞춤 핀 x2로 끼움',
                                'contact': '양 면 눌림(예압 4.5 kN x2). 바깥 귀판의 F/2가 만드는 모멘트는 예압이 닫아 받는다 — 받침 모서리 윗 Z -13(볼트까지 15) / 밑 Z -35(볼트까지 7)', 'load': LOAD, 'criteria': CRIT,
                                'status': HEAD + '벌어짐: 운전 0도 %s · -90도 %s, 오조작 팔 블록 면 %s · 사이 블록 면(팔 7) %s. CB5-45 조임 암나사 %s' % (
                                    list(st.values())[0], list(st.values())[1], list(st.values())[2], list(st.values())[3], list(st.values())[5]['sf_tightening']['조임 암나사 전단'])}
parts['P_RXDC02_GS_SPACER_PO'] = {'case': CASE, 'step': STEP + 'P_RXDC02_GS_SPACER_PO.step', 'version': 'v2.33.1', 'fixed': '핀 P에 끼움, Y -1254~-1247, 몸통 눈과 바깥 귀판 사이',
                                  'contact': '양 끝면', 'load': 'SPACER_P와 같은 치수 · 같은 하중 계통(E-19 묶음)', 'criteria': CRIT, 'status': HEAD + '하중 길 아님(길이만 채움)'}
parts['STEP대기_MSTH5-45_DP6 x2(귀판 맞춤 핀 Ø5)'] = {
    'case': CASE, 'version': 'v2.33.1', 'fixed': '귀판 2 · 사이 블록 관통, 팔 블록 구멍 깊이 9. X 1046 · 1074(간격 28), Z -19',
    'contact': '안 귀판 ↔ 팔 블록 면(Y -1224) 한 면 전단. 마찰 · 볼트(Ø5.5 구멍)는 빼고 핀만',
    'load': LOAD + '. 힘 전부 + 핀 P(1055, -48)가 핀 묶음 가운데(1060, -19)에서 치우친 돌림. 플랩 각마다 힘 방향을 플랩 좌표로 돌려 가장 불리한 각',
    'criteria': CRIT,
    'status': HEAD + '재질 S45C 임시(형번 확인 전, 검도 D7). 운전 %s도 핀 하나 %s N · %s MPa · SF %s(필요 3 — 미달), 오조작 %s. 직접 전단만 보면 %s. 항복 %s MPa 이상이면 3. 팔 블록 구멍 지압 %s' % (
        dw['운전 가장 불리 각 · 핀 하나 N · MPa · SF'][0], dw['운전 가장 불리 각 · 핀 하나 N · MPa · SF'][1], dw['운전 가장 불리 각 · 핀 하나 N · MPa · SF'][2], dw['운전 가장 불리 각 · 핀 하나 N · MPa · SF'][3],
        dw['오조작(0도 인장) 핀 하나 N · MPa · SF'][2], dw['모델링부 식(직접 전단만 F/2) SF 운전 · 오조작'], dw['운전 SF 3이 되는 핀 항복 MPa'], dw['팔 블록 구멍 지압(Ø5 x 깊이 9, A5052) MPa · SF'][1])}
parts['P_RX12C1_GS_ARM_BLK']['note_detail_DP-6'] = HEAD + '-Y 면에 맞춤 핀 구멍 Ø5 깊이 10 x2 · M5 탭 깊이 15 x2(CB5-45 물림 9). 귀판 볼트 미끄럼 0.76(FEA-05)은 맞춤 핀 전단으로 바뀜 — 그 줄. 윗 탭 · 옆 탭 하중은 그대로(스프링 작용점 그대로)'

# ---- 완충 패드 · 브래킷
b = R['P_RX12C1_BUMP_PAD']; now = b['지금 Ø10 t8']
c = parts['P_RX12C1_BUMP_PAD_A·B']
c['load'] = 'BUMP_BRKT와 같음. 강성 Gent 식 E 5.54 · 형상계수 = 넓이 ÷ (둘레 x 두께): t5 0.5 -> 130.6 N/mm, t8 0.3125 -> %s N/mm(한 개). 힘은 fix1 식(도착 속도 · 순 올림 모멘트 · 패드 강성)' % now['운전 20 mm/s']['k 한 개 N/mm']
c['status'] = HEAD + 'Ø10 t5 -> t8: 변형률 운전 %s(한도 0.25) · 오조작 %s(0.40) — 둘 다 넘음. 전 t5 0.312 · 0.47. 모델링부 값 0.245 · 0.369는 형상계수를 0.5로 둔 것. 안: 10 x 16 네모 t8 %s · %s, Ø10 2개 %s · %s, Ø10 t12 %s · %s' % (
    now['운전 20 mm/s']['변형률'], now['오조작 31 mm/s']['변형률'], b['안: 10 x 16 네모 t8']['운전 20 mm/s']['변형률'], b['안: 10 x 16 네모 t8']['오조작 31 mm/s']['변형률'],
    b['안: Ø10 2개 나란히 t8(한쪽에)']['운전 20 mm/s']['변형률'], b['안: Ø10 2개 나란히 t8(한쪽에)']['오조작 31 mm/s']['변형률'], b['안: Ø10 t12']['운전 20 mm/s']['변형률'], b['안: Ø10 t12']['오조작 31 mm/s']['변형률'])
c['case'] = CASE; c['step'] = [STEP + 'P_RX12C1_BUMP_PAD_A.step', STEP + 'P_RX12C1_BUMP_PAD_B.step']; c['version'] = 'v2.33.1'
c = parts['P_RX12C1_BUMP_BRKT_A·B']
c['contact'] = '턱 밑면 Z -28(턱 두께 8, 전 11)이 패드 윗면 Z -28.3과 압축만(0°에서 틈 0.3)'
c['status'] = HEAD + '턱 뿌리(두께 8, Kt 2.5) 운전 %s · 오조작 %s. 세움 · 볼트는 형상 그대로이고 힘이 줄어(%s · %s N) 다시 풀지 않음' % (
    b['브래킷 턱(두께 11 -> 8, 폭 24, 팔 8, Kt 2.5)']['운전 MPa · SF'][1], b['브래킷 턱(두께 11 -> 8, 폭 24, 팔 8, Kt 2.5)']['오조작 MPa · SF'][1], now['운전 20 mm/s']['F 한쪽 N'], now['오조작 31 mm/s']['F 한쪽 N'])
c['step'] = [STEP + 'P_RX12C1_BUMP_BRKT_A.step', STEP + 'P_RX12C1_BUMP_BRKT_B.step']; c['version'] = 'v2.33.1'

# ---- 윗 멈춤
u = R['P_RX12C1_UPSTOP_BLK']
c = parts['P_RX12C1_UPSTOP_BLK']
c['contact'] = 'CB5-20 M5 탭(1128, -1120) 깊이 12 · 물림 8.12. 조임 슬릿 폭 1(X 1128~1145, Z -54~-40) + 가로 CB5-20(1138, Z -46, 물림 7.5)'
c['status'] = HEAD + 'M6 -> M5: 멈춤 597 N 암나사 전단 %s(전 16.18). 가로 조임 암나사 %s. 슬릿 닫힘 %s mm — 나사를 무는 힘은 기대하기 어렵다(기록). 블록 미끄럼 2.01은 그대로' % (
    u['암나사 전단 SF(슬릿 뺌)'], u['가로 조임 CB5-20(물림 7.5) 4.5 N·m 조임 암나사 전단'], u['슬릿 닫힘 mm(예압 4.5 kN, 슬릿 깊이 14 중 볼트 높이 8, 두 벽 11.5 · 14.5 x 길이 17)'])
c['step'] = STEP + 'P_RX12C1_UPSTOP_BLK.step'; c['version'] = 'v2.33.1'

json.dump(m, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('parts', len(parts))
for k in ('P_M08_HMI_PLATE_SM', 'P_M08_LBRK_H1·H2_SM + HNTT8-5(HMI 팔 뿌리)', 'P_RX12C1_BUMP_PAD_A·B', 'STEP대기_MSTH5-45_DP6 x2(귀판 맞춤 핀 Ø5)'):
    print(k, '|', parts[k]['status'][len(HEAD):][:260])
