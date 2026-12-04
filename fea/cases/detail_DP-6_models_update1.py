# -*- coding: utf-8 -*-
"""fea/models.json — 디테일링 DP-6 수정 1회차(v2.33.2, 서명 811473a2e1618cdc).
 - P_M08_HMI_PLATE_SM · P_M08_HMI_MOUNT_ML · P_RX12C1_BUMP_PAD_A·B · 귀판 맞춤 핀: 고정 · 접촉 · 하중의 뜻은 그대로, 자리 · status · version만
 - P_M08_LBRK_H1·H2_SM + HNTT8-5(HMI 팔 뿌리): T형 L 2 -> 한 장 L. 앞 회차 칸은 _old_v2.33.1 로 남김
 - 새 줄 P_M08_HMI_LBRK_RT_SM(표에 없던 부품 — 실제 조립 경계조건으로 더함)
 - P_RX12C1_BUMP_BRKT_A·B · BUMP_LUG_A·B: 패드 힘 204 · 307 -> 213 · 321 N 메모
 - 그대로인 DP-6 줄(LC 받침 · 받이 L · 핀 P · 귀판 · 윗 멈춤): 다시 판정했다는 메모만
다시 돌려도 같은 결과. 실행: python -X utf8 -B fea/cases/detail_DP-6_models_update1.py"""
import json
ROOT = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP'
P = ROOT + '/fea/models.json'
R = json.load(open(ROOT + '/fea/results/detail_DP-6_handcalc1.json', encoding='utf-8'))
m = json.load(open(P, encoding='utf-8')); parts = m['parts']
HEAD = '2026-11-29 DP-6 수정 1회차(v2.33.2, 서명 811473a2e1618cdc) 손계산 fea/results/detail_DP-6_handcalc1.json · 형상 detail_DP-6_stepgeo1.json. FEA 못 함 — 환경 없음(D-16). '
STEP = 'tools/out/detail/DP-6/stepout/'
CASE = 'cases/detail_DP-6_handcalc1.py'
CRIT = {'value': '운전 SF 3, 오조작 SF 2, 3배 넘으면 과사양. SF < 1.2 = 동작. A5052 195 · SUS304 205 · SCM435 785. 처짐은 6-2 미정(D-08) -> 기록', 'source': '요구서 6-1(M-09 기본값), DP-6 완료 판정'}

# ---- HMI 판
h = R['P_M08_HMI_PLATE_SM']; tb = h['표 모델(지금 형상 t5 R5 · 첫 줄 26)']; sup = h['보충(참고) — 팔 높이 80 밖 플랜지의 비틀림 몫 · 폭 가정 바꿔 보기']
c = parts['P_M08_HMI_PLATE_SM']
c['fixed'] = ('v2.33.2(t5 R5): 플랜지(X 1160~1165, Y -455~-395, Z 343~557)가 팔 HFS8-4080-562_M08_HMI -X 면(Z 400~480만, 팔 끝 Y -452)에 CB5-16 x4(Y -429 · -409 x Z 420 · 460) + HNTT8-5. '
              '굽힘 안쪽 끝 Y -455, 첫 줄까지 26')
