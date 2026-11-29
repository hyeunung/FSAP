# -*- coding: utf-8 -*-
"""DP-6 해석부 수정 1회차 손계산(v2.33.2, 서명 811473a2e1618cdc) — 대상 부품 전부를 다시 판정한다(E-17 "설계 판정은 다시 쓰지 않는다").
FEA 못 함 — 환경 없음(자료대기 D-16). CAD 안 씀.
바뀐 것(새 식 · 새 자리): 1) HMI 판 t5 R5 · 첫 볼트 줄 26  2) 팔 뿌리 — T형 L 2 -> 높이 80 한 장 L P_M08_HMI_LBRK_RT_SM  6) 완충 패드 10 x 16 t8  +) 맞춤 핀 재질
그대로인 것(3 LC 받침 · 4 받이 L · 5 가스 스프링 받이 · 7 윗 멈춤): detail_DP-6_handcalc.py 의 그 절을 글자 그대로 실행한다(식 · 하중 · 자리 같음).
  다만 t6 브래킷 T너트 물림은 검도 실측 7.5로 고쳐 넣는다(전 8.06, detail_DP-6_verify1.md 5절 D4).
입력: fea/results/detail_DP-6_stepgeo1.json, tools/out/signatures.json(v2.33.2), tools/out/detail/DP-6/fea1/*_measure.json(gmsh 무게중심),
      tools/out/mech_RX-12-C1/r2_gasspring.json, fea/results/mech_RX-12-C1_fea1_handcalc.json(러그 · 세움 · 막대 — 힘에 비례해 다시 셈)
실행: python -X utf8 -B fea/cases/detail_DP-6_handcalc1.py -> fea/results/detail_DP-6_handcalc1.json"""
import json, math, re
ROOT = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP'
SRC = open(ROOT + '/fea/cases/detail_DP-6_handcalc.py', encoding='utf-8').read()
marks = [(m.start(), int(m.group(1))) for m in re.finditer(r'^# =+ (\d)\) ', SRC, re.M)]
assert [n for _, n in marks] == [1, 2, 3, 4, 5, 6, 7], marks
SEC = {n: SRC[p:(marks[i + 1][0] if i + 1 < len(marks) else len(SRC))] for i, (p, n) in enumerate(marks)}
PRE = SRC[:marks[0][0]]
a1 = "GEO = json.load(open(ROOT + '/fea/results/detail_DP-6_stepgeo.json', encoding='utf-8'))"
a2 = "assert SIG['doc'].replace('\\\\', '/').endswith('FSAP_v2.33.1.sc') and SIG['doc_hash'] == '947b15bb3d7b095f', (SIG['doc'], SIG['doc_hash'])"
assert a1 in PRE and a2 in PRE
PRE = PRE.replace(a1, a1.replace('stepgeo.json', 'stepgeo1.json')).replace(a2, a2.replace('v2.33.1', 'v2.33.2').replace('947b15bb3d7b095f', '811473a2e1618cdc'))
SEC[7] = SEC[7].split("\nR['_judge'] = JUDGE")[0]
for n in (3, 4):
    assert '8.06' in SEC[n]; SEC[n] = SEC[n].replace('8.06', '7.5')
ns = {}
exec(compile(PRE, 'detail_DP-6_handcalc.py(머리)', 'exec'), ns)
GEO, SIG, R, JUDGE, hc, row, sf, sig, cyl = ns['GEO'], ns['SIG'], ns['R'], ns['JUDGE'], ns['hc'], ns['row'], ns['sf'], ns['sig'], ns['cyl']
G, SY_SUS, E_SUS, G_SUS, SY_AL, TAU, KT, R_HEAD, FV, MU, BOLT_SHEAR = (ns[k] for k in ('G', 'SY_SUS', 'E_SUS', 'G_SUS', 'SY_AL', 'TAU', 'KT', 'R_HEAD', 'FV', 'MU', 'BOLT_SHEAR'))
NEED_RUN, NEED_MIS = 3.0, 2.0
R['_assume']['맞춤 핀 항복 MPa(구매 사양 하한 — 형번 · 재질 확인 전, 모델 재질 SUJ2 임시)'] = 505.0
R['_assume']['T너트 물림 mm(t6 브래킷 + CB5-16, 검도 실측)'] = 7.5
R['_carried'] = '3 · 4 · 5 · 7절은 detail_DP-6_handcalc.py 그대로 실행(STEP 해시 · 서명이 v2.33.1과 같음 — detail_DP-6_stepgeo1.py가 확인)'
MEAS = ROOT + '/tools/out/detail/DP-6/fea1/'


def com(name): return json.load(open(MEAS + name + '_measure.json', encoding='utf-8'))['solids'][0]['com']


# ================================================================== 1) HMI 판 P_M08_HMI_PLATE_SM (t4 R4 -> t5 R5, 플랜지 65 -> 70, 볼트 줄 Y -429 · -409)
g = GEO['P_M08_HMI_PLATE_SM']['new']
assert g['bbox'] == [[1160.0, 1442.0], [-465.0, -395.0], [343.0, 557.0]]
bend = sorted((c['r'], tuple(c['center'])) for c in g['cyl'] if c['axis'] == 'Z')
assert bend == [(5.0, (1170.0, -455.0)), (10.0, (1170.0, -455.0))], bend
assert sorted(tuple(c['center']) for c in cyl('P_M08_HMI_PLATE_SM', 'X', 2.75)) == [(-429.0, 420.0), (-429.0, 460.0), (-409.0, 420.0), (-409.0, 460.0)]
t_pl, Y_TAN, Y_ARM_END, FL = 5.0, -455.0, -452.0, 70.0
x1 = -429.0 - Y_TAN                               # 굽힘 안쪽 끝 ~ 첫 줄 26
a_far, a_mid = 1442.0 - 1162.5, 1306.0 - 1162.5   # 하중점 ~ 플랜지 두께 가운데
H_PL, H_ARM = 214.0, 80.0


