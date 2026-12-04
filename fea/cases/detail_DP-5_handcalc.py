# -*- coding: utf-8 -*-
"""DP-5 해석부 손계산(v2.32.0) — U5 덮개 · 대차 · 아이들러. FEA 못 함 — 환경 없음(D-16). CAD 안 씀.
입력: fea/results/detail_DP-5_stepgeo.json(바뀐 STEP 8 + 그대로인 3), tools/out/signatures.json(v2.32.0, 해시 1b901cbc1b3040f2),
      앞 결과 fea/results/mech_M03_handcalc.json(체인 팔 · 볼트 하중) · mech_MOT-01_handcalc.json(벨트 힘) · mech_RX-05_handcalc.json · mech_RX-05_v1_handcalc.json(덮개 · 받침 옛 형상 값)
하중 · 고정 · 접촉: fea/models.json 표 그대로. 표에서 달라진 것 둘(이유는 보고서 0절):
  (1) 아이들러 축 — 조임 길이 바뀌어 예압이 축 전체(Y 90.5~115)를 지난다. 닫힌 이음(축 + 사이 고리 합성)으로 보고 이음 열림 비를 같이 낸다. 옛 모델(Y 97 속 빈 단면 굽힘만)도 같은 형상에 푼다.
  (2) 체인 팔 — 탭 귀로 관 브래킷 팔이 실제로 물렸다. 관 고정품 표의 오조작(관 1줄 손 당김 50 N, 가장 먼 관 구멍, 불리한 방향)을 체인 팔 웨브 · 귀에도 건다. 옛 모델(체인 무게 + X 관성)도 같은 형상(릴리프 순단면 포함)에 푼다.
판정(요구서 6-1 = M-09 기본값): 운전 SF 3, 오조작 SF 2, SF < 1.2 = 영구 변형(동작). 과사양 = 지배하는 경우의 SF가 필요치의 3배 이상.
실행: python -X utf8 -B fea/cases/detail_DP-5_handcalc.py -> fea/results/detail_DP-5_handcalc.json"""
import json, math, sys
ROOT = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP'
sys.path.insert(0, 'C:/Users/hyeun/OneDrive/Documents/workspace/MechDesign_Engine/engine/tools')
import handcalc as hc
GEO = json.load(open(ROOT + '/fea/results/detail_DP-5_stepgeo.json', encoding='utf-8'))
SIG = json.load(open(ROOT + '/tools/out/signatures.json', encoding='utf-8'))
assert SIG['doc'].replace('\\', '/').endswith('FSAP_v2.32.0.sc') and SIG['doc_hash'] == '1b901cbc1b3040f2', (SIG['doc'], SIG['doc_hash'])
PARTS = SIG['parts']
M03 = json.load(open(ROOT + '/fea/results/mech_M03_handcalc.json', encoding='utf-8'))
MOT = json.load(open(ROOT + '/fea/results/mech_MOT-01_handcalc.json', encoding='utf-8'))
RX05 = json.load(open(ROOT + '/fea/results/mech_RX-05_handcalc.json', encoding='utf-8'))
RX05V1 = json.load(open(ROOT + '/fea/results/mech_RX-05_v1_handcalc.json', encoding='utf-8'))

g = 9.81
RP_COV, E_AL = 160.0, 69000.0            # A5052-H32 보수값(models.json 덮개 · 받침 기준값 그대로)
SY_SUS, E_SUS, G_SUS = 205.0, 193000.0, 77000.0
SY_S45C = 345.0
SY_AL = 195.0
SY_PET, SY_PET_LAYER, PG_PET = 60.0, 30.0, 60.0      # PET-CF 항복 · 층간 0.5배(DP-3 · DP-4와 같은 가정) · 한계 면압
NEED_RUN, NEED_MIS = 3.0, 2.0
F_TUBE = 50.0                              # 관 1줄 손 당김(임시, D-38 전) — models.json 관 고정품 표
R = {'_doc': SIG['doc'].replace('\\', '/'), '_doc_hash': SIG['doc_hash'],
     '_assume': {'덮개 · 받침 A5052-H32 항복(보수)': RP_COV, 'SUS304 · S45C · A5052 항복': [SY_SUS, SY_S45C, SY_AL], 'PET-CF 항복 · 층간 · 한계 면압': [SY_PET, SY_PET_LAYER, PG_PET],
                 '손 오조작 N(덮개 · 받침)': 100.0, '관 1줄 손 당김 N(임시, D-38 전)': F_TUBE, '무게 배수(운전)': 3,
                 '조임 N·m(K 0.2) M5 강 · 알루미늄 좌면 / PET-CF 좌면 / 클린칭 너트 / M6 MGP 몸 / M6 MGP 끝판': [4.5, 1.5, 1.2, 6.0, 8.0],
                 '6200ZZ 안쪽 고리 모따기 r(구매 STEP 토러스 R5.6 · r0.6)': 0.6}}
JUDGE = []


def sf(s, sy): return round(sy / s, 2) if s > 0 else None


def sig(key):
    hit = [v for k, v in PARTS.items() if k.endswith('/' + key) or k == key]
    assert len(hit) == 1, (key, len(hit)); return hit[0]


def cyl(part, axis, r, which='new'):
    return [c for c in GEO[part][which]['cyl'] if c['axis'] == axis and abs(c['r'] - r) < 1e-6]


def planes(part, axis):
    return sorted(v for a, v in GEO[part]['planes_new'] if a == axis)


def verdict(v, need):
    if need == 1.0: return '됨' if v >= 1.0 else '미달(조임)'          # 조임(예압) 항목: handcalc 기준 SF ≥ 1
    if v < 1.2: return '동작(영구 변형, SF < 1.2)'
    if v < need: return '미달'
    if v < 1.1 * need: return '됨(기준 +10 % 안 — FEA 확인 대상, 환경 없음 D-16)'
    if v >= 3 * need: return '됨(과사양 note)'
    return '됨'


def row(part, case, value, need, note=''):
    JUDGE.append({'부품': part, '경우': case, 'SF': value, '필요': need, '판정': verdict(value, need), 'note': note})


def ki_rect(ri, t):
    """굽은 보(사각 단면) 안쪽 겉면 응력 / 곧은 보 응력(Winkler). detail_DP-4_handcalc.py와 같은 식."""
    ro, rc = ri + t, ri + t / 2.0
    rn = t / math.log(ro / ri); e = rc - rn
    return ((rn - ri) / (t * e * ri)) / (6.0 / t ** 2)


def vm(s, tau): return math.sqrt(s * s + 3 * tau * tau)


