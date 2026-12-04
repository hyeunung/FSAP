# -*- coding: utf-8 -*-
"""fea/models.json — 디테일링 2회째 전체 해석부(v2.33.3, 서명 20671be21ddbfc52).
 - P_M07_BEAM: 하중 표(v2.3.4)에 그 뒤 보 앞벽에 달린 HMI 팔 묶음을 더한다(FEA-DP3-3). 고정 · 접촉 · 식은 그대로.
   옛 표(B)와 고친 표(F)를 같은 형상으로 푼 값을 둘 다 남긴다(E-18 "바꾸면 이유를 적고 옛 모델도 같은 형상으로 풀어 차이를 남긴다").
 - HMI 팔 뿌리 줄: X 치우침 비틀림 경우를 더한다(DP6-D6).
 - P_RX12C1_FLAP_BAR_XN: 가운데 탭 순단면 x 지금 패드 힘 메모.
다시 돌려도 같은 결과. 실행: python -X utf8 -B fea/cases/detail_2026-11-29_models_update.py"""
import json
ROOT = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP'
P = ROOT + '/fea/models.json'
R = json.load(open(ROOT + '/fea/results/detail_2026-11-29_handcalc.json', encoding='utf-8'))
m = json.load(open(P, encoding='utf-8')); parts = m['parts']
HEAD = '2026-11-29 디테일링 2회째(v2.33.3, 서명 20671be21ddbfc52) 손계산 fea/results/detail_2026-11-29_handcalc.json. FEA 못 함 — 환경 없음(D-16). '
KEY = 'r2_2026-11-29'

b = R['1_beam']; fx = b['고친 하중 표']; cs = fx['경우']
F, Gc = cs['F 고친 표(표 + HMI 팔 묶음) + 지금 형상'], cs['G 고친 표 + 받침 Y 132부터(바깥 R12)']
B = [v for k, v in b['tipping'].items() if k.startswith('B 표 하중')][0]
parts['P_M07_BEAM']['load_' + KEY] = ('하중 표에 더함(표에 없던 하중 길): HMI 팔 묶음 %s kg — %s. 패널은 설계안 임시 2.0 kg(모델 4.28 kg은 기본 재질, E-09), 나머지는 서명 질량 · 상자 가운데. '
                                     '다른 줄(헤드 67.24 · U4 17.2 · 롤 6.5 · 레귤레이터 6 · U5 4.5 · 레일 3.94 · 대차 20.76 kg)은 v2.3.4 그대로' % (
                                         fx['더한 합 kg'], ' · '.join('%s %s kg @X %s · Y %s' % tuple(a) for a in fx['더한 줄(이름 · kg · X · Y)'])))
parts['P_M07_BEAM']['status_' + KEY] = HEAD + ('바꾼 이유: 표 하중이 v2.3.4 것이라 그 뒤(M08 · DP-6) 보 앞벽에 단 HMI 팔(Y -522까지 내민 7.9 kg)이 빠져 있었다(FEA-DP3-3). '
    '옛 표(같은 형상) 끝 얹힘 넘어짐 %s · %s -> 고친 표 %s · %s(운전 기준 3 대비 %s %%, PX 끝, e %s mm ↔ 반폭 100). 받침을 바깥 R12 접점부터 보면 %s · %s. '
    '이음판 기둥 쪽 CB5-16 4 -> 6이면 %s(R12 %s), 4 -> 8이면 R12에서도 %s. 서명 질량 어림(기본 재질 섞임 — 민감도) C %s · D %s. 예압 4 kN · μ 0.15는 D-54 임시' % (
        B['운전'], B['오조작'], F['운전'], F['오조작'], F['기준 대비 %(운전)'], F['e_mm'], Gc['운전'], Gc['오조작'],
        cs['F + 이음판 기둥 쪽 CB5-16 4 -> 6']['운전'], cs['G + 이음판 기둥 쪽 CB5-16 4 -> 6']['운전'], cs['G + 이음판 기둥 쪽 CB5-16 4 -> 8']['운전'],
        [v for k, v in b['tipping'].items() if k.startswith('C ')][0]['운전'], [v for k, v in b['tipping'].items() if k.startswith('D 지금')][0]['운전']))

