# -*- coding: utf-8 -*-
"""DP-6 수정 1회차 손계산(E-22) — 해석부 케이스(fea/cases/detail_DP-6_handcalc.py)의 식을 바뀐 형상에 그대로 푼다.
바뀐 것만: (1) HMI 판 t5 R5 · 첫 볼트 줄 굽힘 끝에서 26 · 줄 간격 20 (2) 팔 뿌리 높이 80 한 장 L (3) 완충 패드 10 x 16 t8 (4) 맞춤 핀 재질.
하중 · 고정 · 접촉은 fea/models.json 표 그대로(손 100 N D-38 임시, 누름 30 N · 패널 2.0 kg 설계안 임시, T너트 예압 4 kN · 마찰 0.15 D-54 임시).
FEA 못 함 — 환경 없음(자료대기 D-16).
usage: python -X utf8 -B tools/gen_detail_dp6_fix1/hc1.py <changed_now.json> <out.json> <핀 재질 이름> <핀 항복 MPa>"""
import json, math, sys
sys.path.insert(0, 'C:/Users/hyeun/OneDrive/Documents/workspace/MechDesign_Engine/engine/tools')
import handcalc as hc
CH = json.load(open(sys.argv[1], encoding='utf-8'))
ALL = dict(CH['new']); ALL.update(CH['changed'])
mass = lambda n: ALL[n]['mass'] / 1000.0
G = 9.80665
SY_SUS, SY_AL, SY_SCM = 205.0, 195.0, 785.0
TAU, KT, R_HEAD = 0.577, 1.3, 4.25
FV, MU = 4000.0, 0.15
BOLT_SHEAR = TAU * 1100.0 * 14.2
R = {'_식 출처': 'fea/cases/detail_DP-6_handcalc.py (v2.33.1) 의 plate() · flange_width() · 고칠 안 (나) · pad_model() · 맞춤 핀 줄', '_해석': '해석 못 함 — 환경 없음(자료대기 D-16)'}
J = []
sf = lambda sy, s: round(sy / s, 2)


def row(part, case, value, need, note=''):
    J.append({'부품': part, '경우': case, '값': value, '필요': need, '판정': '됨' if value >= need else '미달', 'note': note})


# ---------------------------------------------------------------- 1) HMI 판 t5 R5
t = 5.0; H_PL = 214.0
Y_TAN, Y1, Y2, Y_ARM_END = -455.0, -429.0, -409.0, -452.0
a_far, a_mid = 1442.0 - 1162.5, 1306.0 - 1162.5


def flange_width(x_row, z_span=40.0, dw=8.5, hmax=H_PL):
    one = dw + 2 * x_row
    return min(hmax, z_span + one if one >= z_span else 2 * one)


def plate(F, a, x_row):
    w = flange_width(x_row)
    s_b = KT * 6 * F * a / (H_PL * t * t); s_f = 6 * F * a / (w * t * t)
    return {'플랜지 유효 폭': round(w, 1), '굽힘 구석 MPa': round(s_b, 1), 'SF 굽힘 구석': sf(SY_SUS, s_b), '플랜지 첫 볼트 줄 MPa': round(s_f, 1), 'SF 플랜지': round(SY_SUS / s_f, 3)}


x1 = Y1 - Y_TAN
P = {'t': t, '첫 줄 ~ 굽힘 안쪽 끝': x1, '손 100 N 먼 끝(오조작)': plate(100.0, a_far, x1), '누름 30 N 먼 끝(운전)': plate(30.0, a_far, x1), '손 100 N 가운데': plate(100.0, a_mid, x1)}
M_far = 100.0 * a_far
row_gap = Y2 - Y1
T_pull = M_far / row_gap / 2                                              # 당김: 첫 줄 2개, 받침은 둘째 줄(표 모델과 같은 가정 — 줄 간격이 30 -> 20)
T_pull_end = M_far / ((-395.0) - Y1) / 2                                  # 참고: 받침을 플랜지 끝(Y -395)으로 보면
a1, a2 = Y1 - Y_ARM_END, Y2 - Y_ARM_END
T_push = M_far * a2 / (a1 ** 2 + a2 ** 2) / 2                             # 누름: 받침점 = 팔 끝 모서리
W3 = 3 * G * (2.0 + mass('P_M08_HMI_PLATE_SM'))
hb = hc.calc(5, 8.5, T_pull, 4.0, '12.9', 'SS400', 8.5, 5.5, sf_min=2.0)
P['플랜지 볼트 CB5-16 x4'] = {'당김 첫 줄 볼트 하나 N(받침 = 둘째 줄, 간격 %g)' % row_gap: round(T_pull, 1), '참고: 받침 = 플랜지 끝': round(T_pull_end, 1), '누름 둘째 줄 볼트 하나 N': round(T_push, 1),
                            'handcalc(물림 8.5, T너트 SS400, 4 N·m)': hb, '무게 3 g N': round(W3, 1)}