def csec(rects):
    A = sum((y1 - y0) * (z1 - z0) for y0, y1, z0, z1 in rects)
    yc = sum((y1 - y0) * (z1 - z0) * (y0 + y1) / 2 for y0, y1, z0, z1 in rects) / A
    zc = sum((y1 - y0) * (z1 - z0) * (z0 + z1) / 2 for y0, y1, z0, z1 in rects) / A
    Iz = sum((z1 - z0) * (y1 - y0) ** 3 / 12 + (y1 - y0) * (z1 - z0) * ((y0 + y1) / 2 - yc) ** 2 for y0, y1, z0, z1 in rects)
    Iy = sum((y1 - y0) * (z1 - z0) ** 3 / 12 + (y1 - y0) * (z1 - z0) * ((z0 + z1) / 2 - zc) ** 2 for y0, y1, z0, z1 in rects)
    return A, yc, zc, Iz, Iy


KI = ki_rect(2.0, 2.0)                    # 안쪽 R = t -> 1.288
R['_assume']['굽은 보 계수(안쪽 R = t)'] = round(KI, 3)

# ================================================================== 1) 받침 P_M03_GCOV_RBRKT_SM (A5052 t3 -> t2, 판금)
P = 'P_M03_GCOV_RBRKT_SM'
bb = GEO[P]['new']['bbox']; py, pz = planes(P, 'Y'), planes(P, 'Z')
t = pz[1] - pz[0]                                                   # 다리 두께 Z 248~250
assert abs(t - 2.0) < 1e-6 and abs((pz[3] - pz[2]) - 2.0) < 1e-6 and abs((py[2] - py[1]) - 2.0) < 1e-6, (py, pz)
bend = cyl(P, 'X', 2.0); assert len(bend) == 2 and len(cyl(P, 'X', 4.0)) == 2
leg_holes = sorted(c['center'][0] for c in cyl(P, 'Z', 2.75) if abs(c['center'][1] - 140.0) < 1e-6)
fl_holes = sorted(c['center'][0] for c in cyl(P, 'Z', 2.75) if abs(c['center'][1] - 105.0) < 1e-6)
assert len(leg_holes) == 7 and len(fl_holes) == 9
pitch = leg_holes[1] - leg_holes[0]
y_load, y_bolt, y_heel = 105.0, 140.0, bb[1][1]                     # 105 · 140 · 150
y_riser_out, y_riser_in = py[1], py[2]                              # 114 · 116
y_bend_leg = max(c['center'][0] for c in bend)                      # 아래 굽힘 중심 Y 118(다리 평면이 시작)
y_bend_fl = min(c['center'][0] for c in bend)                       # 위 굽힘 중심 Y 112(윗 날개 평면이 끝)
F, b, dh = 100.0, 100.0, 5.5
T_dn = F * (y_heel - y_load) / (y_heel - y_bolt)
M_leg = F * (y_bolt - y_load)                                       # 볼트 줄 단면 모멘트(받침점 자리와 무관)
Z_net = (b - dh) * t ** 2 / 6; Z_g = b * t ** 2 / 6
s_leg = M_leg / Z_net
s_bl = KI * F * (y_bend_leg - y_load) / Z_g                         # 아래 굽힘 안쪽 겉면
s_bf = KI * F * (y_bend_fl - y_load) / Z_g                          # 위 굽힘 안쪽 겉면
m_t, e_t = y_bolt - y_riser_in - 0.8 * 2.0, y_heel - y_bolt         # T-stub 유효 길이 대조(4m + 1.25e)
leff = min(4 * m_t + 1.25 * e_t, 2 * math.pi * m_t)
b_sf2 = M_leg * 6 / (t ** 2 * RP_COV / NEED_MIS) + dh               # SF 2가 되는 손 폭(총)
m_b = sig(P)['mass'] / 1000 + 0.655 + 0.02                          # 받침 + B4 솔 + 볼트(mech_RX-05와 같은 묶음)
W3 = m_b * g * 3
s_w = (W3 * (y_bolt - 108.0)) / ((bb[0][1] - bb[0][0] - 7 * dh) * t ** 2 / 6)    # 무게중심 약 Y 108, 7볼트 줄 전체 폭
beam1 = hc.beam(t=t, b=b - dh, length=y_bolt - y_load, load=F, e=E_AL, sy=RP_COV, sf_min=NEED_MIS)
old_t3 = RX05['bracket_leg_hand_down']
R[P] = {'형상(STEP)': {'상자': bb, '두께': t, '세운 판 Y': [y_riser_out, y_riser_in], '굽힘 중심 (Y, Z) 안쪽 R2': [c['center'] for c in bend],
                      '다리 볼트 구멍 X(Y 140)': leg_holes, '윗 날개 구멍 X(Y 105)': fl_holes, '다리 볼트 피치': pitch, '서명 질량 g': sig(P)['mass']},
        '오조작 손 100 N 아래(Y 105, 손 폭 100, 받침점 다리 뒤끝 Y 150)': {
            '볼트 당김 N': round(T_dn, 1), '다리 볼트 줄 순단면 M N·mm': M_leg, 'sigma MPa': round(s_leg, 2), 'SF': sf(s_leg, RP_COV),
            '아래 굽힘 안쪽 겉면 MPa · SF': [round(s_bl, 2), sf(s_bl, RP_COV)], '위 굽힘 안쪽 겉면 MPa · SF': [round(s_bf, 2), sf(s_bf, RP_COV)],
            '처짐(볼트 줄 외팔 35) mm': beam1['deflection_mm'], 'handcalc.beam': {k: beam1[k] for k in ('stress_MPa', 'sf', 'thin', 'needs_fea')}},
        '손 폭 가정 대조': {'T-stub 유효 길이 4m + 1.25e (m, e)': [round(leff, 1), round(m_t, 1), e_t], 'SF 2가 되는 손 폭(총) mm': round(b_sf2, 1),
                        '볼트 피치 280 가운데에 손이 오면': '두 볼트가 반씩 — 볼트 바로 앞이 가장 불리'},
        '운전 자중 3 g': {'W3 N': round(W3, 1), 'sigma MPa': round(s_w, 2), 'SF': sf(s_w, RP_COV)},
        '옛 형상(t3) 값': {'SF': old_t3['SF'], 'sigma': old_t3['sigma_MPa']},
        '볼트 CB5-12 x7 -> 보 STKR400 t8(물림 8)': hc.calc(d=5, le=8, load=round(T_dn + W3 * 4.5 / 7, 1), torque=4.5, base='SS400', dw=8.5, dh=5.5, sf_min=NEED_MIS),
        '머리 좌면(받침 A5052 t2, 4.5 N·m)': round(210 * math.pi / 4 * (8.5 ** 2 - 5.5 ** 2) / 4500, 2)}
row(P, '오조작 손 100 N 아래 — 다리 볼트 줄 순단면', sf(s_leg, RP_COV), NEED_MIS, '완료 판정 "받침 손계산 SF ≥ 2". 옛 t3 6.48')
row(P, '운전 자중 3 g', sf(s_w, RP_COV), NEED_RUN, '지배는 오조작(2.88 / 2 = 1.44배) — 과사양 아님')