def flange_width(x_row, z_span=40.0, dw=8.5, hmax=H_PL):
    one = dw + 2 * x_row
    return min(hmax, z_span + one if one >= z_span else 2 * one)


def plate(t, x_row, F, a, hmax=H_PL):
    w = flange_width(x_row, hmax=hmax)
    s_bend = KT * 6 * F * a / (H_PL * t * t); s_fl = 6 * F * a / (w * t * t)
    return {'t': t, '첫 줄 ~ 굽힘 끝': x_row, '플랜지 유효 폭': round(w, 1), '굽힘 구석 MPa': round(s_bend, 1), 'SF 굽힘 구석': sf(SY_SUS, s_bend),
            '플랜지 첫 볼트 줄 MPa': round(s_fl, 1), 'SF 플랜지': round(SY_SUS / s_fl, 3)}


tb = {'손 100 N 먼 끝(오조작)': plate(t_pl, x1, 100.0, a_far), '누름 30 N 먼 끝(운전)': plate(t_pl, x1, 30.0, a_far),
      '손 100 N 가운데': plate(t_pl, x1, 100.0, a_mid), '누름 30 N 가운데': plate(t_pl, x1, 30.0, a_mid)}
P1 = {'표 모델(지금 형상 t5 R5 · 첫 줄 26)': tb, '전(v2.33.1 t4 R4 · 첫 줄 11) 같은 식': plate(4.0, 11.0, 100.0, 279.0)}
I_pl = H_PL * t_pl ** 3 / 12
P1['처짐 mm(외팔, 판 전체 폭)'] = {'손 100 N 먼 끝': round(100.0 * a_far ** 3 / (3 * E_SUS * I_pl), 2), '누름 30 N 먼 끝': round(30.0 * a_far ** 3 / (3 * E_SUS * I_pl), 2),
                             '누름 30 N 가운데': round(30.0 * a_mid ** 3 / (3 * E_SUS * I_pl), 3)}
# ---- 보충(참고, 판정 아님): 팔이 받치는 높이는 80뿐 — 앞 회차와 같은 어림을 지금 형상에
M_far = 100.0 * a_far
Ip = t_pl ** 3 / 12
L_arc = math.pi / 2 * 7.5                         # 굽힘 가운데 반지름 7.5
k_free = E_SUS * Ip / L_arc                        # 패널 끝 X 1170 = 굽힘 시작 X 1170 (평평한 구간 0)
k_pull = E_SUS * Ip / (L_arc + x1)
J_fl = FL * t_pl ** 3 / 3 * (1 - 0.63 * t_pl / FL)
lam = math.sqrt(G_SUS * J_fl / k_free)
top, bot = 557.0 - 480.0, 400.0 - 343.0
c_top, c_bot = k_free * lam * math.tanh(top / lam), k_free * lam * math.tanh(bot / lam)
sup = {}
for name, k_arm in (('당김(-Y)', k_pull), ('누름(+Y)', k_free)):
    tot = k_arm * H_ARM + c_top + c_bot
    sh_arm, sh_top = k_arm * H_ARM / tot, c_top / tot
    tau_o = sh_top * M_far / (FL * t_pl ** 2 / 3 * (1 - 0.63 * t_pl / FL))
    d = {'팔 구역 몫': round(sh_arm, 3), '위 겉도는 플랜지 몫': round(sh_top, 3), '겉도는 플랜지 비틀림 MPa · SF': [round(tau_o, 1), sf(TAU * SY_SUS, tau_o)]}
    if '당김' in name:
        s_row = 6 * sh_arm * M_far / (flange_width(x1) * t_pl ** 2)
        Pb = sh_top * M_far / 20.0 + sh_arm * M_far / 20.0 / 2
        s_loc = 1.5 * Pb / t_pl ** 2
        vm = math.sqrt((s_row + s_loc) ** 2 + 3 * tau_o ** 2)
        d.update({'첫 줄(폭 100.5, 팔 구역 몫만) MPa · SF': [round(s_row, 1), sf(SY_SUS, s_row)], '첫 줄 볼트 하나 당김 N': round(Pb, 0), '머리 둘레 국부 더한 어림 MPa · SF': [round(vm, 1), sf(SY_SUS, vm)]})
    else:
        s_b = KT * 6 * sh_arm * M_far / (H_ARM * t_pl ** 2)
        d.update({'팔 구역 굽힘 구석(폭 80, Kt 1.3) MPa · SF': [round(s_b, 1), sf(SY_SUS, s_b)]})
    sup[name] = d
