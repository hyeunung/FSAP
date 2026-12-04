# -*- coding: utf-8 -*-
"""fea/models.json — 디테일링 DP-5(v2.32.0).
 - P_M03_GCOV_SM · P_M03_GCOV_RBRKT_SM · P_M03_CAR_PLATE: 고정 · 접촉 · 하중의 뜻은 그대로, 자리 좌표 · status · step · version만 지금 형상으로
 - P_M03_IDLER_SHAFT: 모델 바꿈(model_change + _old) — 조임 길이가 축 전체가 됨
 - P_M03_IDLER_SPACER: 새 줄(새 부품)
 - P_M03_CHAIN_ARM: 하중 한 줄 더함(model_change + _old) — 탭 귀로 관 브래킷 팔이 실제로 물림
 - P_M03_IDLER_WASHER_I·O · P_M08_TUBE_FIXTURES(…): 메모 note_detail_DP-5 한 줄
다시 돌려도 같은 결과(같은 키를 덮어씀). 실행: python -X utf8 -B fea/cases/detail_DP-5_models_update.py"""
import json
ROOT = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP'
P = ROOT + '/fea/models.json'
R = json.load(open(ROOT + '/fea/results/detail_DP-5_handcalc.json', encoding='utf-8'))
m = json.load(open(P, encoding='utf-8')); parts = m['parts']
HEAD = '2026-11-29 DP-5(v2.32.0, 서명 1b901cbc1b3040f2) 손계산 fea/results/detail_DP-5_handcalc.json · 형상 detail_DP-5_stepgeo.json. FEA 못 함 — 환경 없음(D-16). '
STEP = 'tools/out/detail/DP-5/stepout/'

# ---- 받침
r = R['P_M03_GCOV_RBRKT_SM']; o = r['오조작 손 100 N 아래(Y 105, 손 폭 100, 받침점 다리 뒤끝 Y 150)']
c = parts['P_M03_GCOV_RBRKT_SM']
c['fixed'] = 'v2.32.0(t2 R2): 밑 다리(Y 114~150 · Z 248~250)가 보 밑면 Z 250에 CB5-12 x7(Y 140, X 피치 280). 아래 하중은 다리 뒤끝 Y 150, 위 하중은 세운 판 쪽 Y 116이 받침점'
c['contact'] = '윗 날개(Y 99~116 · Z 259~261)에 솔 B4 홀더 CB5-12 x9(Y 105, 홀더 M5 탭)'
c['load'] = '자중 x 3 g(받침 0.546 + B4 0.655 + 볼트 0.02 kg = 35.9 N). 오조작 손 100 N 아래/위 B4 홀더(Y 105), 폭 100'
c['status'] = HEAD + ('t3 -> t2. 오조작 다리 볼트 줄 순단면 %s MPa SF %s(필요 2, 옛 t3 6.48) · 굽힘 안쪽 겉면(굽은 보 1.288배) %s · 운전 %s. '
                      '손 폭 100은 T-stub 유효 길이 4m + 1.25e = %s와 맞다(SF 2가 되는 폭 %s). 볼트 당김 473 N — 조임 암나사 전단 1.54(4.5 N·m)' % (
                          o['sigma MPa'], o['SF'], o['아래 굽힘 안쪽 겉면 MPa · SF'][1], r['운전 자중 3 g']['SF'],
                          r['손 폭 가정 대조']['T-stub 유효 길이 4m + 1.25e (m, e)'][0], r['손 폭 가정 대조']['SF 2가 되는 손 폭(총) mm']))
c['step'] = STEP + 'P_M03_GCOV_RBRKT_SM.step'; c['version'] = 'v2.32.0'

# ---- 덮개
r = R['P_M03_GCOV_SM']; cs = r['앞 C단면(창 길이 1500 단순 지지, 손 100 N 가운데)']['순단면(너트 구멍 Ø6.4)']
c = parts['P_M03_GCOV_SM']
c['case'] = c['case'].split(' · cases/detail_DP-5')[0] + ' · cases/detail_DP-5_handcalc.py (v2.32.0)'
c['fixed'] = '뒤 날개(Y 118~120 · Z 468~520)가 보 P_M07_BEAM 앞면에 CB5-12 x7(Z 500, 피치 280, 받침점 날개 밑 굽힘 Z 468). 양 끝 닫힌 윗판이 브래킷 윗면에 얹힘(손계산에서는 무시, 보수) — 그대로'
c['contact'] = ('v2.32.0: 솔 B1·B2 홀더가 윗판 윗면(Z 468)에 얹힘 — CB5-20 x18이 위에서 홀더 Ø5.3 관통 -> 윗판 Ø6.4 -> 윗판 밑 클린칭 너트 M5(STEP대기_NFPS-M5-1, SUS304, 물림 4, 토크 1.2 N·m 임시). '
                'B3(앞벽 CB5-12 x9, Z 297). 움직이는 부품과는 솔 털만(기준선)')