P['질량 kg'] = round(mass('P_M08_HMI_PLATE_SM'), 3)
I_pl = H_PL * t ** 3 / 12
P['처짐 mm(외팔, 판 전체 폭, E 193 GPa)'] = {'손 100 N 먼 끝': round(100.0 * a_far ** 3 / (3 * 193000.0 * I_pl), 2), '누름 30 N 먼 끝': round(30.0 * a_far ** 3 / (3 * 193000.0 * I_pl), 2)}
R['P_M08_HMI_PLATE_SM'] = P
row('P_M08_HMI_PLATE_SM', '손 100 N 먼 끝 — 굽힘 구석(표 모델, 폭 214 · Kt 1.3)', P['손 100 N 먼 끝(오조작)']['SF 굽힘 구석'], 2.0)
row('P_M08_HMI_PLATE_SM', '손 100 N 먼 끝 — 플랜지 첫 볼트 줄(표 모델: M 전부 · 볼트 2 + 45도 폭 %s)' % P['손 100 N 먼 끝(오조작)']['플랜지 유효 폭'], P['손 100 N 먼 끝(오조작)']['SF 플랜지'], 2.0, 't4 · 첫 줄 11 에서 1.195')
row('P_M08_HMI_PLATE_SM', '누름 30 N 먼 끝 — 굽힘 구석', P['누름 30 N 먼 끝(운전)']['SF 굽힘 구석'], 3.0)
row('P_M08_HMI_PLATE_SM', '누름 30 N 먼 끝 — 플랜지 첫 볼트 줄', P['누름 30 N 먼 끝(운전)']['SF 플랜지'], 3.0)
row('CB5-16_M08_PX_HMI x4 + HNTT8-5', '손 100 N — 나사(T너트, 물림 8.5)', min(hb['sf_operating'].values()), 2.0, '볼트 당김 %d N(줄 간격 20)' % T_pull)

# ---------------------------------------------------------------- 2) 팔 뿌리 — 높이 80 한 장 L P_M08_HMI_LBRK_RT_SM
m_panel, m_plate, m_arm = 2.0, mass('P_M08_HMI_PLATE_SM'), mass('HFS8-4080-562_M08_HMI')
caps = [n for n in CH['new'] if n.startswith('HFC8-4080-B')]
m_cap = mass(caps[0]) if caps else 0.0
lev_pl, lev_arm, lev_cap = 590.0, 110.0 - (110.0 + Y_ARM_END) / 2, 110.0 - Y_ARM_END + 1.5
M1g = G * ((m_panel + m_plate) * lev_pl + m_arm * lev_arm + m_cap * lev_cap)
V1g = G * (m_panel + m_plate + m_arm + m_cap)
CASES = {'운전 3 g': (3 * M1g, 3 * V1g, 2.0), '운전 1 g + 누름 30 N': (M1g + 30.0 * 632.0, V1g + 30.0, 3.0), '오조작 1 g + 손 100 N': (M1g + 100.0 * 632.0, V1g + 100.0, 2.0)}
Y_A, Y_B = 50.0, 84.0                     # 팔 쪽 볼트 두 줄(옆 홈 Z 420 · 460 에 2개씩)
HOLE = 26.0                               # 짧은 다리 구멍 ~ 바깥 구석 (M-04 구멍-굽힘선 >= 2t + R = 18 을 지키는 가장 가까운 자리, 해석부 안은 20)
t_L, r_L, h_L = 6.0, 6.0, 80.0
arm_s = HOLE - (t_L + r_L) - R_HEAD
Z_LO, Z_HI = 12.0, 68.0                   # 짧은 다리 구멍 높이(팔 밑 모서리 Z 400 기준) — Z 412 · 468 (구멍 가장자리 ~ 판 끝 9.25 >= 1.5t, 해석부 안은 410 · 470 = 7.25)
w_s = (Z_HI - Z_LO) / 2 + min(Z_LO, R_HEAD + arm_s)    # 해석부 안과 같은 규칙: 가운데 쪽 = 볼트 간격의 반 + 끝 쪽 min(끝까지, 머리 + 45도)
root = {'질량 kg(패널 임시 · 판 · 팔 · 캡)': [m_panel, round(m_plate, 3), round(m_arm, 3), round(m_cap, 4)], 'M1g N·mm': round(M1g), 'V1g N': round(V1g, 1),
        '옛 값(v2.33.1) M1g N·mm': 29632, '자리': {'팔 쪽 볼트 Y': [Y_A, Y_B], '짧은 다리 구멍 ~ 구석': HOLE, '짧은 다리 굽힘 팔': arm_s, '짧은 다리 유효 폭': w_s}}