s80 = 6 * M_far / (80.0 * t_pl ** 2)
s_end = 6 * M_far / ((H_ARM + 2 * (Y_ARM_END - Y_TAN)) * t_pl ** 2)
sup['전부 팔 높이 80으로(가장 불리)'] = {'첫 줄 폭 80 MPa · SF': [round(s80, 1), sf(SY_SUS, s80)]}
sup['누름(+Y) — 팔 끝 모서리(Y -452) 선, 폭 = 팔 높이 80 + 굽힘 끝까지 3 x 2'] = {'MPa · SF(Kt 없음)': [round(s_end, 1), sf(SY_SUS, s_end)], 'Kt 1.3을 얹으면': sf(SY_SUS, KT * s_end)}
sup['고르게 퍼짐(가장 유리)'] = {'굽힘 구석 MPa · SF': [round(KT * 6 * M_far / (H_PL * t_pl ** 2), 1), sf(SY_SUS, KT * 6 * M_far / (H_PL * t_pl ** 2))]}
P1['보충(참고) — 팔 높이 80 밖 플랜지의 비틀림 몫 · 폭 가정 바꿔 보기'] = sup
# ---- 플랜지 볼트 CB5-16 x4 + HNTT8-5 (물림 8.5 — 검도 실측)
T_pull = M_far / 20.0 / 2                                    # 당김: 받침 = 둘째 줄(간격 20) — 보수
T_pull_end = M_far * 34.0 / (34.0 ** 2 + 14.0 ** 2) / 2       # 받침 = 플랜지 끝 Y -395 (첫 줄 34 · 둘째 줄 14)
T_push = M_far * 43.0 / (23.0 ** 2 + 43.0 ** 2) / 2           # 누름: 받침 = 팔 끝 모서리 Y -452 (23 · 43)
m_plate = sig('P_M08_HMI_PLATE_SM')['mass'] / 1000
c_pl = com('P_M08_HMI_PLATE_SM')
W3 = 3 * G * (2.0 + m_plate)
y_cg = (2.0 * -493.5 + m_plate * c_pl[1]) / (2.0 + m_plate); x_cg = (2.0 * 1306.0 + m_plate * c_pl[0]) / (2.0 + m_plate)
arm_y, arm_x = -419.0 - y_cg, x_cg - 1162.5
Tq = W3 * arm_y
hb = hc.calc(5, 8.5, T_pull, 4.0, '12.9', 'SS400', 8.5, 5.5, sf_min=NEED_MIS)
P1['플랜지 볼트 CB5-16 x4'] = {'당김 첫 줄 볼트 하나 N(받침 = 둘째 줄, 간격 20)': round(T_pull, 1), '참고: 받침 = 플랜지 끝': round(T_pull_end, 1), '누름 둘째 줄 볼트 하나 N': round(T_push, 1),
                            'handcalc(물림 8.5, T너트 SS400, 4 N·m)': hb, '무게 3 g N': round(W3, 1), '판 + 패널 무게중심 X · Y': [round(x_cg, 1), round(y_cg, 1)],
                            '무게 면 밖 모멘트(팔 %.0f) -> 볼트 당김 N/개' % arm_x: round(W3 * arm_x / 40.0 / 2, 1),
                            '무게 면 안 돌림(팔 %.1f) -> 홈 방향(Y) 전단 N/개 · 마찰 600 N 대비' % arm_y: [round(Tq * 20.0 / 2000.0, 1), round(MU * FV / (Tq * 20.0 / 2000.0), 1)],
                            '홈 수직(Z) 전단 N/개(돌림 + 무게/4)': round(Tq * 10.0 / 2000.0 + W3 / 4, 1)}
P1['질량 kg'] = round(m_plate, 3)
R['P_M08_HMI_PLATE_SM'] = P1
row('P_M08_HMI_PLATE_SM', '손 100 N 먼 끝 — 굽힘 구석(표 모델, 폭 214 · Kt 1.3)', tb['손 100 N 먼 끝(오조작)']['SF 굽힘 구석'], NEED_MIS,
    '전 3.23. 보충: 누름 방향에서 팔 높이로 몰린다고 보면 %s, 팔 끝 모서리 선(폭 86) %s' % (sup['누름(+Y)']['팔 구역 굽힘 구석(폭 80, Kt 1.3) MPa · SF'][1], sf(SY_SUS, s_end)))
row('P_M08_HMI_PLATE_SM', '손 100 N 먼 끝 — 플랜지 첫 볼트 줄(표 모델: M 전부 · 볼트 2 + 45도 폭 %s)' % tb['손 100 N 먼 끝(오조작)']['플랜지 유효 폭'], tb['손 100 N 먼 끝(오조작)']['SF 플랜지'], NEED_MIS,
    '전 1.195. 폭을 팔 높이 80으로 막아도 %s(검도 2.44와 같음)' % sf(SY_SUS, s80))
row('P_M08_HMI_PLATE_SM', '누름 30 N 먼 끝 — 굽힘 구석', tb['누름 30 N 먼 끝(운전)']['SF 굽힘 구석'], NEED_RUN, '지배는 오조작(손) 플랜지 줄 — 과사양 아님')
row('P_M08_HMI_PLATE_SM', '누름 30 N 먼 끝 — 플랜지 첫 볼트 줄(표 모델)', tb['누름 30 N 먼 끝(운전)']['SF 플랜지'], NEED_RUN, '지배는 오조작(손) 플랜지 줄 — 과사양 아님')
row('CB5-16_M08_PX_HMI x4 + HNTT8-5', '손 100 N — 나사(T너트, 물림 8.5, 당김 %d N/개)' % T_pull, min(hb['sf_operating'].values()), NEED_MIS)
row('CB5-16_M08_PX_HMI x4 + HNTT8-5', '조임 4 N·m — T너트 암나사(물림 8.5)', hb['sf_tightening']['조임 암나사 전단'], 1.0)