# ================================================================== 2) 덮개 P_M03_GCOV_SM (립 28 -> 13, 앞벽 +4, 너트 구멍 Ø6.4)
P = 'P_M03_GCOV_SM'
bb = GEO[P]['new']['bbox']; py, pz, px = planes(P, 'Y'), planes(P, 'Z'), planes(P, 'X')
for v in (27.0, 29.0, 37.0, 47.25, 49.25, 88.5): assert v in py, (v, py)
for v in (286.0, 288.0, 455.0, 466.0, 468.0): assert v in pz, (v, pz)
nut = cyl(P, 'Z', 3.2); front = [c for c in cyl(P, 'Y', 2.75) if abs(c['center'][1] - 297.0) < 1e-6]
assert len(nut) == 18 and len(front) == 9, (len(nut), len(front))
y_row = sorted(set(c['center'][1] for c in nut))                    # 38.25 · 95.75
gross = [(27, 29, 286, 466), (27, 49.25, 466, 468), (47.25, 49.25, 455, 466), (29, 37, 286, 288)]
net = [(27, 29, 286, 466), (27, y_row[0] - 3.2, 466, 468), (y_row[0] + 3.2, 49.25, 466, 468), (47.25, 49.25, 455, 466), (29, 37, 286, 288)]
L_win = -515.0 - (-2015.0); assert -2015.0 in px and -515.0 in px
Mh = 100.0 * L_win / 4
C = {}
for nm, rs in (('총단면', gross), ('순단면(너트 구멍 Ø6.4)', net)):
    A, yc, zc, Iz, Iy = csec(rs)
    cy = max(49.25 - yc, yc - 27); cz = max(468 - zc, zc - 286)
    C[nm] = {'A mm2': round(A, 1), 'yc': round(yc, 2), 'Iz mm4': round(Iz), 'Iy mm4': round(Iy),
             '손 수평(Y) MPa · SF': [round(Mh * cy / Iz, 2), sf(Mh * cy / Iz, RP_COV)], '손 아래(Z) MPa · SF': [round(Mh * cz / Iy, 2), sf(Mh * cz / Iy, RP_COV)],
             '처짐 Y · Z mm': [round(100 * L_win ** 3 / (48 * E_AL * Iz), 2), round(100 * L_win ** 3 / (48 * E_AL * Iy), 3)]}
A, yc, zc, Iz, Iy = csec(net)
w = (A * 2.68e-6 + 0.5786 / 1520 + 0.7864 / 1756) * g * 3
Mw = w * L_win ** 2 / 8; s_cw = Mw * max(468 - zc, zc - 286) / Iy
m_cov = sig(P)['mass'] / 1000 + 1.157 + 0.786 + 0.06
W3c = m_cov * g * 3
F_rear = 100.0 * (120 - 27) / (500 - 468) + W3c * 65 / (500 - 468) / 7
w_seg = (0.1769 + 0.0760) * g * 3 / 4
F_lift = 100.0 + w_seg * 4
TQ = 1.2
A_nut = math.pi / 4 * (8.7 ** 2 - 6.4 ** 2); A_head = math.pi / 4 * (8.5 ** 2 - 5.3 ** 2)
Fp = TQ * 1000 / (0.2 * 5)
top = {('%.1f N·m' % tq): hc.calc(d=5, le=4, load=round(F_lift, 1), torque=tq, base='SUS304', dw=8.5, dh=5.3, sf_min=NEED_RUN) for tq in (1.2, 1.5, 2.0, 4.5)}
R[P] = {'형상(STEP)': {'상자': bb, '앞벽 Z': [286, 466], '윗 띠 Y': [27, 49.25], '립 Y · Z': [[47.25, 49.25], [455, 466]], '창 X · Y': [[-2015, -515], [49.25, 88.5]],
                      '너트 구멍 Ø6.4 줄 Y': y_row, '앞 구멍 Ø5.5 Z': 297.0, '서명 질량 g': sig(P)['mass']},
        '앞 C단면(창 길이 1500 단순 지지, 손 100 N 가운데)': C,
        '옛 형상(립 28 · 구멍 Ø5.4) 순단면': {'손 수평 SF': round(RX05V1['C_front_net_hole_5.4']['SF_hand_Y'], 2), '손 아래 SF': round(RX05V1['C_front_net_hole_5.4']['SF'], 2),
                                       'Iz': round(RX05V1['C_front_net_hole_5.4']['Iz_mm4']), '처짐 Y mm': round(RX05V1['C_front_net_hole_5.4']['deflect_hand_Y_mm'], 2)},
        '운전 자중 3 g(앞 C단면)': {'sigma MPa': round(s_cw, 2), 'SF': sf(s_cw, RP_COV)},
        '앞벽 국부 판(손 수평, 외팔 169 = 윗 띠 ~ B3 볼트 줄 — 그대로)': {'홀더 무시 SF': RX05['wall_plate_no_holder']['SF'], '홀더 포함 SF': RX05['wall_plate_with_holder']['SF'],
                                                              'note': '앞벽 두께 · 볼트 줄 Z 297 · 윗 띠 Z 466 그대로라 값이 같다(벽 밑 끝만 Z 290 -> 286)'},
        '뒤 날개 CB5-12 x7(보 STKR400 물림 8, 그대로)': hc.calc(d=5, le=8, load=round(F_rear, 1), torque=4.5, base='SS400', dw=8.5, dh=5.5, sf_min=NEED_MIS),
        '윗 볼트 CB5-20 -> 클린칭 너트 M5(물림 4, SUS304) 들어 올림 %.1f N' % F_lift: {k: {'sf_operating': v['sf_operating'], 'sf_tightening': v['sf_tightening'], 'ok_except_1.5d': all(x >= 1 for x in v['sf_tightening'].values())} for k, v in top.items()},
        '너트 몸 받침(Ø8.7 - 구멍 Ø6.4, 1.2 N·m)': {'A mm2': round(A_nut, 1), 'sigma MPa': round((Fp + F_lift) / A_nut, 1), 'SF(항복 160 보수)': sf((Fp + F_lift) / A_nut, RP_COV)},
        '머리 받침(홀더 A5052 임시, Ø8.5 - Ø5.3, 1.2 N·m)': {'A mm2': round(A_head, 1), 'sigma MPa': round((Fp + F_lift) / A_head, 1), 'SF(항복 160 보수)': sf((Fp + F_lift) / A_head, RP_COV)},
        '너트 헛돎': {'조임 N·m': TQ, 'M5 회전 강도': '카탈로그 값 없음(STEP대기_NFPS-M5-1, D-230 계열) — SF 3이려면 3.6 N·m 이상이어야 한다. M4 값 2.3 N·m(임시)을 아래 한계로 보면 1.92 이상'},
        '토막 미끄럼(4볼트, mu 0.2, 털 끌림 20 N)': round(4 * Fp * 0.2 / 20.0, 1),
        '앞 · 밑 볼트 CB5-12 -> 홀더 M5 탭(물림 10, A5052 임시)': hc.calc(d=5, le=10, load=round(0.5786 * g * 3 / 9, 2), torque=4.5, base='A5052', dw=8.5, dh=5.5, sf_min=NEED_RUN)}