c['load'] = ('자중 x 3 g(덮개 2.951 + B1·B2·B3 + 볼트 = 4.95 kg). 오조작 손 100 N: 앞벽 수평(+Y) 창 가운데(앞 C단면 스팬 1,500 단순 지지) · 앞벽 국부 판(외팔 169) · 윗판 앞끝 아래 / '
             '체결 예압 1,200 N(M5 1.2 N·m, K 0.2), 솔 토막 손 들어 올림 100 N을 볼트 1개가 다 받음(+토막 무게 3 g), 털 끌림 ≤ 20 N(임시). '
             '앞 C단면 = 앞벽 Z 286~466 · 윗 띠 Y 27~49.25 · 립 Y 47.25~49.25 Z 455~466 · 밑 날개 Y 29~37, 윗 띠 구멍 Ø6.4(Y 35.05~41.45) 순단면')
c['status'] = HEAD + ('립 28 -> 13 · 앞벽 +4 · 너트 구멍 Ø6.4. C단면 손 수평 순단면 SF %s(옛 4.28, Iz 15,399 -> %s) · 손 아래 %s · 처짐 Y %s mm. 앞벽 국부 판 2.10(그대로, +10 %% 안 — FEA 대기). '
                      '윗 볼트 M5 1.2 N·m: 조임 암나사 전단 2.42 · 너트 몸 받침 %s · 머리 받침 %s(옛 M4 1.55 · 2.60 · 2.25). M5 너트 회전 강도는 카탈로그 값 없음(D-230 계열)' % (
                          cs['손 수평(Y) MPa · SF'][1], cs['Iz mm4'], cs['손 아래(Z) MPa · SF'][1], cs['처짐 Y · Z mm'][0],
                          r['너트 몸 받침(Ø8.7 - 구멍 Ø6.4, 1.2 N·m)']['SF(항복 160 보수)'], r['머리 받침(홀더 A5052 임시, Ø8.5 - Ø5.3, 1.2 N·m)']['SF(항복 160 보수)']))
c['step'] = STEP + 'P_M03_GCOV_SM.step'; c['version'] = 'v2.32.0'

# ---- 대차판
r = R['P_M03_CAR_PLATE']
parts['P_M03_CAR_PLATE']['note_detail_DP-5'] = HEAD + (
    'MGP 볼트 4자리(X -1937 · -1903, Z 197 · 241)에 좌면 Ø11 깊이 1.5(Y 90.5~92, 머리 밑 살 10.5). 지배 단면(Z 279)은 그대로 30.5, 좌면 줄 단면 Z 241은 %s(I 순/총 %s). '
    'CB6-20_M03_CAR 물림 7.75 -> 9.24: 조임 암나사 전단 1.28 -> %s(6 N·m). t12 과사양(FEA-22)은 그대로' % (
        r['좌면 줄 단면(Z 241, 구멍 Ø6.6 x2 + 좌면 Ø11 x2)']['운전 SF(지배 단면 Z 279의 30.5에서 환산)'], r['좌면 줄 단면(Z 241, 구멍 Ø6.6 x2 + 좌면 Ø11 x2)']['I 순/총'],
        r['CB6-20_M03_CAR x4 -> MGPM25 몸(물림 9.24, 6 N·m)']['운전']['sf_tightening']['조임 암나사 전단']))

# ---- 아이들러 축 · 사이 고리
r = R['P_M03_IDLER_SHAFT']; o = r['조임 4.5 N·m']
c = parts['P_M03_IDLER_SHAFT']
if '_old' not in c:
    c['_old'] = {'fixed': c['fixed'], 'contact': c['contact'], 'load': c['load'], 'case': c['case'],
                 'note': '옛 모델(v2.30.6까지): 어깨 Ø14가 웨브 뒷면에 닿고 앞에서 CB5로 조임 — 예압은 웨브 두께 구간만 지남. Y 97 속 빈 단면 굽힘만 판정(mech_MOT-01 11.14 / 8.06)'}