c['contact'] = '세운 판(Y -465~-460, X 1160~1442)에 HMI 패널(X 1170~). 팔 끝(Y -452)과 굽힘 끝 사이 3은 마감캡 판(하중 길 아님)'
c['status'] = HEAD + ('손 100 N 먼 끝: 굽힘 구석 %s · 플랜지 첫 줄 %s(폭 %s). 누름 30 N: %s · %s. 전(t4 · 첫 줄 11) 3.23 · 1.195. '
                      '참고(표 밖): 폭을 팔 높이 80으로 막으면 %s, 누름 방향 팔 끝 모서리 선(폭 86) %s(Kt 1.3 얹으면 %s), 팔 구역 몫 모형 %s. 처짐 손 먼 끝 %s mm' % (
                          tb['손 100 N 먼 끝(오조작)']['SF 굽힘 구석'], tb['손 100 N 먼 끝(오조작)']['SF 플랜지'], tb['손 100 N 먼 끝(오조작)']['플랜지 유효 폭'],
                          tb['누름 30 N 먼 끝(운전)']['SF 굽힘 구석'], tb['누름 30 N 먼 끝(운전)']['SF 플랜지'], sup['전부 팔 높이 80으로(가장 불리)']['첫 줄 폭 80 MPa · SF'][1],
                          sup['누름(+Y) — 팔 끝 모서리(Y -452) 선, 폭 = 팔 높이 80 + 굽힘 끝까지 3 x 2']['MPa · SF(Kt 없음)'][1], sup['누름(+Y) — 팔 끝 모서리(Y -452) 선, 폭 = 팔 높이 80 + 굽힘 끝까지 3 x 2']['Kt 1.3을 얹으면'],
                          sup['누름(+Y)']['팔 구역 굽힘 구석(폭 80, Kt 1.3) MPa · SF'][1], h['처짐 mm(외팔, 판 전체 폭)']['손 100 N 먼 끝']))
c['case'] = CASE; c['step'] = STEP + 'P_M08_HMI_PLATE_SM.step'; c['version'] = 'v2.33.2'

# ---- 팔 뿌리
r = R['HMI_arm_root']; g3, hd, pr = r['운전 3 g'], r['오조작 1 g + 손 100 N(패널 끝 Y -522, 아래)'], r['운전 1 g + 누름 30 N(아래)']
kT = '받침판 쪽 윗 볼트 당김 N(받침 = 밑 모서리 Z 400 두 볼트 · 윗 볼트 혼자 Z 402 · 팔 끝면 빼고 L 안에서만)'
kS = '짧은 다리 굽힘 MPa · SF(표 모델, 폭 40)'
c = parts['P_M08_LBRK_H1·H2_SM + HNTT8-5(HMI 팔 뿌리)']
if c.get('version') == 'v2.33.1':
    c['_old_v2.33.1'] = {k: c[k] for k in ('fixed', 'contact', 'load', 'status', 'model_change', 'version') if k in c}
c['fixed'] = ('v2.33.2: H형 L 2(세운 다리 받침판 CB5-16 x1, 누운 다리 팔 윗 · 밑 홈 CB5-16 + HNTT8-5 Y 85) 그대로 + 높이 80 한 장 L P_M08_HMI_LBRK_RT_SM(그 줄). T형 L P_M07_LBRKT_PX_PZ :10 · :11은 없어짐')
c['contact'] = ('팔 끝면(Y 110)이 받침판에 맞닿음(누르기만), 받침점 팔 밑 모서리 Z 400. 홈은 모두 팔 축(Y) 방향 — Y 당김은 T너트 5개 마찰(H1 Z 480 · 한 장 L Z 460 x2 · 420 x2, 600 N/개 D-54), Z 힘은 옆 홈 벽(형상)')
c['load'] = '패널 2.0 kg(설계안 임시) + 판 2.913 + 팔 1.692 + 캡 0.008 kg -> 1 g 33,136 N·mm. 운전 x3 g / 운전 1 g + 누름 30 N / 오조작 1 g + 손 100 N(패널 끝 Y -522)'
c['model_change'] = ('2026-11-29 DP-6 수정 1회차: 형상 길이 T형 L 2(짧은 다리 비틀림) -> 한 장 L(짧은 다리 굽힘, P_M08_HMI_LBRK_RT_SM 줄)로 바뀌었다(형상 변경). '
                     '옛 길 값 0.54 · 0.51은 옛 형상 값이라 지금 형상에는 풀 수 없다(T형 L이 없다). 마찰만 보는 옛 모델을 지금 형상에 푼 값: 3 g %s · 손 %s(맨 위부터 · 다섯 다)' % (
                         g3['길 1 마찰만 SF(맨 위부터 · 다섯 다, D-54)'], hd['길 1 마찰만 SF(맨 위부터 · 다섯 다, D-54)']))