row(P, '오조작 손 100 N 수평 — 앞 C단면 순단면', C['순단면(너트 구멍 Ø6.4)']['손 수평(Y) MPa · SF'][1], NEED_MIS, '옛 형상 4.28(립 28). 립 13으로 Iz가 줄었다')
row(P, '오조작 손 100 N 아래 — 앞 C단면 순단면', C['순단면(너트 구멍 Ø6.4)']['손 아래(Z) MPa · SF'][1], NEED_MIS, '')
row(P, '오조작 손 수평 — 앞벽 국부 판(홀더 무시, 그대로)', RX05['wall_plate_no_holder']['SF'], NEED_MIS, '형상 그대로 — RX-05 값 재사용. 홀더 포함 3.78')
row(P, '운전 자중 3 g — 앞 C단면', sf(s_cw, RP_COV), NEED_RUN, '지배는 오조작')
row(P, '윗 볼트 너트 몸 받침(1.2 N·m + 들어 올림)', sf((Fp + F_lift) / A_nut, RP_COV), NEED_RUN, '옛 M4 2.60(미달이던 것)')
row(P, '윗 볼트 머리 받침(홀더, 1.2 N·m + 들어 올림)', sf((Fp + F_lift) / A_head, RP_COV), NEED_RUN, '옛 M4 2.25(미달이던 것)')

# ================================================================== 3) 대차판 P_M03_CAR_PLATE (좌면 Ø11 깊이 1.5 x4)
P = 'P_M03_CAR_PLATE'
seat = cyl(P, 'Y', 5.5); thr = cyl(P, 'Y', 3.3)
assert len(seat) == 4 and all(abs(c['depth'] - 1.5) < 1e-6 for c in seat) and len(thr) == 4, seat
tp, bw = 12.0, 220.0
I_g = bw * tp ** 3 / 12
I_n = I_g - 2 * 6.6 * tp ** 3 / 12 - 2 * ((11 - 6.6) * 1.5 ** 3 / 12 + (11 - 6.6) * 1.5 * (tp / 2 - 0.75) ** 2)
Nn, Fy = 238.6, 45.0
ratio_M = (Nn * 86 + Fy * 241) / (Nn * 86 + Fy * 279)
sf_279 = 30.5
sf_241 = round(sf_279 / (ratio_M / (I_n / I_g)), 1)
car_b = {cn: hc.calc(d=6, le=9.24, load=M03['bolts'][cn]['G2_BODY_PLATE_CB6_le8_A5052']['inputs']['load_N'], torque=6.0, base='A5052', dw=10.0, dh=6.6, sf_min=need)
         for cn, need in (('운전', NEED_RUN), ('오조작', NEED_MIS))}
car_old = hc.calc(d=6, le=7.75, load=M03['bolts']['오조작']['G2_BODY_PLATE_CB6_le8_A5052']['inputs']['load_N'], torque=6.0, base='A5052', dw=10.0, dh=6.6, sf_min=NEED_MIS)
R[P] = {'형상(STEP)': {'좌면 Ø11 x4 (X, Z) · Y 구간': [[c['center'], c['from'], c['to']] for c in seat], '머리 밑 남은 두께': 10.5, '서명 질량 g': sig(P)['mass']},
        '좌면 줄 단면(Z 241, 구멍 Ø6.6 x2 + 좌면 Ø11 x2)': {'I 순/총': round(I_n / I_g, 3), '모멘트 비(Z 241 / Z 279)': round(ratio_M, 3), '운전 SF(지배 단면 Z 279의 30.5에서 환산)': sf_241},
        'note': '지배 단면(LM 블록 밑변 Z 279, 폭 220)은 그대로 — 30.5 재사용. t12 과사양(FEA-22)은 그대로 남는다',
        'CB6-20_M03_CAR x4 -> MGPM25 몸(물림 9.24, 6 N·m)': {cn: {'sf_operating': v['sf_operating'], 'sf_tightening': v['sf_tightening'], 'ok': v['ok'], 'engage_ratio': v['engage_ratio']} for cn, v in car_b.items()},
        '옛 물림 7.75(같은 하중 · 토크)': {'sf_tightening': car_old['sf_tightening'], 'engage_ratio': car_old['engage_ratio'], 'ok': car_old['ok']}}
row(P, '운전 — 좌면 줄 단면 Z 241', sf_241, NEED_RUN, '지배 단면 Z 279는 30.5 그대로. 과사양(FEA-22) 그대로')
row('CB6-20_M03_CAR', '조임 암나사 전단(MGP 몸, 물림 9.24)', car_b['운전']['sf_tightening']['조임 암나사 전단'], 1.0, '옛 7.75에서는 %.2f' % car_old['sf_tightening']['조임 암나사 전단'])

# ================================================================== 4) CB6-16_M03_LIFT :3 · :4 (MGPM 끝판, 물림 7.74)
lift = {cn: hc.calc(d=6, le=7.74, load=M03['bolts'][cn]['G1_TOP_MGP_CB6_le12_SS400']['inputs']['load_N'], torque=8.0, base='SS400', dw=10.0, dh=6.6, sf_min=need)
        for cn, need in (('운전', NEED_RUN), ('오조작', NEED_MIS))}
lift_old = hc.calc(d=6, le=5.75, load=M03['bolts']['오조작']['G1_TOP_MGP_CB6_le12_SS400']['inputs']['load_N'], torque=8.0, base='SS400', dw=10.0, dh=6.6, sf_min=NEED_MIS)
R['CB6-16_M03_LIFT'] = {'하중': 'mech_M03 볼트 표 G1(운전 301 · 오조작 681.7 N/개 — FUNC-01 플로트 뒤로는 493 N이 4개에 나뉘어 이보다 작다, 보수)',
                        '물림 7.74(8 N·m)': {cn: {'sf_operating': v['sf_operating'], 'sf_tightening': v['sf_tightening'], 'engage_ratio': v['engage_ratio'], 'ok(1.5d 포함)': v['ok']} for cn, v in lift.items()},
                        '옛 물림 5.75(좌면 0/8)': {'sf_tightening': lift_old['sf_tightening']},
                        'note': '물림 7.74 = 1.29d < 1.5d(구매품 탭 깊이 8.46 한계) — 강도로는 조임 암나사 전단 %.2f ≥ 1, 외력 암나사 전단 %.1f ≥ 2' % (
                            lift['오조작']['sf_tightening']['조임 암나사 전단'], lift['오조작']['sf_operating']['암나사 전단'])}