c['case'] = 'cases/detail_DP-5_handcalc.py (옛 cases/mech_M03_handcalc.py · mech_MOT-01_handcalc.py)'
c['fixed'] = ('v2.32.0: 축 Ø10 Y 90.5~115 + 턱 Ø13 Y 115~118 한 덩어리, 앞 M5 탭(밑구멍 Y 90.5~102.5). 앞에서 CB5-12 하나가 바깥 와셔(Y 87~90) · 웨브 t4(Y 90~94, 구멍 Ø10.5) · '
              '사이 고리 Ø14/Ø10(Y 94~97) · 6200ZZ 안쪽 고리 2(Y 97~115)를 턱까지 한 줄로 조인다(예압이 축 Y 90.5~115를 지남)')
c['contact'] = '6200ZZ x2(Y 97~115) 안쪽 고리 면(구매 STEP: 모따기 r 0.6 -> 맞댐 Ø11.2~15.6). 고리 ↔ 웨브 맞댐 Ø10.5~14. 닫힌 이음으로 봄(열림 비를 같이 냄)'
c['load'] = '벨트: 운전 축 하중 300 N, 오조작 414.7 N(mech_MOT-01, 벨트 중심 Y 106.5 — 웨브 뒷면에서 12.5). 예압 = CB5-12 조임 4.5 N·m(K 0.2) 4.5 kN, 4.0 · 5.0 N·m도 같이'
c['criteria'] = {'value': '운전 SF 3, 오조작 SF 2(S45C 345). 조임 맞댐 면은 handcalc 조임 좌면과 같이 한계 면압(S45C 630 · SUS304 400) SF ≥ 1, 항복 기준 값은 기록. 처짐 6-2 미정(D-08)',
                 'source': '요구서 6-1(M-09 기본값), handcalc.py 조임 좌면'}
c['model_change'] = ('2026-11-29 DP-5: 안 와셔 · 접시 볼트를 없애고 턱을 한 덩어리로 내면서 조임 길이가 웨브 두께(4)에서 축 전체(24.5)로 바뀌었다. 예압 인장이 속 빈 단면(Ø10/Ø5, 58.9 mm²)을 지나므로 '
                     '굽힘만 보던 옛 모델로는 부족하다. 새 모델 = 예압 인장 + 닫힌 이음(축 + 사이 고리 합성 I 1,855) 굽힘, 이음 열림 비(Ø14/Ø10.5 맞댐)를 같이 낸다. '
                     '옛 모델을 같은 형상에 풀면 운전 %s · 오조작 %s(옛 결과와 같음 — Y 97 단면이 그대로)' % (
                         r['옛 모델을 새 형상에(Y 97 속 빈 Ø10/Ø5 굽힘)']['운전'], r['옛 모델을 새 형상에(Y 97 속 빈 Ø10/Ø5 굽힘)']['오조작']))
c['status'] = HEAD + ('4.5 N·m: 운전 %s(열림 비 %s) · 오조작 %s(열림 비 %s), 이음이 열렸다고 본 한계(축 혼자) 운전 %s · 오조작 %s. 턱 Ø13 맞댐 면 %s MPa — 한계 면압 기준 %s, 항복 기준 %s(디테일). 볼트 물림 8.5 조임 암나사 전단 2.30' % (
    o['운전']['닫힌 이음(합성) MPa · SF'][1], o['운전']['열림 비(열림 모멘트 / M)'], o['오조작']['닫힌 이음(합성) MPa · SF'][1], o['오조작']['열림 비(열림 모멘트 / M)'],
    o['운전']['축 혼자(이음이 열렸다고 본 한계) MPa · SF'][1], o['오조작']['축 혼자(이음이 열렸다고 본 한계) MPa · SF'][1],
    o['턱 Ø13 ↔ 안쪽 고리 면(Ø11.2~13) MPa · 항복 345 기준 · 한계 면압 630 기준'][0], o['턱 Ø13 ↔ 안쪽 고리 면(Ø11.2~13) MPa · 항복 345 기준 · 한계 면압 630 기준'][2],
    o['턱 Ø13 ↔ 안쪽 고리 면(Ø11.2~13) MPa · 항복 345 기준 · 한계 면압 630 기준'][1]))