h = R['2_hmi_torsion']; hk = [k for k in parts if 'HMI 팔 뿌리' in k][0]
mis = [v for k, v in h['경우'].items() if k.startswith('오조작')][0]; g3 = h['경우']['운전 3 g']
parts[hk]['load_' + KEY] = ('더한 경우 — X 치우침 비틀림(DP6-D6): 패널 · 판이 팔 축(X %s)에서 +X로 %s · %s mm, 먼 구석 %s mm. 팔 축 둘레 T = 1 g %s N·mm, 3 g %s, 1 g + 손 100 N 먼 구석 %s. '
                            '팔 쪽: 한 장 L 긴 다리 볼트 4(높이 80, 줄 20 · 60) 당김. 받침판 쪽: 짧은 다리 볼트 2(Z 412 · 468, 사이 56) 옆힘 — 마찰(예압 4.5 kN - 당김 몫) 다음 볼트 전단 · 구멍 지압(형상 길). '
                            '짧은 다리 면 안 굽힘(t6 x 80)을 표 모델 면 밖 굽힘에 더함' % (h['팔 축 X'], h['치우침 mm(패널 · 판 · 먼 구석)'][0], h['치우침 mm(패널 · 판 · 먼 구석)'][1], h['치우침 mm(패널 · 판 · 먼 구석)'][2],
                                                               h['T 1 g N·mm'], g3['T N·mm'], mis['T N·mm']))
parts[hk]['status_' + KEY] = HEAD + ('오조작: 받침판 쪽 옆힘 %s N/개(한 장 L 혼자) ↔ 마찰 %s N -> 마찰만 %s(H형 L이 같이 받으면 %s). 형상 길: 볼트 전단 %s · 구멍 지압 %s. '
                                     '짧은 다리 합 SF %s(비틀림 넣기 전 %s, 필요 2). 3 g: 합 %s. 미끄러지면 패널 먼 구석 %s mm 처짐(구멍 틈) — 조립 지시(팔 끝을 들어 조임)와 같은 건' % (
                                         mis['받침판 쪽 옆힘 N/개(한 장 L 혼자)'], mis['마찰 N/개(예압 4.5 kN - 당김 몫)'], mis['마찰만 SF(L 혼자 · H 같이)'][0], mis['마찰만 SF(L 혼자 · H 같이)'][1],
                                         mis['형상 길 — 볼트 전단 SF(L 혼자)'], mis['형상 길 — 구멍 지압 SF(Ø5 x t6, SUS304)'], mis['합 SF'], mis['비틀림 넣기 전 SF'], g3['합 SF'],
                                         h['미끄러지면(구멍 틈 한쪽 0.25)']['패널 먼 구석 처짐 mm']))

x = R['3_flap_bar_xn']
parts['P_RX12C1_FLAP_BAR_XN']['note_' + KEY] = HEAD + ('패드 10 x 16 t8(DP-6)로 한쪽 힘 204 · 307 -> 213.3 · 321.1 N. 가운데 탭 순단면 x Ktn 2.377: 운전 %s(+%s %%) · 오조작 %s(+%s %%) — 기준 +10 %% 안(FEA 확인 대상). '
                                                      '옛 모델(온 단면 Kt 2) 4.90 · 3.26' % (x['bump_run(순단면 × Ktn 2.377)']['SF'], x['bump_run(순단면 × Ktn 2.377)']['기준 대비 %'],
                                                                                    x['bump_mis(순단면 × Ktn 2.377)']['SF'], x['bump_mis(순단면 × Ktn 2.377)']['기준 대비 %']))
json.dump(m, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('models.json', len(parts), '줄(더한 줄 0 · 덧붙인 칸: P_M07_BEAM 2 ·', hk, '2 · P_RX12C1_FLAP_BAR_XN 1)')