row('CB6-16_M03_LIFT', '조임 암나사 전단(MGPM 끝판, 물림 7.74)', lift['오조작']['sf_tightening']['조임 암나사 전단'], 1.0, '옛 5.75에서는 %.2f(안 됨)' % lift_old['sf_tightening']['조임 암나사 전단'])

# ================================================================== 5) 체인 팔 P_M03_CHAIN_ARM (탭 귀 2 + 릴리프 3 x 6 x4 + M5 탭 4)
P = 'P_M03_CHAIN_ARM'
px, py, pz = planes(P, 'X'), planes(P, 'Y'), planes(P, 'Z')
assert px == [-1950.0, -1947.0, -1944.0, -1910.0] and 597.0 in pz and 651.0 in pz and 135.0 in py and 185.0 in py, (px, py, pz)
bw, tw = 40.0, 3.0; bn = bw - 6.0                                   # 웨브 폭 40, 릴리프 자리 순폭 34
z_root, z_top, y_web = 423.0, 845.0, 81.5
x_web = -1930.0
CH = M03['chain_arm']
Fz1 = CH['m_end_kg'] * g                                            # 체인 끝 무게 1 g
arm = 236.5 - y_web                                                 # 155


def web(b, t, Mx, My, Tz):
    """웨브 단면(폭 b = X, 두께 t = Y): Mx 약축 굽힘, My 강축 굽힘, Tz 비틀림."""
    s = Mx / (b * t ** 2 / 6) + My / (t * b ** 2 / 6); tau = Tz / (b * t ** 2 / 3)
    return round(s, 1), round(tau, 1), round(vm(s, tau), 1)


chain = {}
# (가) 옛 모델(체인 무게 3 g + X 관성)을 새 형상에: 밑동 Z 423(폭 40) · 릴리프 Z 597~600(순폭 34) · 윗판 릴리프 Y 135~138
old = {}
for cn, need in (('운전', NEED_RUN), ('오조작', NEED_MIS)):
    Fz, Fx = CH[cn]['Fz_3g_N'], CH[cn]['Fx_N']
    a = web(bw, tw, Fz * arm, Fx * (z_top - z_root + 3), Fx * arm)                  # 옛 식 L 425
    n = web(bn, tw, Fz * arm, Fx * (z_top - 597.0), Fx * arm)
    s_top = Fz * (236.5 - 135.0) / (bn * tw ** 2 / 6) + Fx * (236.5 - 135.0) / (tw * bn ** 2 / 6)
    old[cn] = {'밑동 Z 423 vm · SF': [a[2], sf(a[2], SY_SUS)], '웨브 릴리프 Z 597(순폭 34) sigma · tau · vm · SF': [n[0], n[1], n[2], sf(n[2], SY_SUS)],
               '윗판 릴리프 Y 135 sigma · SF': [round(s_top, 1), sf(s_top, SY_SUS)], '옛 결과(v2.30.6) SF': CH[cn]['SF']}
    row(P, '%s(옛 모델: 체인 3 g + X 관성) — 웨브 릴리프 순단면' % cn, sf(n[2], SY_SUS), need, '옛 형상 지배 밑동 %s. 릴리프는 날모서리(응력 집중은 안 넣음)' % CH[cn]['SF'])
chain['옛 모델을 새 형상에'] = old
# (나) 새 하중: 관 1줄 손 당김 50 N이 관 브래킷 팔 -> 탭 귀 -> 웨브. 체인 끝 무게 1 g 같이(멈춘 기계에서 손), 3 g는 보수 값으로 같이 적음
A1 = {'x': -1979.0, 'y': 56.0, 'z': 620.0}                          # 팔 1 먼 관 구멍(축 Z)
A2 = {'x': -1979.0, 'y': 160.0, 'z': 808.0}                         # 팔 2 먼 관 구멍(축 Y)
Mc1, Mc3 = Fz1 * arm, CH['운전']['Fz_3g_N'] * arm
new = {}


def case(name, Mx_hand, My, Tz, b=bw, t=tw, note=''):
    out = {}
    for lbl, Mc in (('손만', 0.0), ('손 + 체인 1 g', Mc1), ('손 + 체인 3 g(보수)', Mc3)):
        s, tau, v = web(b, t, Mx_hand + Mc, My, Tz)
        out[lbl] = {'sigma': s, 'tau': tau, 'vm': v, 'SF': sf(v, SY_SUS)}
    out['note'] = note
    new[name] = out
    return out


L1 = A1['z'] - z_root
c1 = case('팔 1 관을 Y로 50 N — 웨브 밑동 Z 423(약축 굽힘, 팔 %.0f)' % L1, F_TUBE * L1, 0.0, F_TUBE * abs(A1['x'] - x_web))
case('팔 1 관을 X로 50 N — 웨브 밑동', 0.0, F_TUBE * L1, F_TUBE * abs(A1['y'] - y_web))
c2 = case('팔 2 관을 Z로 50 N — 웨브 밑동(팔 Y %.1f)' % (A2['y'] - y_web), F_TUBE * (A2['y'] - y_web), F_TUBE * abs(A2['x'] - x_web), 0.0)
c2n = case('팔 2 관을 Z로 50 N — 웨브 릴리프 순폭 34', F_TUBE * (A2['y'] - y_web), F_TUBE * abs(A2['x'] - x_web), 0.0, b=bn)
c3 = case('팔 2 관을 X로 50 N — 웨브 릴리프 Z 651(순폭 34)', 0.0, F_TUBE * (A2['z'] - 651.0), F_TUBE * (A2['y'] - y_web), b=bn)
I_w = bw * tw ** 3 / 12
d1 = F_TUBE * L1 ** 3 / (3 * E_SUS * I_w); th1 = F_TUBE * L1 ** 2 / (2 * E_SUS * I_w)
Mp = bw * tw ** 2 / 4 * SY_SUS
new['팔 1 Y 50 N 처짐 mm(팔 자리 · 윗판 Z 845)'] = [round(d1, 1), round(d1 + th1 * (z_top - A1['z']), 1)]
new['밑동 소성 모멘트 / (손 + 체인 1 g) 모멘트'] = round(Mp / (F_TUBE * L1 + Mc1), 2)
new['판금 변환(SH-10, 안쪽 R = t) 뒤 굽힘 안쪽 겉면이면'] = {'계수': round(KI, 3), '손 + 체인 1 g SF': sf(c1['손 + 체인 1 g']['sigma'] * KI, SY_SUS)}
# 발 볼트 CB5-12 x2(대차판 윗면 탭, 물림 9): 받침점 발 끝 Y 92(볼트 Y 88, 팔 4) 또는 웨브 바깥면 Y 80(팔 8)
T_foot = (F_TUBE * L1 + Mc1) / 4.0 / 2
new['발 볼트 CB5-12 x2(물림 9, A5052) 당김 N/개 · 손계산'] = [round(T_foot, 1), {k: v for k, v in hc.calc(d=5, le=9, load=round(T_foot, 1), torque=4.0, base='A5052', dw=8.5, dh=5.5, sf_min=NEED_MIS).items() if k in ('sf_operating', 'sf_tightening', 'ok')}]
# 고침안: 두께만 올림(같은 폭 40, 같은 하중)
fix = {}
for tt in (3.0, 4.0, 5.0, 6.0):
    s, tau, v = web(bw, tt, F_TUBE * L1 + Mc1 * tt / 3.0, 0.0, F_TUBE * abs(A1['x'] - x_web))      # 체인 팔 무게가 늘어도 체인 끝 무게는 같다(보수로 비례 올림)
    s3, tau3, v3 = web(bw, tt, F_TUBE * L1 + Mc3, 0.0, F_TUBE * abs(A1['x'] - x_web))
    vk = vm(s * KI, tau)
    fix['t%.0f' % tt] = {'손 + 체인 1 g vm · SF': [v, sf(v, SY_SUS)], '굽힘 안쪽 겉면(R = t) SF': sf(vk, SY_SUS), '손 + 체인 3 g SF': sf(v3, SY_SUS),
                         '질량 g(지금 662.1 x t/3)': round(sig(P)['mass'] * tt / 3.0), '귀 M5 물림': tt}