# ================================================================== 2) HMI 팔 뿌리 — 높이 80 한 장 L P_M08_HMI_LBRK_RT_SM (SUS304 t6 R6) + H형 L 2 + 받침판
gl = GEO['P_M08_HMI_LBRK_RT_SM']['new']
assert gl['bbox'] == [[1205.0, 1250.0], [35.0, 110.0], [400.0, 480.0]]
assert sorted(tuple(c['center']) for c in cyl('P_M08_HMI_LBRK_RT_SM', 'X', 2.75)) == [(50.0, 420.0), (50.0, 460.0), (84.0, 420.0), (84.0, 460.0)]
assert sorted(tuple(c['center']) for c in cyl('P_M08_HMI_LBRK_RT_SM', 'Y', 2.75)) == [(1231.0, 412.0), (1231.0, 468.0)]
assert sorted((c['r'], tuple(c['center'])) for c in gl['cyl'] if c['axis'] == 'Z') == [(6.0, (1217.0, 98.0)), (12.0, (1217.0, 98.0))]
taps = sorted(tuple(c['center']) for c in cyl('P_M08_HMI_MOUNT_ML', 'Y', 2.1))
assert taps == [(1185.0, 370.0), (1185.0, 510.0), (1231.0, 412.0), (1231.0, 468.0)], taps
thru = sorted(tuple(c['center']) for c in cyl('P_M08_HMI_MOUNT_ML', 'Y', 2.75))
assert thru == [(1170.0, 350.0), (1170.0, 530.0), (1210.0, 350.0), (1210.0, 530.0)], thru
m_panel, m_arm = 2.0, sig('HFS8-4080-562_M08_HMI')['mass'] / 1000
m_cap = sig('HFC8-4080-B_M04_S (U8_PNEU:1/HFC8-4080-B_M04_S:11)')['mass'] / 1000
lev_pl, lev_arm, lev_cap = 590.0, (110.0 + 452.0) / 2, 110.0 + 449.5
M1g = G * ((m_panel + m_plate) * lev_pl + m_arm * lev_arm + m_cap * lev_cap)
V1g = G * (m_panel + m_plate + m_arm + m_cap)
CASES = {'운전 3 g': (3 * M1g, 3 * V1g, 2.0), '운전 1 g + 누름 30 N(아래)': (M1g + 30.0 * 632.0, V1g + 30.0, NEED_RUN), '오조작 1 g + 손 100 N(패널 끝 Y -522, 아래)': (M1g + 100.0 * 632.0, V1g + 100.0, 2.0)}
# 길 1(마찰, D-54): 받침점 = 팔 밑 모서리 Z 400. 홈 방향(Y)으로 미끄러지는 T너트 5개 — H1(Z 480) · 한 장 L 팔 쪽 볼트(Z 460 x2 · 420 x2)
levs = [80.0, 60.0, 60.0, 20.0, 20.0]
M_slip1 = MU * FV * sum(x * x for x in levs) / max(levs)
M_slipA = MU * FV * sum(levs)
# 길 2(형상, 한 장 L 혼자): 팔 쪽 볼트 두 줄(Y 50 · 84, 줄마다 2개)이 옆 홈 벽으로 세로 힘 짝 -> 긴 다리 면 안 굽힘 -> 굽힘 선에서 짧은 다리를 위는 당기고 아래는 누름
Y_A, Y_B, Y_TANL, Y_MID = 50.0, 84.0, 98.0, 107.0
t_L, h_L = 6.0, 80.0
Z_long = t_L * h_L ** 2 / 6
I_net = t_L * h_L ** 3 / 12 - 2 * (t_L * 5.5 ** 3 / 12 + t_L * 5.5 * 20.0 ** 2)
hole, arm_s = 1231.0 - 1205.0, 1231.0 - 1205.0 - 12.0 - R_HEAD        # 구석에서 26, 팔 9.75(표 모델 leg())
b_trib = h_L / 2                                                      # 볼트 하나 몫 40
b_45 = min(R_HEAD + arm_s, 480.0 - 468.0) + (R_HEAD + arm_s)          # 볼트 + 45도, 위쪽은 판 끝(12)에서 잘림 -> 26
L_fr = (1231.0 - R_HEAD) - 1208.0                                     # 긴 다리 두께 가운데 ~ 머리 가장자리 18.75
m_ec, n_toe = (1231.0 - 1211.0) - 0.8 * 6.0, 1250.0 - 1231.0          # EC3 앵글 클리트: m 15.2, 발끝 19
Mpl = 0.25 * b_trib * t_L ** 2 * SY_SUS
d_near = math.hypot(1231.0 - 1210.0, 530.0 - 468.0)
root = {'질량 kg(패널 임시 · 판 · 팔 · 캡)': [m_panel, round(m_plate, 3), round(m_arm, 3), round(m_cap, 4)], 'M1g N·mm': round(M1g), 'V1g N': round(V1g, 1), '전(v2.33.1) M1g': 29632,
        '길 1 마찰 한도 N·mm(맨 위 T너트부터 · 다섯 다)': [round(M_slip1), round(M_slipA)],
        '자리': {'팔 쪽 볼트 Y': [Y_A, Y_B], '긴 다리 굽힘 끝 Y': Y_TANL, '짧은 다리 구멍 ~ 구석': hole, '짧은 다리 굽힘 팔(표 모델)': arm_s, '폭: 볼트 몫 · 볼트 + 45도': [b_trib, b_45],
               '받침판 탭 ~ 가장 가까운 보 볼트': round(d_near, 1)},
        '_식': '짧은 다리 = 표의 L 브래킷 줄(굽힘 구석 고정 외팔, 팔 = 구멍 - (t + R) - 머리 반지름, Kt 1.3), 폭은 볼트 하나 몫(높이 80 / 2). 윗 볼트 당김 = M x 68/(68² + 12²)(받침 = L 밑 모서리 Z 400)'}