c['status'] = HEAD + '형상 길(한 장 L 혼자) 3 g %s · 손 %s · 누름 %s(필요 2 · 2 · 3). 마찰만 %s · %s. H형 L은 형상 길에서 힘 0' % (
    g3[kS][1], hd[kS][1], pr[kS][1], g3['길 1 마찰만 SF(맨 위부터 · 다섯 다, D-54)'], hd['길 1 마찰만 SF(맨 위부터 · 다섯 다, D-54)'])
c['case'] = CASE; c['version'] = 'v2.33.2'
parts['P_M08_HMI_LBRK_RT_SM'] = {
    'case': CASE, 'step': STEP + 'P_M08_HMI_LBRK_RT_SM.step', 'version': 'v2.33.2',
    'fixed': ('SUS304 t6 R6 판금, 높이 80(Z 400~480). 긴 다리(X 1205~1211, Y 35~110)가 팔 HFS8-4080-562_M08_HMI +X 면 옆 홈 2줄(Z 420 · 460)에 CB5-16 + HNTT8-5 x4(Y 50 · 84). '
              '짧은 다리(Y 104~110, X 1205~1250)가 받침판 P_M08_HMI_MOUNT_ML M5 탭 x2(X 1231 = 구석에서 26, Z 412 · 468, 관통 10)에 CB5-16. 굽힘 축 (1217, 98)'),
    'contact': ('짧은 다리–받침판 면 압축, 팔 끝면–받침판 압축(받침점 팔 밑 모서리 Z 400 — 팔 뿌리 줄과 같음). 긴 다리–팔 면: 세로(Z) 힘은 T너트 목 ↔ 옆 홈 턱(형상), Y 힘은 마찰(D-54)'),
    'load': ('팔 뿌리 모멘트(팔 뿌리 줄)를 이 L 혼자 받는다고 본다(H형 L · 마찰 0 — 보수). 팔 쪽 볼트 줄 세로 힘 짝: F(Y 50) = (M - V x 26) / 34, 볼트 2개씩. '
             '굽힘 선에서 위는 당김 · 아래는 누름 -> 받침판 쪽 윗 볼트 당김 T = M x 68 / (68² + 12²). 짧은 다리 = 표의 판금 L 줄과 같은 식(굽힘 구석 고정 외팔, 팔 = 구멍 26 - (t + R) 12 - 머리 반지름 4.25 = 9.75, Kt 1.3), '
             '폭 = 볼트 하나 몫 40(높이 80 ÷ 2 — EC3 앵글 클리트 유효 길이 0.5 b와 같다)'),
    'criteria': {'value': '3 g · 손 100 N SF ≥ 2(완료 판정 "팔 뿌리 미끄럼 ≥ 2, 형상 받침"), 1 g + 누름 30 N SF ≥ 3. SUS304 항복 205. SF < 1.2 = 동작', 'source': '요구서 6-1(M-09 기본값), DP-6 완료 판정'},
    'status': HEAD + ('짧은 다리 굽힘 3 g %s MPa -> %s · 손 %s · 누름 %s. 윗 볼트 당김 %s N. 긴 다리 순단면 %s, 볼트 전단 %s(세로 힘 %s N/개), 구멍 지압 %s. '
                      '폭 · 받침 가정을 바꿔 본 값(판정 아님): 윗 볼트 혼자 %s, 팔 끝면 맞닿음 빼면 %s, 폭을 볼트 + 45도 26으로 %s, 구석 핀 가운데 단면 %s, 구석 틀 모형 %s, EC3 탄성 %s. '
                      '접촉 모형 FEA로 확인할 자리(환경 없음 D-16)' % (
                          g3[kS][0], g3[kS][1], hd[kS][1], pr[kS][1], g3[kT][0], g3['긴 다리 면 안 굽힘 MPa · SF(굽힘 끝 Y 98 온단면 · Y 84 줄 순단면)'][3], g3['볼트 전단 SF'],
                          g3['팔 쪽 볼트 하나 세로 힘 N(Y 50 줄 · Y 84 줄)'][0], g3['긴 다리 구멍 지압 MPa · SF(Ø5 x t6)'][1], g3['보충: 윗 볼트 혼자 받을 때(폭 40)'], g3['보충: 당김을 눌림 직선 분포 값으로(폭 40)'],
                          g3['보충: 폭을 볼트 + 45도 26으로(가장 불리)'][0], g3['보충: 구석을 핀으로 볼 때 가운데 단면(볼트 + 45도 폭, Kt 없음) MPa · SF'][1],
                          g3['보충: 구석 돌림을 긴 다리가 같이 잡는 틀(구석 0.4 T L · 폭 35.0 · Kt 1.3) MPa · SF'][1], g3['〃 탄성(÷ 1.5) SF']))}