L_lim = ((SY_SUS / NEED_MIS) * (bw * tw ** 2 / 6) - Mc1) / F_TUBE
fix['t3 그대로면 팔 1 높이 한계'] = '웨브 밑동에서 %.0f mm 이하(Z %.0f 이하, 비틀림 빼고) — 덮개 윗면 Z 520 안이라 자리가 없다' % (L_lim, z_root + L_lim)
new['고침안(두께)'] = fix
chain['새 하중(관 손 당김 50 N)'] = new
# 탭 귀 · 탭
T_px = F_TUBE * (100.0 - A1['y']) / (100.0 - 94.0) / 2            # -X 당김: 받침점 팔 귀 끝 Y 100, 볼트 Y 94
Rp = F_TUBE * (94.0 - A1['y']) / (100.0 - 94.0)                    # 받침점 반력
M_ear_root = F_TUBE * (83.0 - A1['y']); M_ear_bolt = Rp * 6.0
Z_ear = 48.0 * 9 / 6; Z_ear_n = (48.0 - 2 * 5.0) * 9 / 6
ear = {'귀 1 뿌리(Y 83, 48 x t3) MPa · SF': [round(M_ear_root / Z_ear, 1), sf(M_ear_root / Z_ear, SY_SUS)],
       '귀 1 볼트 줄 순단면 MPa · SF': [round(M_ear_bolt / Z_ear_n, 1), sf(M_ear_bolt / Z_ear_n, SY_SUS)],
       '귀 2 뿌리(Z 845, 44 x t3, 팔 2 관 -X 50 N) MPa · SF': [round(F_TUBE * (845.0 - A2['z']) / (44.0 * 9 / 6), 1), sf(F_TUBE * (845.0 - A2['z']) / (44.0 * 9 / 6), SY_SUS)],
       'CB5-16_M08_PX 당김 N/개(팔 1, -X 당김)': round(T_px, 1)}
tap = {('%.1f N·m' % tq): hc.calc(d=5, le=3.0, load=round(T_px, 1), torque=tq, base='SUS304', dw=8.5, dh=5.5, sf_min=NEED_MIS) for tq in (1.5, 2.0, 4.5)}
ear['M5 탭(귀 t3, 물림 3.0, SUS304)'] = {k: {'sf_operating': v['sf_operating'], 'sf_tightening': v['sf_tightening']} for k, v in tap.items()}
ear['나사가 뭉개지는 조임 토크 N·m(K 0.2)'] = round(0.6 * SY_SUS * math.pi * 5 * 3.0 * 0.75 * 0.5 * 0.2 * 5 / 1000, 2)
ear['클린칭 너트 M5(물림 4)면 1.5 N·m 조임 암나사 전단'] = hc.calc(d=5, le=4.0, load=round(T_px, 1), torque=1.5, base='SUS304', sf_min=NEED_MIS)['sf_tightening']['조임 암나사 전단']
chain['탭 귀 · 탭'] = ear
R[P] = chain
row(P, '오조작 관 손 당김 50 N(팔 1, Y) + 체인 1 g — 웨브 밑동', c1['손 + 체인 1 g']['SF'], NEED_MIS, '손만 %s · 3 g %s. 표에 없던 하중(0절). 소성 모멘트 비 %.2f' % (c1['손만']['SF'], c1['손 + 체인 3 g(보수)']['SF'], new['밑동 소성 모멘트 / (손 + 체인 1 g) 모멘트']))
row(P, '오조작 관 손 당김 50 N(팔 2, Z) + 체인 1 g — 웨브 릴리프', c2n['손 + 체인 1 g']['SF'], NEED_MIS, '밑동 %s' % c2['손 + 체인 1 g']['SF'])
row(P, '오조작 관 손 당김 50 N(팔 2, X) — 웨브 릴리프', c3['손만']['SF'], NEED_MIS, '')
row(P, '오조작 관 손 당김 — 탭 귀 1 볼트 줄', ear['귀 1 볼트 줄 순단면 MPa · SF'][1], NEED_MIS, '')
row('CB5-16_M08_PX :6~:9', '조임 암나사 전단(귀 t3 물림 3.0, 1.5 N·m)', tap['1.5 N·m']['sf_tightening']['조임 암나사 전단'], 1.0, '4.5 N·m면 %.2f(뭉개짐)' % tap['4.5 N·m']['sf_tightening']['조임 암나사 전단'])

# ================================================================== 6) 아이들러 축 P_M03_IDLER_SHAFT + 사이 고리 P_M03_IDLER_SPACER
P = 'P_M03_IDLER_SHAFT'
c10 = cyl(P, 'Y', 5.0)[0]; c13 = cyl(P, 'Y', 6.5)[0]; ctap = cyl(P, 'Y', 2.1)[0]
sp_o, sp_i = cyl('P_M03_IDLER_SPACER', 'Y', 7.0)[0], cyl('P_M03_IDLER_SPACER', 'Y', 5.0)[0]
web_hole = cyl('P_M03_IDLER_BRKT', 'Y', 5.25)[0]
assert c10['from'] == 90.5 and c10['to'] == 115.0 and c13['to'] == 118.0 and ctap['to'] == 102.5 and sp_o['from'] == 94.0 and sp_o['to'] == 97.0
belt = MOT['U5X']['belt_N']                                         # 운전 300 · 오조작 414.7
y_belt, y_web_back, y_brg = 106.5, 94.0, 97.0
D, d_tap, d_hole = 10.0, 5.0, 2 * web_hole['r']                     # 축 Ø10, 탭 큰지름 Ø5, 웨브 구멍 Ø10.5
A_sh = math.pi / 4 * (D ** 2 - d_tap ** 2); Z_sh = math.pi * (D ** 4 - d_tap ** 4) / (32 * D)
I_cmp = math.pi / 64 * (14.0 ** 4 - d_tap ** 4)                     # 축 + 사이 고리 합성(닫힌 이음)
r_ch = 0.6
idl = {'형상(STEP)': {'축 Ø10 Y': [c10['from'], c10['to']], '턱 Ø13 Y': [c13['from'], c13['to']], '탭 밑구멍 Ø4.2 Y': [ctap['from'], ctap['to']],
                    '사이 고리 Ø14/Ø10 Y': [sp_o['from'], sp_o['to']], '웨브 구멍 Ø': d_hole, '서명 질량 g(축 · 고리)': [sig(P)['mass'], sig('P_M03_IDLER_SPACER')['mass']]},
       '벨트 축 하중 N(mech_MOT-01)': belt}