for k, (M, V, need) in CASES.items():
    F50 = (M - V * (110.0 - Y_B)) / (Y_B - Y_A); F84 = F50 - V              # 줄 합(볼트 2개)
    Rb = F50 / 2
    s_tan = (F50 * (Y_TANL - Y_A) - F84 * (Y_TANL - Y_B)) / Z_long
    s_net = F50 * (Y_B - Y_A) / (I_net / (h_L / 2))
    Mb = M - V * (110.0 - Y_MID)
    T = Mb * 68.0 / (68.0 ** 2 + 12.0 ** 2)                               # 받침 = L 밑 모서리 Z 400, 볼트 Z 468 · 412
    T_top = Mb / (468.0 - 402.0)                                         # 윗 볼트 혼자, 받침 = 팔 밑 벽 가운데 Z 402(팔 끝면이 받침판에 맞닿음 — 표의 접촉)
    T_hi = Mb / (468.0 - (400.0 + h_L / 6))                              # 팔 끝면 맞닿음을 빼고 L 안에서만(눌림 직선 분포 가운데 Z 413.3, 아래 볼트 0) — 가장 불리
    s_mid = 6 * T * (L_fr / 2) / ((min(R_HEAD + L_fr / 2, 12.0) + R_HEAD + L_fr / 2) * t_L ** 2)   # 구석을 핀으로 볼 때 가운데 단면(Kt 없음)
    def s_leg(Tx, b): return KT * 6 * Tx * arm_s / (b * t_L ** 2)
    s_corner = KT * 6 * 0.4 * T * L_fr / (min(R_HEAD + L_fr, 12.0) + R_HEAD + L_fr) / t_L ** 2
    Q = 0.6 * T * L_fr / n_toe
    ht = hc.calc(5, 10.0, T, 4.5, '12.9', 'A5052', 8.5, 5.5, sf_min=need)
    hn = hc.calc(5, 7.5, 1.0, 4.0, '12.9', 'SS400', 8.5, 5.5, sf_min=need)
    M_mp = T * 62.0 * 118.0 / 180.0
    s_mp = 6 * M_mp / (65.0 * 100.0)
    T_beam = M / 180.0 * (1231.0 - 1170.0) / 40.0
    d = {'M N·mm': round(M), 'V N': round(V, 1), '길 1 마찰만 SF(맨 위부터 · 다섯 다, D-54)': [round(M_slip1 / M, 2), round(M_slipA / M, 2)],
         '팔 쪽 볼트 하나 세로 힘 N(Y 50 줄 · Y 84 줄)': [round(Rb), round(F84 / 2)], '모델링부 값(M + V x 17 을 34 x 2로)': round((M + V * 17.0) / 68.0),
         '볼트 전단 SF': round(BOLT_SHEAR / Rb, 2), '긴 다리 구멍 지압 MPa · SF(Ø5 x t6)': [round(Rb / 30.0, 1), sf(SY_SUS, Rb / 30.0)],
         '긴 다리 면 안 굽힘 MPa · SF(굽힘 끝 Y 98 온단면 · Y 84 줄 순단면)': [round(s_tan, 1), sf(SY_SUS, s_tan), round(s_net, 1), sf(SY_SUS, s_net)],
         '굽힘 선 모멘트 N·mm': round(Mb), '받침판 쪽 윗 볼트 당김 N(받침 = 밑 모서리 Z 400 두 볼트 · 윗 볼트 혼자 Z 402 · 팔 끝면 빼고 L 안에서만)': [round(T), round(T_top), round(T_hi)],
         '짧은 다리 굽힘 MPa · SF(표 모델, 폭 40)': [round(s_leg(T, b_trib), 1), sf(SY_SUS, s_leg(T, b_trib))],
         '보충: 윗 볼트 혼자 받을 때(폭 40)': sf(SY_SUS, s_leg(T_top, b_trib)), '보충: 당김을 눌림 직선 분포 값으로(폭 40)': sf(SY_SUS, s_leg(T_hi, b_trib)),
         '보충: 구석을 핀으로 볼 때 가운데 단면(볼트 + 45도 폭, Kt 없음) MPa · SF': [round(s_mid, 1), sf(SY_SUS, s_mid)],
         '보충: 폭을 볼트 + 45도 26으로(가장 불리)': [sf(SY_SUS, s_leg(T, b_45)), sf(SY_SUS, s_leg(T_hi, b_45))],
         '보충: 구석 돌림을 긴 다리가 같이 잡는 틀(구석 0.4 T L · 폭 %.1f · Kt 1.3) MPa · SF' % (min(R_HEAD + L_fr, 12.0) + R_HEAD + L_fr): [round(s_corner, 1), sf(SY_SUS, s_corner)],
         '보충: EC3 앵글 클리트(m 15.2, 폭 40) 소성 저항 N — 발끝 지렛대 있음 · 없음': [round(2 * Mpl / m_ec), round(Mpl / m_ec)], '〃 탄성(÷ 1.5) SF': [round(2 * Mpl / m_ec / 1.5 / T, 2), round(Mpl / m_ec / 1.5 / T, 2)],
         '받침판 쪽 볼트 분리 SF(예압 4.5 kN ÷ (당김 + 발끝 지렛대 %d N))' % Q: round(4500.0 / (T + Q), 2),
         '받침판 M5 탭 관통 10 — handcalc': ht, '팔 쪽 T너트 물림 7.5 조임 4 N·m 암나사': hn['sf_tightening']['조임 암나사 전단'],
         '받침판 굽힘 어림 MPa · SF(보 볼트 Z 350 ~ 530 사이 180, 탭 Z 468, 폭 65 가정)': [round(s_mp, 1), sf(SY_AL, s_mp)],
         '보 볼트 당김 N/개: 표 식(레버 180, 2개) · X 치우침 넣은 (1210, 530)': [round(M / 180.0 / 2), round(T_beam)], '보 볼트 분리 SF(예압 4 kN)': round(FV / T_beam, 2),
         '형상 길 SF(가장 약한 고리 = 짧은 다리, 표 모델)': sf(SY_SUS, s_leg(T, b_trib))}
    root[k] = d
    tag = '완료 판정 ≥ 2' if need == 2.0 else '운전 ≥ 3'
    row('P_M08_HMI_LBRK_RT_SM', k + ' — 형상 길(한 장 L 혼자): 짧은 다리 굽힘(표 모델 · 폭 40)', d['형상 길 SF(가장 약한 고리 = 짧은 다리, 표 모델)'], need,
        '%s. 당김 %d N. 보충(판정 아님): 윗 볼트 혼자 %s, 팔 끝면 맞닿음을 빼면 %s, 폭 26이면 %s, 구석 핀 가운데 단면 %s, 틀 모델 %s' % (tag, T, d['보충: 윗 볼트 혼자 받을 때(폭 40)'], d['보충: 당김을 눌림 직선 분포 값으로(폭 40)'],
                                                               d['보충: 폭을 볼트 + 45도 26으로(가장 불리)'][0], sf(SY_SUS, s_mid), sf(SY_SUS, s_corner)))
    row('P_M08_HMI_LBRK_RT_SM', k + ' — 긴 다리 면 안 굽힘(Y 84 줄 순단면)', sf(SY_SUS, s_net), need)
    row('CB5-16_M08_PX_DP2 x4 + HNTT8-5(팔 쪽)', k + ' — 볼트 전단(세로 힘 %d N/개)' % Rb, d['볼트 전단 SF'], need, '모델링부 값 %d N(보수 쪽). T너트 · 홈 턱 허용 하중은 D-54' % d['모델링부 값(M + V x 17 을 34 x 2로)'])
    row('P_M08_HMI_LBRK_RT_SM', k + ' — 긴 다리 구멍 지압(Ø5 x t6)', d['긴 다리 구멍 지압 MPa · SF(Ø5 x t6)'][1], need)
    row('CB5-16_M08_PY:3 · :46 -> P_M08_HMI_MOUNT_ML 탭', k + ' — M5 탭 나사(관통 10, 당김 %d N)' % T, min(ht['sf_operating'].values()), need)
    row('P_M08_HMI_MOUNT_ML', k + ' — 판 굽힘 어림(탭 ~ 보 볼트 사이)', sf(SY_AL, s_mp), need, '폭 65 가정(X 1190 ~ 1255)')
    row('HMI 팔 뿌리(마찰만, D-54 임시)', k + ' — T너트 5개 마찰만(다섯 다 한도)', round(M_slipA / M, 2), need, '맨 위부터 %s. 실제 하중(SF 1)에서는 마찰이 먼저 받는다 — 형상 길은 그 뒤 여유' % round(M_slip1 / M, 2), judge=False)