c = parts['P_M08_HMI_MOUNT_ML']
c['fixed'] = 'v2.33.2(X 1160~1255, A5052 t10): 보 앞면 Y 120에 CB5-20 x4(X 1170 · 1210, Z 350 · 530). M5 탭 4 — H형 L(1185, Z 370 · 510), 한 장 L(1231, Z 412 · 468)'
c['status'] = HEAD + '한 장 L 탭 당김 %s N(3 g) -> 탭 나사 최소 %s, 조임 암나사 %s. 판 굽힘 어림(보 볼트 Z 350~530 사이, 폭 65 가정) %s MPa -> %s. 보 볼트 (1210, 530) 당김 %s N(분리 %s)' % (
    g3[kT][0], min(g3['받침판 M5 탭 관통 10 — handcalc']['sf_operating'].values()), g3['받침판 M5 탭 관통 10 — handcalc']['sf_tightening']['조임 암나사 전단'],
    g3['받침판 굽힘 어림 MPa · SF(보 볼트 Z 350 ~ 530 사이 180, 탭 Z 468, 폭 65 가정)'][0], g3['받침판 굽힘 어림 MPa · SF(보 볼트 Z 350 ~ 530 사이 180, 탭 Z 468, 폭 65 가정)'][1],
    g3['보 볼트 당김 N/개: 표 식(레버 180, 2개) · X 치우침 넣은 (1210, 530)'][1], g3['보 볼트 분리 SF(예압 4 kN)'])
c['case'] = CASE; c['step'] = STEP + 'P_M08_HMI_MOUNT_ML.step'; c['version'] = 'v2.33.2'

# ---- 패드 · 브래킷 · 러그
pd = R['P_RX12C1_BUMP_PAD']; now = pd['지금 10 x 16 t8']
c = parts['P_RX12C1_BUMP_PAD_A·B']
c['load'] = 'BUMP_BRKT와 같음. 강성 Gent 식 E 5.54 · 형상계수 = 넓이 ÷ (둘레 x 두께): 10 x 16 t8 -> 0.385, 143.7 N/mm(한 개). 전 Ø10 t8 0.3125 · 65.1. 힘은 fix1 식(도착 속도 · 순 올림 모멘트 · 패드 강성)'
c['status'] = HEAD + '10 x 16 t8: 변형률 운전 %s(한도 0.25) · 오조작 %s(0.40) · 손 %s. 한쪽 힘 %s · %s N, 면압 %s MPa. 전 Ø10 t8 0.284 · 0.423' % (
    now['운전 20 mm/s']['변형률'], now['오조작 31 mm/s']['변형률'], now['오조작 손 100 N 위로']['변형률'], now['운전 20 mm/s']['F 한쪽 N'], now['오조작 31 mm/s']['F 한쪽 N'], now['오조작 31 mm/s']['면압 MPa'])