for tq in (4.0, 4.5, 5.0):
    Fv = tq * 1000 / (0.2 * 5)
    M_open = Fv * (14.0 ** 2 + d_hole ** 2) / (8 * 14.0)            # 고리 ↔ 웨브 맞댐(Ø14/Ø10.5)에서 한쪽 끝 면압이 0이 되는 모멘트
    o = {'예압 N': Fv, '이음 열림 모멘트 N·mm': round(M_open)}
    for cn, need in (('운전', NEED_RUN), ('오조작', NEED_MIS)):
        Mb = belt[cn] * (y_belt - y_web_back)
        s_t = Fv / A_sh
        s_closed = s_t + Mb * (D / 2) / I_cmp
        s_alone = s_t + Mb / Z_sh
        o[cn] = {'M N·mm': round(Mb), '열림 비(열림 모멘트 / M)': round(M_open / Mb, 2), '축 인장 MPa': round(s_t, 1),
                 '닫힌 이음(합성) MPa · SF': [round(s_closed, 1), sf(s_closed, SY_S45C)], '축 혼자(이음이 열렸다고 본 한계) MPa · SF': [round(s_alone, 1), sf(s_alone, SY_S45C)],
                 '미끄럼(양 면 mu 0.15) SF': round(2 * Fv * 0.15 / belt[cn], 2)}
    A_sho = math.pi / 4 * (13.0 ** 2 - (D + 2 * r_ch) ** 2); A_spb = math.pi / 4 * (14.0 ** 2 - (D + 2 * r_ch) ** 2)
    A_spw = math.pi / 4 * (14.0 ** 2 - d_hole ** 2); A_sp = math.pi / 4 * (14.0 ** 2 - D ** 2)
    o['턱 Ø13 ↔ 안쪽 고리 면(Ø11.2~13) MPa · 항복 345 기준 · 한계 면압 630 기준'] = [round(Fv / A_sho, 1), sf(Fv / A_sho, SY_S45C), sf(Fv / A_sho, 630.0)]
    o['사이 고리 ↔ 안쪽 고리 면(Ø11.2~14) MPa · 항복 205 기준 · 한계 면압 400 기준'] = [round(Fv / A_spb, 1), sf(Fv / A_spb, SY_SUS), sf(Fv / A_spb, 400.0)]
    o['사이 고리 ↔ 웨브(Ø10.5~14) MPa · 항복 기준'] = [round(Fv / A_spw, 1), sf(Fv / A_spw, SY_SUS)]
    o['사이 고리 몸 압축(Ø14/Ø10) MPa · SF'] = [round(Fv / A_sp, 1), sf(Fv / A_sp, SY_SUS)]
    idl['조임 %.1f N·m' % tq] = o
# 옛 모델(Y 97 속 빈 단면 굽힘만)을 새 형상에
idl['옛 모델을 새 형상에(Y 97 속 빈 Ø10/Ø5 굽힘)'] = {cn: sf(belt[cn] * (y_belt - y_brg) / Z_sh, SY_S45C) for cn in belt}
idl['옛 결과(v2.30.6)'] = {cn: MOT['U5X']['cases'][cn]['P_M03_IDLER_SHAFT(이웃, 고침)']['sf'] for cn in belt}
idl['CB5-12_M03_IDL -> 축 S45C(물림 8.5)'] = {('%.1f N·m' % tq): {k: v for k, v in hc.calc(d=5, le=8.5, load=round(belt['오조작'] / 2 * 0.2, 1), torque=tq, base='S45C', dw=8.5, dh=5.5, sf_min=NEED_MIS).items()
                                                                if k in ('sf_operating', 'sf_tightening', 'ok', 'engage_ratio')} for tq in (4.0, 4.5, 5.0)}
idl['6200ZZ 2개 정격(C0r 2.38 kN, 하나 몫)'] = {cn: round(2380 / (belt[cn] / 2), 1) for cn in belt}
R[P] = idl
o45 = idl['조임 4.5 N·m']
row(P, '운전 — 예압 4.5 kN + 벨트 300 N(닫힌 이음)', o45['운전']['닫힌 이음(합성) MPa · SF'][1], NEED_RUN, '열림 비 %s. 축 혼자로 본 한계 %s' % (o45['운전']['열림 비(열림 모멘트 / M)'], o45['운전']['축 혼자(이음이 열렸다고 본 한계) MPa · SF'][1]))
row(P, '오조작 — 예압 4.5 kN + 벨트 414.7 N(닫힌 이음)', o45['오조작']['닫힌 이음(합성) MPa · SF'][1], NEED_MIS, '열림 비 %s' % o45['오조작']['열림 비(열림 모멘트 / M)'])
row('P_M03_IDLER_SPACER', '예압 4.5 kN — 몸 압축', o45['사이 고리 몸 압축(Ø14/Ø10) MPa · SF'][1], NEED_RUN, '')
kS = '사이 고리 ↔ 안쪽 고리 면(Ø11.2~14) MPa · 항복 205 기준 · 한계 면압 400 기준'
kH = '턱 Ø13 ↔ 안쪽 고리 면(Ø11.2~13) MPa · 항복 345 기준 · 한계 면압 630 기준'
row('P_M03_IDLER_SPACER', '예압 4.5 kN — 안쪽 고리 맞댐 면(한계 면압 400, handcalc 조임 좌면 기준)', o45[kS][2], 1.0,
    '항복 205로 보면 %s(4.0 N·m %s) — 3에 못 미침, 디테일' % (o45[kS][1], idl['조임 4.0 N·m'][kS][1]))
row(P, '예압 4.5 kN — 턱 Ø13 맞댐 면(한계 면압 630, handcalc 조임 좌면 기준)', o45[kH][2], 1.0,
    '항복 345로 보면 %s(4.0 N·m %s) — 3에 못 미침, 디테일' % (o45[kH][1], idl['조임 4.0 N·m'][kH][1]))