for k, (M, V, need) in CASES.items():
    Rb = M / (Y_B - Y_A) / 2 + V / 4                      # 볼트 하나 세로 힘: 돌림 짝힘(두 줄 x 간격 34) + 세로 힘 4등분
    s_long = 6 * M / (t_L * h_L ** 2)                     # 긴 다리(높이 80) 면 안 굽힘
    T_top = M * Z_HI / (Z_HI ** 2 + Z_LO ** 2)            # 받침판 쪽 위 볼트(Z 468): 받침 = 팔 밑 모서리 Z 400
    s_short = 6 * T_top * arm_s / (w_s * t_L ** 2) * KT
    tap = hc.calc(5, 10.0, T_top, 4.5, '12.9', 'A5052', 8.5, 5.5, sf_min=need)
    d_near = math.hypot(1231.0 - 1210.0, 530.0 - 468.0)
    s_mt = 6 * T_top * (d_near - 20.0) / (150.0 * 100.0)
    d = {'M N·mm': round(M), 'V N': round(V, 1), '팔 쪽 볼트 하나 세로 힘 N': round(Rb), '볼트 전단 SF': round(BOLT_SHEAR / Rb, 2), '긴 다리 면 안 굽힘 MPa · SF': [round(s_long, 1), sf(SY_SUS, s_long)],
         '받침판 쪽 볼트 당김 N': round(T_top), '짧은 다리 굽힘 MPa · SF': [round(s_short, 1), sf(SY_SUS, s_short)], '받침판 탭 M5 관통 10 — 나사 SF(최소)': min(tap['sf_operating'].values()),
         '받침판 굽힘 어림 MPa · SF(탭 ~ 가까운 보 볼트 %.1f, 폭 150)' % d_near: [round(s_mt, 1), sf(SY_AL, s_mt)]}
    d['형상 길 SF(가장 약한 고리)'] = min(d['볼트 전단 SF'], d['긴 다리 면 안 굽힘 MPa · SF'][1], d['짧은 다리 굽힘 MPa · SF'][1], d['받침판 탭 M5 관통 10 — 나사 SF(최소)'], d['받침판 굽힘 어림 MPa · SF(탭 ~ 가까운 보 볼트 %.1f, 폭 150)' % d_near][1])
    root[k] = d
    row('HMI 팔 뿌리(P_M08_HMI_LBRK_RT_SM + CB5-16 6 + T너트 4)', k + ' — 형상 길만(가장 약한 고리)', d['형상 길 SF(가장 약한 고리)'], need,
        '볼트 전단 %s · 긴 다리 %s · 짧은 다리 %s · 탭 나사 %s. T너트 · 홈 턱 허용 하중은 카탈로그 값 없음(D-54)' % (d['볼트 전단 SF'], d['긴 다리 면 안 굽힘 MPa · SF'][1], d['짧은 다리 굽힘 MPa · SF'][1], d['받침판 탭 M5 관통 10 — 나사 SF(최소)']))
root['참고: 짧은 다리 구멍을 해석부 안대로 구석에서 20 에 두면'] = {'굽힘선 ~ 구멍 가장자리': round(20 - 2.75 - 12 + math.pi / 4 * (6 + 0.44 * 6), 2), '필요(M-04 2t + R)': 18.0}
R['HMI_arm_root'] = root

# ---------------------------------------------------------------- 3) 완충 패드 10 x 16 t8 (fix1 식 그대로)
I_fl, M_net, r_pad, gap = 2.367, 13.73, 707.0, 0.30
lever_rod = 50.0 * 320.0 / math.hypot(18.0, 320.0)
E_u = 0.0981 * (56 + 7.66 * 70.0) / (0.137505 * (254 - 2.54 * 70.0))


def pad_model(tt, A, perim, v_rod=None, hand=False):
    S = A / (perim * tt); Ec = E_u * (1 + 2 * S * S); k1 = Ec * A / tt; ktot = 2 * k1
    Kth = ktot * 1e3 * (r_pad / 1e3) ** 2
    if hand:
        F_one = 0.6 * (100.0 * 0.710 + M_net) / (r_pad / 1e3)
    else:
        w = v_rod / lever_rod; KE = 0.5 * I_fl * w * w; th0 = gap / r_pad
        x = (M_net + math.sqrt(M_net ** 2 + 2 * Kth * (KE + M_net * th0))) / Kth
        F_one = 0.6 * ktot * x * r_pad
    return {'형상계수': round(S, 3), 'Ec MPa': round(Ec, 2), 'k 한 개 N/mm': round(k1, 1), 'F 한쪽 N': round(F_one, 1), '눌림 mm': round(F_one / k1, 2), '변형률': round(F_one / k1 / tt, 3)}