c['case'] = CASE; c['version'] = 'v2.33.2'; c['step'] = [STEP + 'P_RX12C1_BUMP_PAD_A.step', STEP + 'P_RX12C1_BUMP_PAD_B.step']
sc = pd['러그 · 세움 · 볼트 · 막대(힘 비례)']
kN = [k for k in sc['세움 순단면'] if k.startswith('지금')][0]
parts['P_RX12C1_BUMP_BRKT_A·B']['note_detail_DP-6_fix1'] = HEAD + '패드가 10 x 16으로 바뀌어 한쪽 힘 204 · 307 -> %s · %s N. 턱 뿌리 %s · %s, 세움 순단면 %s, 볼트 미끄럼 %s(형상 그대로 — 힘 비례)' % (
    now['운전 20 mm/s']['F 한쪽 N'], now['오조작 31 mm/s']['F 한쪽 N'], pd['브래킷 턱(두께 8, 폭 24, 팔 8, Kt 2.5)']['운전 MPa · SF'][1], pd['브래킷 턱(두께 8, 폭 24, 팔 8, Kt 2.5)']['오조작 MPa · SF'][1],
    sc['세움 순단면'][kN], sc['세움 볼트 미끄럼']['지금'])
parts['P_RX12C1_BUMP_LUG_A·B']['note_detail_DP-6_fix1'] = HEAD + '패드 힘 %s · %s N: 볼트 줄 순단면 %s, 모서리 %s, 막대 굽힘 %s(형상 그대로 — 힘 비례)' % (
    now['운전 20 mm/s']['F 한쪽 N'], now['오조작 31 mm/s']['F 한쪽 N'], sc['러그 볼트 줄 순단면'][kN], sc['러그 모서리'][kN], sc['막대 굽힘'][kN])

# ---- 맞춤 핀
pin = R['GS_plate_side']['맞춤 핀 Ø5 x2(구매 사양 하한 항복 505 MPa)']
c = parts['STEP대기_MSTH5-45_DP6 x2(귀판 맞춤 핀 Ø5)']
c['criteria'] = {'value': '운전 SF 3, 오조작 SF 2. 핀 항복 = 구매 사양 하한 505 MPa(형번 · 재질 확인 전 — 모델 재질 SUJ2 임시). SF < 1.2 = 동작', 'source': '요구서 6-1(M-09 기본값), DP-6 수정 1회차 지시'}
c['status'] = HEAD + ('모델 재질 %s(임시). 항복 505 MPa(사양 하한)로 운전 -90도 핀 하나 %s N · %s MPa · SF %s, 오조작 %s. 사양 하한은 SF 3에서 거꾸로 낸 값이라 여유 0 — +10 %% 여유는 항복 %s MPa부터. '
                      'S45C(345)면 %s. 형번 · 재질 · 경도는 카탈로그 확인 전' % (pin['모델 재질'], pin['운전 가장 불리 각 · 핀 하나 N · MPa · SF'][1], pin['운전 가장 불리 각 · 핀 하나 N · MPa · SF'][2],
                                                               pin['운전 가장 불리 각 · 핀 하나 N · MPa · SF'][3], pin['오조작(0도 인장) 핀 하나 N · MPa · SF'][2], pin['운전 SF 3.3(+10 %)이 되는 항복 MPa'], pin['전(S45C 345) 운전 · 오조작'][0]))
c['case'] = CASE; c['version'] = 'v2.33.2'

# ---- 그대로인 DP-6 줄: 다시 판정했다는 메모
for k in ('P_RX12C2_LBRK_COL', 'P_RX12C1_GS_PIN_P', 'P_RX12C1_GS_LUG', 'P_RX12C1_UPSTOP_BLK'):
    parts[k]['note_detail_DP-6_fix1'] = HEAD + '형상 그대로(STEP 해시 · 서명 같음). 같은 식으로 다시 판정 — 값 같음'
for k in parts:
    if k.startswith('P_M08_LC_BRKT_FR_SM'):
        parts[k]['note_detail_DP-6_fix1'] = HEAD + '형상 그대로. 같은 식으로 다시 판정 — 값 같음(T너트 물림만 검도 실측 7.5로)'
json.dump(m, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('models.json 줄 수', len(parts), '· 새 줄 P_M08_HMI_LBRK_RT_SM', 'P_M08_HMI_LBRK_RT_SM' in parts)