# 맞댐 면을 넓히면(안쪽 고리 면은 구매 STEP에서 Ø11.2~15.6)
idl['맞댐 면을 넓히면(4.5 kN, 항복 기준)'] = {'사이 고리 바깥 Ø15(SUS304)': sf(4500 / (math.pi / 4 * (15.0 ** 2 - 11.2 ** 2)), SY_SUS),
                                   '사이 고리 Ø14 그대로 S45C': sf(4500 / (math.pi / 4 * (14.0 ** 2 - 11.2 ** 2)), SY_S45C),
                                   '턱 Ø14(S45C)': sf(4500 / (math.pi / 4 * (14.0 ** 2 - 11.2 ** 2)), SY_S45C),
                                   '턱 Ø15(S45C)': sf(4500 / (math.pi / 4 * (15.0 ** 2 - 11.2 ** 2)), SY_S45C)}

# ================================================================== 7) 관 브래킷 팔 1 · 2 · 관 고정품(대차) — A5052 -> PET-CF
tb = {}
# 팔 1: 판 t8(Z 616~624) X -1990~-1956 · Y 46~78, 귀 t6 X -1956~-1950 · Y 46~100 · Z 604~644, 볼트 Y 94(전 92) · Z 612/636
a1 = GEO['P_M08_TUBE_BRKT_ARM_1']['new']
assert [c['center'][0] for c in a1['cyl'] if c['axis'] == 'X'] == [94.0, 94.0]
Zp = (32 - 6.5) * 8 ** 2 / 6; Ze = 40 * 6 ** 2 / 6; Ze_n = (40 - 2 * 5.5) * 6 ** 2 / 6
s1 = F_TUBE * 40 / Zp
s2 = F_TUBE * (80.0 - 56.0) / Ze                                    # 귀 Y 80 단면(체인 팔 맞댐이 시작), X 하중 먼 구멍 Y 56
s3 = Rp * 6.0 / Ze_n                                                # -X 당김: 받침점 Y 100, 볼트 줄 Y 94 순단면
tau = F_TUBE * 31 / (0.30 * 40 * 6 ** 2)
tb['P_M08_TUBE_BRKT_ARM_1'] = {'판 뿌리(Z 하중, 팔 40) MPa · 층간 SF · 항복 SF': [round(s1, 2), sf(s1, SY_PET_LAYER), sf(s1, SY_PET)],
                               '귀 Y 80 단면(X 하중, 팔 24) MPa · 층간 SF': [round(s2, 2), sf(s2, SY_PET_LAYER)],
                               '귀 볼트 줄 순단면(-X 당김, 받침점 Y 100) MPa · 층간 SF · 항복 SF': [round(s3, 2), sf(s3, SY_PET_LAYER), sf(s3, SY_PET)],
                               '귀 비틀림 MPa · 층간 SF': [round(tau, 2), sf(tau, SY_PET_LAYER / math.sqrt(3))],
                               '볼트 구멍–귀 끝 살': 100.0 - 94.0 - 2.75, '옛(A5052) 판 뿌리 SF': round(SY_AL / s1, 1)}
a2 = GEO['P_M08_TUBE_BRKT_ARM_2']['new']
zh = sorted(c['center'][1] for c in a2['cyl'] if c['axis'] == 'Y'); assert zh == [808.0, 828.0], zh
Za2 = (36 - 6.5) * 8 ** 2 / 6
s4 = F_TUBE * 40 / Za2
lig = 808.0 - 800.0 - 3.25
s5 = (F_TUBE * 6.5 / 8) / (8 * lig ** 2 / 6)                        # 관 구멍 아래 살(양 끝 고정 보, 폭 8)
tb['P_M08_TUBE_BRKT_ARM_2'] = {'판 뿌리(Y 하중, 팔 40) MPa · 층간 SF · 항복 SF': [round(s4, 2), sf(s4, SY_PET_LAYER), sf(s4, SY_PET)],
                               '관 구멍–판 끝 살 mm · 살 굽힘 MPa · 층간 SF': [lig, round(s5, 2), sf(s5, SY_PET_LAYER)], '관 구멍 Z(전 812 · 824)': zh}
Zc = (35 - 2 * 6.5) * 8 ** 2 / 6
s6 = F_TUBE * 32 / Zc
tb['P_M08_TUBE_CLAMP_CAR(형상 그대로)'] = {'귀 면 Y 80 단면(Z 하중, 팔 32) MPa · 층간 SF · 항복 SF': [round(s6, 2), sf(s6, SY_PET_LAYER), sf(s6, SY_PET)], '서명 질량 g': sig('P_M08_TUBE_CLAMP_CAR')['mass']}
A_seat = math.pi / 4 * (8.5 ** 2 - 5.5 ** 2)
tb['머리 좌면(PET-CF 한계 면압 60)'] = {('%.1f N·m' % tq): round(PG_PET * A_seat / (tq * 1000 / (0.2 * 5)), 2) for tq in (1.5, 2.0, 4.5)}
tb['운전(관 2줄 자중 3 g + 압력 펴짐 6.3 N)'] = '세 품번 모두 1 MPa 아래(mech_PNEU-01_fea1 값 그대로, 재질만 바뀜) — SF 30 넘음'
R['관 브래킷(PET-CF)'] = tb
row('P_M08_TUBE_BRKT_ARM_1', '오조작 관 손 당김 50 N — 귀 볼트 줄 순단면(층간 30 MPa)', sf(s3, SY_PET_LAYER), NEED_MIS, '항복 60이면 %s. 판 뿌리 층간 %s' % (sf(s3, SY_PET), sf(s1, SY_PET_LAYER)))
row('P_M08_TUBE_BRKT_ARM_2', '오조작 관 손 당김 50 N — 판 뿌리(층간 30 MPa)', sf(s4, SY_PET_LAYER), NEED_MIS, '')
row('P_M08_TUBE_CLAMP_CAR', '오조작 관 손 당김 50 N — 귀 면 단면(층간 30 MPa)', sf(s6, SY_PET_LAYER), NEED_MIS, '형상 그대로, 재질만')
row('CB5-16 PET-CF 좌면 6개(팔 1 · 2 · 대차 고정품)', '조임 좌면(1.5 N·m)', tb['머리 좌면(PET-CF 한계 면압 60)']['1.5 N·m'], 1.0, '4.5 N·m면 %s(안 됨)' % tb['머리 좌면(PET-CF 한계 면압 60)']['4.5 N·m'])

R['_judge'] = JUDGE
json.dump(R, open(ROOT + '/fea/results/detail_DP-5_handcalc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for j in JUDGE:
    print('%-28s | %-58s | SF %-6s 필요 %-3s | %s | %s' % (j['부품'], j['경우'], j['SF'], j['필요'], j['판정'], j['note'][:90]))
