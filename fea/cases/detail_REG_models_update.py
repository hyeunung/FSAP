# -*- coding: utf-8 -*-
"""fea/models.json — 디테일링 REG(v2.33.3, 서명 20671be21ddbfc52).
 - P_M08_TUBE_BRKT_U6: 받침이 '블록 -X 면 세운 판 + 관 턱(구멍 축 Y)'에서 '선반 윗면 ㄴ 미끄럼 안내(구멍 축 X)'로 바뀜(설계 변경 — 해석 모델 선택을 바꾼 것이 아님).
   고정 · 접촉 · 하중 자리를 새 조립대로 다시 적고, 앞 칸은 '_이전(v2.31.2, DP-4)'로 남긴다.
 - P_RX19_BLOCK_밀링: 고정 · 접촉 · 하중 그대로. status에 REG 한 토막(턱 걷음 + 선반 M5 관통 탭 2) 덧붙임, step · version 갱신.
다시 돌려도 같은 결과. 실행: python -X utf8 -B fea/cases/detail_REG_models_update.py"""
import json
ROOT = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP'
P = ROOT + '/fea/models.json'
R = json.load(open(ROOT + '/fea/results/detail_REG_handcalc.json', encoding='utf-8'))
m = json.load(open(P, encoding='utf-8')); parts = m['parts']
HEAD = '2026-11-29 REG(v2.33.3, 서명 20671be21ddbfc52) 손계산 fea/results/detail_REG_handcalc.json · 형상 detail_REG_stepgeo.json. FEA 못 함 — 환경 없음(D-16). '
g, b = R['1_guide'], R['2_block']
mis, run = g['오조작 50 N'], g['운전']
hb = g['볼트 CB5-16_M08_PX :4 · :5 -> 블록 선반 M5 관통 탭(A5052)']
seat = hb['좌면(PET-CF 한계 60 MPa, 머리 Ø8.5 / 구멍 Ø5.5)']['좌면 SF']
w = g['국부 벽 가정 폭']

c = parts['P_M08_TUBE_BRKT_U6']
if '_이전(v2.31.2, DP-4)' not in c:
    c['_이전(v2.31.2, DP-4)'] = {k: c[k] for k in ('case', 'fixed', 'contact', 'load', 'status', 'step', 'version')}
    c['_이전(v2.31.2, DP-4)']['바꾼 이유'] = ('디테일링 끝 범위 회귀의 동작 문제(받침이 J_U4_X 5~15에서 고정 관을 가로지름) -> 받침을 선반 윗면 미끄럼 안내로 다시 그림 '
                                        '— 설계 변경(해석 모델 선택을 바꾼 것이 아님). 옛 표 식 3개를 새 형상에 푼 값 %s(층간 30), 새 국부 벽 식을 옛 형상에 푼 값 %s' % (
                                            mis['옛 표 식 3개만(층간 30으로 한데)'], g['새 국부 식을 옛 형상에(벽 5.75)']['SF(층간 30)']))
c['case'] = 'cases/detail_REG_handcalc.py'
c['fixed'] = ('v2.33.3: ㄴ 단면을 X로 32 민 한 덩어리(PET-CF, 층 XY). 발 X -226~-194 · Y -6~26.5 · Z 250~258(t8)이 블록 P_RX19_BLOCK_밀링 선반 윗면(Z 250)에 얹히고 '
              'CB5-16_M08_PX :4 · :5(X -218 · -202, Y 20.5, 축 -Z, 선반 M5 관통 탭 물림 8.0)로 눌림. 받침점: +Z 당김 = 발 -Y 끝 Y -6(보수 = 머리 -Y 끝 Y 16.25), '
              '+Y 당김 = 세움 +Y 끝 Y 38, X 당김 = 발 X 끝. 자리는 J_U4_X 0(캐리지와 같이 -X로 0~95 움직임)')
c['contact'] = ('세움 Y 26.5~38 · Z 250~270의 Ø7.0 구멍(축 X, Y 32 · Z 262, 입구 C0.5)에 고정 관 TU0604_M08P_U6 1줄이 틈 0.5로 지나며 미끄러짐. '
                '구멍 벽 -Y 2.0 · +Y 2.5 · 지붕 4.5 · 바닥 8.5(선반까지 속 참). 관이 벽을 미는 자리는 구멍 어귀(유효 폭 = 관 지름 6 + 벽 두께)')
c['load'] = ('운전: 압력 펴짐 6.3 N(0.5 MPa x Ø4) + 관 몫 30 g x 3 g = 7.18 N(표 그대로 — 지금은 곧은 구간이라 보수). 오조작: 관 1줄 손 당김 50 N(임시, D-38 전) — '
             '±Y · +Z(구멍 벽 국부 굽힘, 발 볼트 줄, 세움 뿌리) · X(미끄럼 방향, 관이 걸렸을 때) 가운데 불리한 쪽')