row('CB5-16_M08_PY:3 · :46', '조임 4.5 N·m — 받침판 M5 탭(A5052, 관통 10)', root['운전 3 g']['받침판 M5 탭 관통 10 — handcalc']['sf_tightening']['조임 암나사 전단'], 1.0)
row('CB5-16_M08_PX_DP2 x4 + HNTT8-5(팔 쪽)', '조임 4 N·m — T너트 암나사(물림 7.5)', root['운전 3 g']['팔 쪽 T너트 물림 7.5 조임 4 N·m 암나사'], 1.0, '물림 7.5 = 1.5d, 여유 0(검도 D4)')
root['H형 L P_M08_LBRK_H1 · H2_SM'] = '형상 그대로. 한 장 L 혼자 받는 길에서는 힘 0. 마찰 길에서는 H1 T너트 600 N(Z 480)만 — 위 길 1에 들어 있다'
R['HMI_arm_root'] = root

# ================================================================== 3 · 4 · 5) 그대로인 절(글자 그대로 실행)
n0 = len(JUDGE)
for n in (3, 4, 5):
    exec(compile(SEC[n], 'detail_DP-6_handcalc.py(%d절)' % n, 'exec'), ns)
# 맞춤 핀: S45C 줄을 지우고 구매 사양 하한(항복 505 MPa)으로 다시 판정
JUDGE[:] = [j for j in JUDGE if not j['부품'].startswith('STEP대기_MSTH5-45_DP6')]
SY_PIN = 505.0
worst, Fp_m, A5, tau_op, tau_mis, gsr = ns['worst'], ns['Fp_m'], ns['A5'], ns['tau_op'], ns['tau_mis'], R['GS_plate_side']
pin = {'모델 재질': sig('STEP대기_MSTH5-45_DP6')['material'], '판정에 쓴 항복 MPa': SY_PIN, '운전 가장 불리 각 · 핀 하나 N · MPa · SF': [worst[1], round(worst[0]), round(tau_op, 1), sf(TAU * SY_PIN, tau_op)],
       '오조작(0도 인장) 핀 하나 N · MPa · SF': [round(Fp_m), round(tau_mis, 1), sf(TAU * SY_PIN, tau_mis)], '전(S45C 345) 운전 · 오조작': [sf(TAU * 345.0, tau_op), sf(TAU * 345.0, tau_mis)],
       '운전 SF 3이 되는 항복 MPa(반올림 전)': round(3 * tau_op / TAU, 1), '운전 SF 3.3(+10 %)이 되는 항복 MPa': round(3.3 * tau_op / TAU, 0),
       'note': '505는 SF 3에서 거꾸로 낸 사양 하한이라 여유가 0이다. 형번 · 재질 · 경도는 카탈로그 확인 전(MSTH5-45는 미루어 붙인 이름)'}