c['step'] = STEP + 'P_M03_IDLER_SHAFT.step'; c['version'] = 'v2.32.0'
kS = '사이 고리 ↔ 안쪽 고리 면(Ø11.2~14) MPa · 항복 205 기준 · 한계 면압 400 기준'
parts['P_M03_IDLER_SPACER'] = {
    'case': 'cases/detail_DP-5_handcalc.py',
    'fixed': '웨브 뒷면(Y 94, 구멍 Ø10.5)과 6200ZZ 안쪽 고리 면(Y 97) 사이에 끼임. 바깥 Ø14 · 안 Ø10 · 두께 3(SUS304 선반)',
    'contact': '웨브 쪽 맞댐 Ø10.5~14, 안쪽 고리 쪽 맞댐 Ø11.2~14(모따기 r 0.6), 축 Ø10에 헐겁게',
    'load': 'CB5-12 예압 4.5 kN(4.5 N·m, K 0.2) 압축 + 벨트 모멘트(닫힌 이음)',
    'criteria': {'value': '운전 SF 3(SUS304 205) 몸 압축. 맞댐 면은 한계 면압 400 SF ≥ 1, 항복 기준 값은 기록', 'source': '요구서 6-1(M-09 기본값), handcalc.py 조임 좌면'},
    'status': HEAD + '새 부품. 몸 압축 %s MPa SF %s, 웨브 맞댐 %s, 안쪽 고리 맞댐 %s MPa — 한계 면압 기준 %s, 항복 기준 %s(디테일: 바깥 Ø15면 3.56, S45C면 4.25)' % (
        o['사이 고리 몸 압축(Ø14/Ø10) MPa · SF'][0], o['사이 고리 몸 압축(Ø14/Ø10) MPa · SF'][1], o['사이 고리 ↔ 웨브(Ø10.5~14) MPa · 항복 기준'][1], o[kS][0], o[kS][2], o[kS][1]),
    'step': STEP + 'P_M03_IDLER_SPACER.step', 'version': 'v2.32.0'}
parts['P_M03_IDLER_WASHER_I·O']['note_detail_DP-5'] = HEAD + 'P_M03_IDLER_WASHER_I는 없어졌다(축 턱 Ø13 한 덩어리). 바깥 와셔 P_M03_IDLER_WASHER_O는 형상 · 좌면 그대로(36.7 MPa, 4 kN)'

# ---- 체인 팔
r = R['P_M03_CHAIN_ARM']; n = r['새 하중(관 손 당김 50 N)']; old = r['옛 모델을 새 형상에']; ear = r['탭 귀 · 탭']
k1 = [k for k in n if k.startswith('팔 1 관을 Y로')][0]; k2 = '팔 2 관을 Z로 50 N — 웨브 릴리프 순폭 34'
c = parts['P_M03_CHAIN_ARM']
if '_old' not in c:
    c['_old'] = {'load': c['load'], 'contact': c['contact'], 'case': c['case'], 'note': '옛 모델(v2.31.3까지): 체인 무게 3 g + X 관성만. 관 브래킷 팔은 나사 짝이 없어 물려 있지 않았다'}
c['case'] = 'cases/detail_DP-5_handcalc.py (옛 cases/mech_M03_handcalc.py)'
c['contact'] = ('체인 가동 끝 (-1937.5, 236.5, 845). v2.32.0: 탭 귀 1(X -1950~-1947 · Y 83~102 · Z 600~648, M5 탭 Y 94 · Z 612/636)에 P_M08_TUBE_BRKT_ARM_1, '
                '탭 귀 2(Y 138~182 · Z 800~845, M5 탭 Y 146/174 · Z 818)에 P_M08_TUBE_BRKT_ARM_2가 CB5-16 x2씩으로 물림. 굽힘 끝 릴리프 3 x 6 x4(웨브 Z 597~600 · 648~651, 윗판 Y 135~138 · 182~185 — 순폭 34)')
c['load'] = c['_old']['load'] + (' / v2.32.0 더함: 관 고정품 표의 오조작 — 관 1줄 손 당김 50 N(임시, D-38 전)을 팔 1 먼 관 구멍(X -1979, Y 56, Z 620) 또는 팔 2 먼 관 구멍(X -1979, Y 160, Z 808)에 '
                               'X · Y · Z 가운데 불리한 방향으로, 체인 끝 무게 1 g와 같이(멈춘 기계에서 손). 3 g 합은 보수 값으로 같이 적음')
c['model_change'] = ('2026-11-29 DP-5: 탭 귀 2개와 M5 탭 4개로 관 브래킷 팔이 실제로 체인 팔에 물렸다(전에는 볼트 4개가 나사 짝 없음). 관 고정품 표(P_M08_TUBE_FIXTURES)가 받침 면을 "체인 팔 X-1950"으로 두고 '
                     '관 손 당김 50 N을 걸어 왔으므로 같은 힘이 체인 팔 웨브로 들어간다 — 하중 한 줄을 더했다. 옛 모델(체인 3 g + X 관성)을 같은 형상에 풀면 '
                     '밑동 운전 %s · 오조작 %s(그대로), 웨브 릴리프 순단면 운전 %s · 오조작 %s' % (
                         old['운전']['밑동 Z 423 vm · SF'][1], old['오조작']['밑동 Z 423 vm · SF'][1],
                         old['운전']['웨브 릴리프 Z 597(순폭 34) sigma · tau · vm · SF'][3], old['오조작']['웨브 릴리프 Z 597(순폭 34) sigma · tau · vm · SF'][3]))