c['criteria'] = {'value': '운전 SF 3, 오조작 SF 2(PET-CF 항복 60 · 층간 0.5배 30 MPa, E 5 GPa — handcalc 표 · DP-3 · DP-4와 같은 가정). SF < 1.2 = 동작. 좌면 한계 60 MPa -> 조임 1.5 N·m',
                 'source': '요구서 6-1(M-09 기본값), M-05 "층을 가로질러 당기면 해석 SF를 층 방향 강도로 본다"'}
c['status'] = HEAD + ('지배 = 관 구멍 -Y 벽 2.0 국부 굽힘(-Y 당김, 층간): 오조작 %s · 운전 %s. 가정 폭: 폭 6이면 %s, 위 끝 핀이면 %s, 둘 다면 %s, 고르게(32) %s. '
                      '발 볼트 줄 %s · 세움 뿌리 %s · +Y 벽 %s · +Z 지붕-벽 %s. 볼트 당김 %s N/개(보수 %s), 분리 %s, 암나사 전단 %s, '
                      '좌면 1.5 N·m %s(4.5 N·m %s — 안 됨) -> 조임 1.5 N·m + 나사 고정제 유지. 전(DP-4 형상) 오조작 %s' % (
                          mis['지배'][1], run['지배'][1], w['폭 6'], w['위 끝 핀'], w['둘 다(가장 불리)'], w['고르게(폭 32)'],
                          mis['자리별 SF']['발 볼트 줄'], mis['자리별 SF']['세움 뿌리'], mis['자리별 SF']['+Y 벽 2.5(+Y 당김, 층간)'],
                          mis['자리별 SF']['+Z 당김: 지붕 끝 모멘트 + 당김이 -Y 벽 2.0에(층간)'],
                          mis['볼트 당김 N/개']['+Z 받침점 발 끝(Y -6)'], mis['볼트 당김 N/개']['+Z 받침점 머리 끝(Y 16.25, 보수)'],
                          [v for k, v in hb.items() if k.startswith('오조작 handcalc')][0]['sf_operating']['분리(예압/외력)'],
                          [v for k, v in hb.items() if k.startswith('오조작 handcalc')][0]['sf_operating']['암나사 전단'],
                          seat['1.5 N·m'], seat['4.5 N·m'], g['전(v2.31.2~v2.33.2, DP-4 값)']['오조작 층간 SF']))
c['step'] = 'tools/out/detail/REG/stepout/P_M08_TUBE_BRKT_U6.step'
c['version'] = 'v2.33.3'

c = parts['P_RX19_BLOCK_밀링']
tag = ' | REG(v2.33.3): '
base = c['status'].split(tag)[0]
jm, jr = b['판정(새 탭 단면, 보수 띠)']['오조작(필요 2)'], b['판정(새 탭 단면, 보수 띠)']['운전(필요 3)']
c['status'] = base + tag + ('-X 끝 U6 받침 턱(X -330~-318 · Y ±16 · Z 226~236) · 옛 M5 탭 2 걷음(힘 길 아님), 선반 t14에 M5 관통 탭 2(X -218 · -202, Y 20.5 — 관 안내 CB5-16 x2, 물림 8.0). '
                            '그 밖 원통 24 · 평면 같음(STEP 전 · 후 차이). 새 탭 단면: 기둥 + 다리 모멘트(오조작 %s · 운전 %s N·mm)가 모두 탭 줄 띠 42(3t)를 지난다고 본 보수 모델에서 '
                            '구멍 2 뺀 단면 오조작 %s · 운전 %s(탭 전 %s · %s), SF 2가 되는 띠 폭 %s. 넓게(105) 오조작 %s. 조임 암나사 전단 3.68(1.5 N·m). '
                            '기둥 오조작 1.71(FEA-07 보류, C-55)은 그대로. 손계산 fea/results/detail_REG_handcalc.json. FEA 못 함(D-16)' % (
                                b['선반 가운데면(Z 243) 둘레 모멘트 N·mm']['오조작'], b['선반 가운데면(Z 243) 둘레 모멘트 N·mm']['운전'], jm[0], jr[0],
                                b['판정(새 탭 단면, 보수 띠)']['탭 넣기 전 같은 모델'][0], b['판정(새 탭 단면, 보수 띠)']['탭 넣기 전 같은 모델'][1],
                                b['SF 2가 되는 띠 폭 mm(구멍 2 뺀 단면, 오조작)'], b['넓게(몸 앞 선반 전 폭 105) — 오조작']['구멍 2 뺌 MPa · SF'][1]))
c['step'] = 'tools/out/detail/REG/stepout/P_RX19_BLOCK_밀링.step'
c['version'] = 'v2.33.3'
c['note_detail_REG'] = HEAD + '케이스 cases/detail_REG_handcalc.py(선반 새 탭 단면) — 고정 · 접촉 · 하중 표는 mech_RX-19 그대로'
json.dump(m, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('models.json 줄 수', len(parts)); print(parts['P_M08_TUBE_BRKT_U6']['status']); print(parts['P_RX19_BLOCK_밀링']['status'].split(tag)[1])