gsr['맞춤 핀 Ø5 x2(구매 사양 하한 항복 505 MPa)'] = pin
row('STEP대기_MSTH5-45_DP6 x2', '운전 — 팔 블록 면 전단(직접 + 돌림, %d도, 핀만) · 항복 505 MPa(사양 하한)' % worst[1], pin['운전 가장 불리 각 · 핀 하나 N · MPa · SF'][3], NEED_RUN,
    '사양 하한으로 센 값(여유 0). 모델 재질 %s 임시 — 형번 · 재질 확인 전. S45C면 %s' % (pin['모델 재질'], pin['전(S45C 345) 운전 · 오조작'][0]))
row('STEP대기_MSTH5-45_DP6 x2', '오조작(0도 인장) — 팔 블록 면 전단 · 항복 505 MPa', pin['오조작(0도 인장) 핀 하나 N · MPa · SF'][2], NEED_MIS)

# ================================================================== 6) 완충 패드 Ø10 t8 -> 10 x 16 t8 네모 (fix1 식 그대로)
I_fl, M_net, r_pad, gap = 2.367, 13.73, 707.0, 0.30
lever_rod = 50.0 * 320.0 / math.hypot(18.0, 320.0)
E_u = 0.0981 * (56 + 7.66 * 70.0) / (0.137505 * (254 - 2.54 * 70.0))


def pad_model(t, A, perim, v_rod=None, hand=False):
    S = A / (perim * t); Ec = E_u * (1 + 2 * S * S); k1 = Ec * A / t; ktot = 2 * k1
    Kth = ktot * 1e3 * (r_pad / 1e3) ** 2
    if hand:
        F_one = 0.6 * (100.0 * 0.710 + M_net) / (r_pad / 1e3)
    else:
        w = v_rod / lever_rod; KE = 0.5 * I_fl * w * w; th0 = gap / r_pad
        x = (M_net + math.sqrt(M_net ** 2 + 2 * Kth * (KE + M_net * th0))) / Kth
        F_one = 0.6 * ktot * x * r_pad
    return {'형상계수': round(S, 3), 'Ec MPa': round(Ec, 2), 'k 한 개 N/mm': round(k1, 1), 'F 한쪽 N': round(F_one, 1), '눌림 mm': round(F_one / k1, 2), '변형률': round(F_one / k1 / t, 3), '면압 MPa': round(F_one / A, 2)}


def pad_set(t, A, perim):
    return {'운전 20 mm/s': pad_model(t, A, perim, 20.0), '오조작 31 mm/s': pad_model(t, A, perim, 31.0), '오조작 손 100 N 위로': pad_model(t, A, perim, hand=True)}


for n, yb in (('P_RX12C1_BUMP_PAD_A', [-456.0, -440.0]), ('P_RX12C1_BUMP_PAD_B', [-1060.0, -1044.0])):
    gp = GEO[n]['new']
    assert gp['size'] == [10.0, 16.0, 8.0] and gp['cyl'] == [] and gp['bbox'][1] == yb and gp['bbox'][2] == [-36.3, -28.3], gp['bbox']
gb = GEO['P_RX12C1_BUMP_BRKT_A']
assert ('Z', -28.0) in [tuple(x) for x in gb['planes_new']]
now = pad_set(8.0, 160.0, 52.0)
pd = {'E MPa(A70, Gent)': round(E_u, 3), '한도': '되풀이 ≤ 0.25 · 한 번 ≤ 0.40(일반 설계 지침 — models.json)', '지금 10 x 16 t8': now, '전 Ø10 t8(v2.33.1)': pad_set(8.0, math.pi * 25.0, math.pi * 10),
      '패드 윗면 ~ 턱 밑면 틈 mm': round(-28.0 - (-28.3), 2)}
Z_tooth = 24.0 * 8.0 ** 2 / 6
F_run, F_mis = now['운전 20 mm/s']['F 한쪽 N'], max(now['오조작 31 mm/s']['F 한쪽 N'], now['오조작 손 100 N 위로']['F 한쪽 N'])
pd['브래킷 턱(두께 8, 폭 24, 팔 8, Kt 2.5)'] = {'운전 MPa · SF': [round(F_run * 8.0 * 2.5 / Z_tooth, 1), sf(SY_AL, F_run * 8.0 * 2.5 / Z_tooth)], '오조작 MPa · SF': [round(F_mis * 8.0 * 2.5 / Z_tooth, 1), sf(SY_AL, F_mis * 8.0 * 2.5 / Z_tooth)]}
# 러그 · 세움 · 볼트 · 막대: 형상 그대로, 응력이 패드 힘에 비례 -> RX-12-C1 해석 1회차 값(204 · 307 N)을 지금 힘으로
OLDB = json.load(open(ROOT + '/fea/results/mech_RX-12-C1_fea1_handcalc.json', encoding='utf-8'))
sc = {}
for label, part, path in (('세움 순단면', 'P_RX12C1_BUMP_BRKT_A · B', ('BRKT', 'column_net')), ('러그 볼트 줄 순단면', 'P_RX12C1_BUMP_LUG_A · B', ('LUG', 'bolt_line')),
                          ('러그 모서리', 'P_RX12C1_BUMP_LUG_A · B', ('LUG', 'corner')), ('막대 굽힘', 'P_RX12C1_FLAP_BAR_XN', ('XN',))):
    o = OLDB
    for p in path: o = o[p]
    f0r = o['run'].get('F', 203.9); f0m = o['mis'].get('F', 306.8)
    if 'F_total' in o['run']: f0r, f0m = 203.9, 306.8
    sr, sm = round(o['run']['SF'] * f0r / F_run, 2), round(o['mis']['SF'] * f0m / F_mis, 2)
    sc[label] = {'전 SF(204 · 307 N)': [o['run']['SF'], o['mis']['SF']], '지금 SF(%s · %s N)' % (F_run, F_mis): [sr, sm]}
    row(part, '운전 %s N — %s(힘 비례로 다시)' % (F_run, label), sr, NEED_RUN, '[형상 그대로] RX-12-C1 해석 1회차 식')
    row(part, '오조작 %s N — %s(힘 비례로 다시)' % (F_mis, label), sm, NEED_MIS, '[형상 그대로] RX-12-C1 해석 1회차 식')