pd = {'지금 10 x 16 t8': {'운전 20 mm/s': pad_model(8.0, 160.0, 52.0, 20.0), '오조작 31 mm/s': pad_model(8.0, 160.0, 52.0, 31.0), '오조작 손 100 N 위로': pad_model(8.0, 160.0, 52.0, hand=True)},
      '전 Ø10 t8(v2.33.1)': {'운전 20 mm/s': pad_model(8.0, math.pi * 25, math.pi * 10, 20.0), '오조작 31 mm/s': pad_model(8.0, math.pi * 25, math.pi * 10, 31.0)}}
now = pd['지금 10 x 16 t8']
Z_tooth = 24.0 * 8.0 ** 2 / 6
F_run, F_mis = now['운전 20 mm/s']['F 한쪽 N'], max(now['오조작 31 mm/s']['F 한쪽 N'], now['오조작 손 100 N 위로']['F 한쪽 N'])
pd['브래킷 턱(두께 8, 폭 24, 팔 8, Kt 2.5)'] = {'운전 MPa · SF': [round(F_run * 8.0 * 2.5 / Z_tooth, 1), sf(SY_AL, F_run * 8.0 * 2.5 / Z_tooth)], '오조작 MPa · SF': [round(F_mis * 8.0 * 2.5 / Z_tooth, 1), sf(SY_AL, F_mis * 8.0 * 2.5 / Z_tooth)]}
R['P_RX12C1_BUMP_PAD'] = pd
J.append({'부품': 'P_RX12C1_BUMP_PAD_A · B', '경우': '운전 20 mm/s — 변형률(한도 0.25)', '값': now['운전 20 mm/s']['변형률'], '필요': '≤ 0.25', '판정': '됨' if now['운전 20 mm/s']['변형률'] <= 0.25 else '미달', 'note': 'Ø10 t8 에서 0.284'})
J.append({'부품': 'P_RX12C1_BUMP_PAD_A · B', '경우': '오조작 31 mm/s — 변형률(한도 0.40)', '값': now['오조작 31 mm/s']['변형률'], '필요': '≤ 0.40', '판정': '됨' if now['오조작 31 mm/s']['변형률'] <= 0.40 else '미달', 'note': 'Ø10 t8 에서 0.423'})
row('P_RX12C1_BUMP_BRKT_A · B', '운전 — 턱 뿌리(두께 8)', pd['브래킷 턱(두께 8, 폭 24, 팔 8, Kt 2.5)']['운전 MPa · SF'][1], 3.0)
row('P_RX12C1_BUMP_BRKT_A · B', '오조작 — 턱 뿌리', pd['브래킷 턱(두께 8, 폭 24, 팔 8, Kt 2.5)']['오조작 MPa · SF'][1], 2.0)

# ---------------------------------------------------------------- 4) 맞춤 핀 Ø5 x2 — 재질만 바뀜(형상 그대로). 핀 하나 힘은 해석부 값(직접 전단 + 핀 P 치우침 돌림)
pin_mat, pin_sy = sys.argv[3], float(sys.argv[4])
A5 = math.pi * 2.5 ** 2
F_op, F_mis = 1908.0, 1497.0
R['STEP대기_MSTH5-45_DP6'] = {'재질(모델)': pin_mat, '쓴 항복 MPa': pin_sy, '핀 하나 N(운전 -90도 · 오조작 0도 — 해석부 3-4 표)': [F_op, F_mis], '전단 MPa': [round(F_op / A5, 1), round(F_mis / A5, 1)],
                              'SF 운전 · 오조작': [sf(TAU * pin_sy, F_op / A5), sf(TAU * pin_sy, F_mis / A5)], '필요한 항복(운전 SF 3) MPa': round(3 * F_op / A5 / TAU),
                              'note': '형번 MSTH5-45 는 미루어 붙인 이름 — 카탈로그에서 형번 · 재질 · 경도를 확인해야 한다(자료대기). 구멍 지압(팔 블록 4.6 · 귀판 3.22)은 형상이 그대로라 해석부 값 그대로'}
row('STEP대기_MSTH5-45_DP6 x2', '운전 -90도 — 팔 블록 면 전단(직접 + 돌림, 핀만)', sf(TAU * pin_sy, F_op / A5), 3.0, '재질 %s(항복 %g MPa 로 봄 — 카탈로그 확인 전). S45C 345 에서는 2.05' % (pin_mat, pin_sy))
row('STEP대기_MSTH5-45_DP6 x2', '오조작 0도 — 팔 블록 면 전단', sf(TAU * pin_sy, F_mis / A5), 2.0)
R['_judge'] = J
json.dump(R, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for j in J: print(j['판정'], '|', j['부품'][:44], '|', j['경우'][:60], '|', j['값'], '/', j['필요'])