c['status'] = HEAD + ('새 하중: 팔 1 관 Y 50 N + 체인 1 g 웨브 밑동(약축 굽힘, 팔 197) %s MPa SF %s(손만 %s, 3 g %s) — 필요 2 미달, 1.2 아래. 소성 모멘트 비 %s, 팔 자리 처짐 %s mm. '
                      '팔 2 관 Z 50 N 릴리프 %s. 고침안 t5: %s(굽힘 안쪽 겉면 %s), t4 %s. 귀 볼트 줄 %s. M5 탭 물림 3.0: 1.5 N·m 조임 암나사 전단 %s, 뭉개지는 토크 %s N·m' % (
                          n[k1]['손 + 체인 1 g']['vm'], n[k1]['손 + 체인 1 g']['SF'], n[k1]['손만']['SF'], n[k1]['손 + 체인 3 g(보수)']['SF'],
                          n['밑동 소성 모멘트 / (손 + 체인 1 g) 모멘트'], n['팔 1 Y 50 N 처짐 mm(팔 자리 · 윗판 Z 845)'][0], n[k2]['손 + 체인 1 g']['SF'],
                          n['고침안(두께)']['t5']['손 + 체인 1 g vm · SF'][1], n['고침안(두께)']['t5']['굽힘 안쪽 겉면(R = t) SF'], n['고침안(두께)']['t4']['손 + 체인 1 g vm · SF'][1],
                          ear['귀 1 볼트 줄 순단면 MPa · SF'][1], ear['M5 탭(귀 t3, 물림 3.0, SUS304)']['1.5 N·m']['sf_tightening']['조임 암나사 전단'], ear['나사가 뭉개지는 조임 토크 N·m(K 0.2)']))
c['step'] = STEP + 'P_M03_CHAIN_ARM.step'; c['version'] = 'v2.32.0'

# ---- 관 고정품(PET-CF)
t = R['관 브래킷(PET-CF)']
parts['P_M08_TUBE_FIXTURES(RISER·SO·KDM·CAR·ARM·U6·COMB_ML·CLAMP_F/L)']['note_detail_DP-5'] = HEAD + (
    'ARM_1 · ARM_2 · CLAMP_CAR 재질 A5052 -> PET-CF(기준값 항복 60 · 층간 30 · 한계 면압 60, DP-3과 같은 가정). ARM_1 볼트 구멍 Y 92 -> 94, ARM_2 관 구멍 Z 808 · 828. 고정 · 하중 그대로. '
    '오조작 층간 기준: ARM_1 귀 볼트 줄 %s(판 뿌리 %s) · ARM_2 %s · CLAMP_CAR %s. 머리 좌면 6개: 4.5 N·m 0.44 -> 1.5 N·m 지정 1.32(PET-CF 좌면 볼트 43 + 6 = 49). '
    '받침 면 "체인 팔 X-1950"은 P_M03_CHAIN_ARM 탭 귀로 실제 형상이 됐다 — 체인 팔 쪽 판정은 그 줄' % (
        t['P_M08_TUBE_BRKT_ARM_1']['귀 볼트 줄 순단면(-X 당김, 받침점 Y 100) MPa · 층간 SF · 항복 SF'][1], t['P_M08_TUBE_BRKT_ARM_1']['판 뿌리(Z 하중, 팔 40) MPa · 층간 SF · 항복 SF'][1],
        t['P_M08_TUBE_BRKT_ARM_2']['판 뿌리(Y 하중, 팔 40) MPa · 층간 SF · 항복 SF'][1], t['P_M08_TUBE_CLAMP_CAR(형상 그대로)']['귀 면 Y 80 단면(Z 하중, 팔 32) MPa · 층간 SF · 항복 SF'][1]))

json.dump(m, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('parts', len(parts))
for k in ('P_M03_GCOV_RBRKT_SM', 'P_M03_GCOV_SM', 'P_M03_IDLER_SHAFT', 'P_M03_IDLER_SPACER', 'P_M03_CHAIN_ARM'):
    print(k, '|', parts[k]['status'][len(HEAD):][:300])