bl = OLDB['BRKT']['bolts_CB5_12']
sc['세움 볼트 미끄럼'] = {'전': [bl['slip_SF_run'], bl['slip_SF_mis']], '지금': [round(bl['slip_SF_run'] * 203.9 / F_run, 2), round(bl['slip_SF_mis'] * 306.8 / F_mis, 2)]}
row('CB5-12_RX12C1_BUMP x4', '운전 — 세움 볼트 미끄럼(힘 비례로 다시)', sc['세움 볼트 미끄럼']['지금'][0], NEED_RUN, '[형상 그대로]')
row('CB5-12_RX12C1_BUMP x4', '오조작 — 세움 볼트 미끄럼', sc['세움 볼트 미끄럼']['지금'][1], NEED_MIS, '[형상 그대로]')
tl = OLDB['LUG']['bolts_CB5_16_into_XN_tap']
h_l = hc.calc(5, 10, tl['T_one_mis_N'] * F_mis / 306.78, 4.5, '12.9', 'A5052', 8.5, 5.5, sf_min=NEED_MIS)
sc['러그 CB5-16(XN 탭, 물림 10) 오조작 당김 N · 나사 SF'] = [round(tl['T_one_mis_N'] * F_mis / 306.78, 1), min(h_l['sf_operating'].values())]
row('CB5-16 -> P_RX12C1_FLAP_BAR_XN 탭', '오조작 — 러그 볼트 나사(물림 10)', min(h_l['sf_operating'].values()), NEED_MIS, '[형상 그대로]')
pd['러그 · 세움 · 볼트 · 막대(힘 비례)'] = sc
R['P_RX12C1_BUMP_PAD'] = pd
row('P_RX12C1_BUMP_PAD_A · B', '운전 20 mm/s — 변형률 %s (한도 0.25)' % now['운전 20 mm/s']['변형률'], round(0.25 / now['운전 20 mm/s']['변형률'], 2), 1.0, '한도 ÷ 변형률. 전 0.284', limit=True)
row('P_RX12C1_BUMP_PAD_A · B', '오조작 31 mm/s — 변형률 %s (한도 0.40)' % now['오조작 31 mm/s']['변형률'], round(0.40 / now['오조작 31 mm/s']['변형률'], 2), 1.0, '한도 ÷ 변형률. 전 0.423', limit=True)
row('P_RX12C1_BUMP_PAD_A · B', '오조작 손 100 N 위로 — 변형률 %s (한도 0.40)' % now['오조작 손 100 N 위로']['변형률'], round(0.40 / now['오조작 손 100 N 위로']['변형률'], 2), 1.0, '', limit=True)
row('P_RX12C1_BUMP_BRKT_A · B', '운전 — 턱 뿌리(두께 8)', pd['브래킷 턱(두께 8, 폭 24, 팔 8, Kt 2.5)']['운전 MPa · SF'][1], NEED_RUN, '턱은 패드 자리(폭 24 · 내밈 13)가 정한다 — 과사양 아님')
row('P_RX12C1_BUMP_BRKT_A · B', '오조작 — 턱 뿌리', pd['브래킷 턱(두께 8, 폭 24, 팔 8, Kt 2.5)']['오조작 MPa · SF'][1], NEED_MIS, '턱은 패드 자리가 정한다 — 과사양 아님')

# ================================================================== 7) 윗 멈춤(그대로)
n7 = len(JUDGE)
exec(compile(SEC[7], 'detail_DP-6_handcalc.py(7절)', 'exec'), ns)
for i, j in enumerate(JUDGE):
    if (n0 <= i < n7 and not j['note'].startswith('[형상 그대로]') and not j['부품'].startswith(('STEP대기_MSTH5', 'P_RX12C1_BUMP', 'CB5-12_RX12C1', 'CB5-16 -> P_RX12C1', 'P_RX12C1_FLAP'))) or i >= n7:
        j['note'] = ('[형상 그대로] ' + re.sub(r'모델링부 값[^)]*\)\.?\s*', '', j['note'])).strip()

R['_judge'] = JUDGE
json.dump(R, open(ROOT + '/fea/results/detail_DP-6_handcalc1.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
bad = [j for j in JUDGE if j['판정'].startswith(('미달', '동작'))]
near = [j for j in JUDGE if '+10 %' in j['판정']]
print('판정', len(JUDGE), '줄 · 미달/동작', len(bad), '· 기준 +10 % 안', len(near), '· 참고', len([j for j in JUDGE if j['판정'].startswith('참고')]))
for j in bad + near: print(' ', j['SF'], '/', j['필요'], '|', j['판정'][:10], '|', j['부품'][:30], '|', j['경우'][:60])
key = [j for j in JUDGE if any(s in j['경우'] for s in ('플랜지 첫 볼트 줄(표 모델: M', '짧은 다리 굽힘', '변형률', '팔 블록 면 전단', '굽힘 구석(표 모델'))]
for j in key[:10]: print('  핵심', j['SF'], '/', j['필요'], '|', j['부품'][:26], '|', j['경우'][:58])
