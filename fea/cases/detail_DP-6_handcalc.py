# -*- coding: utf-8 -*-
"""DP-6 해석부 손계산(v2.33.1) — HMI · 라이트 커튼 받침 · 받이 L · 플랩(가스 스프링 받이 · 완충 패드 · 윗 멈춤).
FEA 못 함 — 환경 없음(자료대기 D-16). CAD 안 씀.
입력: fea/results/detail_DP-6_stepgeo.json(바뀐 STEP 17 + 그대로인 T형 L · H형 L 2), tools/out/signatures.json(v2.33.1, 해시 947b15bb3d7b095f),
      tools/out/mech_RX-12-C1/r2_gasspring.json(가스 스프링 힘 표), 앞 케이스 식(detail_2026-11-28_handcalc.py · mech_RX-12-C2_handcalc.py ·
      mech_RX-DC-02_fea_handcalc.py · mech_RX-12-C1_fix1_handcalc.py · mech_RX-12-C1_fea1_handcalc.py)
하중 · 고정 · 접촉: fea/models.json 표 그대로. 표의 식을 지금 형상(재서 얻은 자리)에 다시 푼다. 표에서 달라진 것(이유는 보고서 0절):
  (1) 핀 P — 외팔 -> 양쪽 받침(형상이 바뀜). (2) 귀판 맞춤 핀 — 새 줄(직접 전단 + 핀 P 치우침이 만드는 돌림).
  (3) 팔 뿌리 — 새 형상 받침 길(T형 L 2)을 L 자체의 전달(긴 다리 면 안 굽힘 -> 짧은 다리 비틀림)까지 본다.
  (4) 패드 — 두께가 바뀌면 형상계수도 바뀐다(fix1 식 그대로 t8에).
판정(요구서 6-1 = M-09 기본값): 운전 SF 3, 오조작 SF 2, SF < 1.2 = 영구 변형(동작). 과사양 = 지배하는 경우의 SF가 필요치의 3배 이상.
실행: python -X utf8 -B fea/cases/detail_DP-6_handcalc.py -> fea/results/detail_DP-6_handcalc.json"""
import json, math, sys
ROOT = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP'
sys.path.insert(0, 'C:/Users/hyeun/OneDrive/Documents/workspace/MechDesign_Engine/engine/tools')
import handcalc as hc
GEO = json.load(open(ROOT + '/fea/results/detail_DP-6_stepgeo.json', encoding='utf-8'))
SIG = json.load(open(ROOT + '/tools/out/signatures.json', encoding='utf-8'))
assert SIG['doc'].replace('\\', '/').endswith('FSAP_v2.33.1.sc') and SIG['doc_hash'] == '947b15bb3d7b095f', (SIG['doc'], SIG['doc_hash'])
PARTS = SIG['parts']
GS = json.load(open(ROOT + '/tools/out/mech_RX-12-C1/r2_gasspring.json', encoding='utf-8'))

G = 9.80665
SY_SUS, E_SUS, G_SUS = 205.0, 193000.0, 77000.0
SY_AL, E_AL, G_AL = 195.0, 70300.0, 26400.0
SY_SCM, SY_S45C = 785.0, 345.0
TAU = 0.577
KT, R_HEAD = 1.3, 4.25
FV, MU = 4000.0, 0.15            # D-54: T너트 + CB5 4 N·m -> 4 kN, 마찰 0.15
BOLT_SHEAR = TAU * 1100.0 * 14.2   # CB5 12.9 나사부 전단(모델링부 값 9,013 N과 같은 식)
NEED_RUN, NEED_MIS = 3.0, 2.0
R = {'_doc': SIG['doc'].replace('\\', '/'), '_doc_hash': SIG['doc_hash'],
     '_assume': {'SUS304 · A5052 · SCM435 · S45C 항복': [SY_SUS, SY_AL, SY_SCM, SY_S45C], '전단 항복 비': TAU,
                 '손 오조작 N(D-38 임시)': 100.0, '화면 누름 N(설계안 임시)': 30.0, 'HMI 패널 kg(설계안 임시 — 모델 4.28 kg은 기본 재질)': 2.0,
                 'T너트 예압 N · 마찰(D-54 임시)': [FV, MU], '탭 조임 N·m(K 0.2)': 4.5, '굽힘 구석 Kt': KT, '무게 배수(운전)': 3}}
JUDGE = []


def sf(sy, s): return round(sy / s, 2) if s > 0 else None


def sig(name):
    hit = [v for v in PARTS.values() if v['name'] == name]
    assert len(hit) == 1, (name, len(hit)); return hit[0]


def cyl(part, axis, r):
    return [c for c in GEO[part]['new']['cyl'] if c['axis'] == axis and abs(c['r'] - r) < 1e-6]


def verdict(v, need):
    if need == 1.0: return '됨' if v >= 1.0 else '미달(조임)'
    if v < 1.2: return '동작(영구 변형, SF < 1.2)'
    if v < need: return '미달'
    if v < 1.1 * need: return '됨(기준 +10 % 안 — FEA 확인 대상, 환경 없음 D-16)'
    if v >= 3 * need: return '됨(과사양 note)'
    return '됨'


def row(part, case, value, need, note='', judge=True, limit=False):
    v = ('됨' if value >= 1.0 else '미달(변형률 한도 넘음)') if limit else (verdict(value, need) if judge else '참고(판정 아님)')
    JUDGE.append({'부품': part, '경우': case, 'SF': value, '필요': need, '판정': v, 'note': note})


# ================================================================== 1) HMI 판 P_M08_HMI_PLATE_SM (SUS304 t2 -> t4 R4, 플랜지 볼트 2 -> 4)
g = GEO['P_M08_HMI_PLATE_SM']['new']
t_pl = 4.0
assert g['bbox'] == [[1161.0, 1442.0], [-465.0, -400.0], [343.0, 557.0]]
bend = [c for c in g['cyl'] if c['axis'] == 'Z']
assert sorted(c['r'] for c in bend) == [4.0, 8.0] and bend[0]['center'] == (1169.0, -457.0) or tuple(bend[0]['center']) == (1169.0, -457.0)
fl_holes = sorted((c['center'][0], c['center'][1]) for c in cyl('P_M08_HMI_PLATE_SM', 'X', 2.75))
assert fl_holes == [(-446.0, 420.0), (-446.0, 460.0), (-416.0, 420.0), (-416.0, 460.0)], fl_holes
Y_TAN = -457.0                                   # 굽힘 안쪽 끝(플랜지 평면이 시작하는 곳) = 팔 끝면 Y
a_far, a_mid = 1442.0 - 1163.0, 1306.0 - 1163.0  # 표의 팔(하중점 ~ 플랜지 두께 가운데)
H_PL, H_ARM = 557.0 - 343.0, 80.0                # 판 높이 214, 팔이 받치는 높이 Z 400~480


def flange_width(x_row, z_span=40.0, dw=8.5, hmax=H_PL):
    """표 모델 '플랜지 유효 폭 = 볼트 2 + 45도': 굽힘 끝에서 첫 줄까지 x. 두 볼트 퍼짐이 겹치면 이어 붙인다."""
    one = dw + 2 * x_row
    return min(hmax, z_span + one if one >= z_span else 2 * one)


def plate(t, x_row, F, a):
    w = flange_width(x_row)
    s_bend = KT * 6 * F * a / (H_PL * t * t)
    s_fl = 6 * F * a / (w * t * t)
    return {'t': t, '첫 줄 ~ 굽힘 끝': x_row, '플랜지 유효 폭': round(w, 1), '굽힘 구석 MPa': round(s_bend, 1), 'SF 굽힘 구석': sf(SY_SUS, s_bend),
            '플랜지 첫 볼트 줄 MPa': round(s_fl, 1), 'SF 플랜지': round(SY_SUS / s_fl, 3)}


x1 = -446.0 - Y_TAN        # 11
P1 = {'표 모델(detail_2026-11-28_handcalc.py 식, 지금 형상)': {
    '손 100 N 먼 끝(오조작)': plate(4.0, x1, 100.0, a_far), '누름 30 N 먼 끝(운전)': plate(4.0, x1, 30.0, a_far),
    '손 100 N 가운데': plate(4.0, x1, 100.0, a_mid), '누름 30 N 가운데': plate(4.0, x1, 30.0, a_mid)},
    '옛 형상 t2 · 한 줄(Y -431, 굽힘 끝에서 26) 같은 식': plate(2.0, 26.0, 100.0, a_far),
    '모델링부 값': {'플랜지 3.92 = t2 값 0.49 x 4 x 두 줄 2': '두 줄은 모멘트가 지나는 길에 앞뒤로 놓여 있다(나란히가 아니다). 굽힘 끝 ~ 첫 줄 사이에는 가로 힘이 없어 '
                    '당김 방향에서 모멘트 전부가 첫 줄을 지난다. 첫 줄이 굽힘 끝에서 26 -> 11로 당겨져 45도 폭도 100 -> 61로 줄었다'}}
I_pl = H_PL * t_pl ** 3 / 12
P1['처짐 mm(외팔, 판 전체 폭)'] = {'손 100 N 먼 끝': round(100.0 * a_far ** 3 / (3 * E_SUS * I_pl), 2), '누름 30 N 먼 끝': round(30.0 * a_far ** 3 / (3 * E_SUS * I_pl), 2),
                             '누름 30 N 가운데': round(30.0 * a_mid ** 3 / (3 * E_SUS * I_pl), 3)}
# ---- 보충(참고): 팔이 받치는 높이는 80뿐. 팔 밖 플랜지(위 77 · 아래 57)는 비틀림으로 몫을 나른다.
#      패널이 판을 단단히 잡는다고 보고(굽힘 선 기울기 같음), 굽힘 띠 = 돌림 스프링, 겉도는 플랜지 = 탄성 받침 위 비틀림 막대
Ip = t_pl ** 3 / 12
L_arc = math.pi / 2 * 6.0                          # 굽힘 가운데 반지름 6
L_flat = 1170.0 - 1169.0                           # 패널 끝 X 1170 ~ 굽힘 시작 X 1169
k_free = E_SUS * Ip / (L_flat + L_arc)             # 겉도는 구역 · 누름 방향 팔 구역(플랜지가 팔에 눌림)
k_pull = E_SUS * Ip / (L_flat + L_arc + x1)        # 당김 방향 팔 구역(첫 줄까지 떠 있음)
J_fl = 65.0 * t_pl ** 3 / 3 * (1 - 0.63 * t_pl / 65.0)
lam = math.sqrt(G_SUS * J_fl / k_free)
top, bot = 557.0 - 480.0, 400.0 - 343.0
c_top, c_bot = k_free * lam * math.tanh(top / lam), k_free * lam * math.tanh(bot / lam)
M_far = 100.0 * a_far
sup = {}
for name, k_arm in (('당김(-Y)', k_pull), ('누름(+Y)', k_free)):
    tot = k_arm * H_ARM + c_top + c_bot
    sh_arm, sh_top, sh_bot = k_arm * H_ARM / tot, c_top / tot, c_bot / tot
    d = {'팔 구역 몫': round(sh_arm, 3), '위 겉도는 플랜지 몫': round(sh_top, 3), '아래 몫': round(sh_bot, 3)}
    tau_o = sh_top * M_far / (65.0 * t_pl ** 2 / 3 * (1 - 0.63 * t_pl / 65.0))
    d['겉도는 플랜지 비틀림 MPa · SF'] = [round(tau_o, 1), sf(TAU * SY_SUS, tau_o)]
    if '당김' in name:
        s_row = 6 * sh_arm * M_far / (flange_width(x1) * 16.0)
        Pb = sh_top * M_far / 30.0 + sh_arm * M_far / 30.0 / 2          # 첫 줄 볼트 하나: 옆에서 오는 비틀림 짝힘 + 제 몫 당김
        s_loc = 1.5 * Pb / 16.0                                          # 머리 둘레 고리 판(b/a 약 5) 어림
        vm = math.sqrt((s_row + s_loc) ** 2 + 3 * tau_o ** 2)
        d.update({'첫 줄(폭 61, 팔 구역 몫만) MPa · SF': [round(s_row, 1), sf(SY_SUS, s_row)], '첫 줄 볼트 하나 당김 N': round(Pb, 0),
                  '머리 둘레 국부 더한 어림 MPa · SF': [round(vm, 1), sf(SY_SUS, vm)]})
    else:
        s_b = KT * 6 * sh_arm * M_far / (H_ARM * 16.0)
        d.update({'팔 구역 굽힘 구석(폭 80, Kt 1.3) MPa · SF': [round(s_b, 1), sf(SY_SUS, s_b)]})
    sup[name] = d
sup['전부 팔 높이 80으로(가장 불리)'] = {'첫 줄 폭 80 MPa · SF': [round(6 * M_far / (80.0 * 16), 1), sf(SY_SUS, 6 * M_far / (80.0 * 16))]}
sup['고르게 퍼짐(가장 유리 = 붕괴 하한)'] = {'굽힘 구석 MPa · SF': [round(KT * 6 * M_far / (H_PL * 16), 1), sf(SY_SUS, KT * 6 * M_far / (H_PL * 16))]}
sup['_식'] = {'굽힘 띠 돌림 강성 N·mm/rad/mm(겉도는 구역 · 당김 팔 구역)': [round(k_free), round(k_pull)], '플랜지 띠 65 x 4 비틀림 J mm4': round(J_fl), '특성 길이 mm': round(lam, 1)}
P1['보충(참고) — 팔 높이 80 밖 플랜지의 비틀림 몫'] = sup
# ---- 고칠 안(표 모델)
P1['고칠 안(표 모델, 손 100 N 먼 끝)'] = {('t%g · 첫 줄 %g' % (t, x)): plate(t, x, 100.0, a_far) for t, x in ((4.0, 11.0), (4.0, 26.0), (5.0, 11.0), (5.0, 26.0), (6.0, 11.0), (6.0, 26.0))}
P1['고칠 안 질량 kg'] = {'t4(지금)': round(sig('P_M08_HMI_PLATE_SM')['mass'] / 1000, 3), 't5': round(sig('P_M08_HMI_PLATE_SM')['mass'] / 1000 * 1.25, 2), 't6': round(sig('P_M08_HMI_PLATE_SM')['mass'] / 1000 * 1.5, 2)}
# ---- 플랜지 볼트 CB5-16 x4 + HNTT8-5
T_pull = M_far / 30.0 / 2                                      # 당김: 첫 줄 2개, 받침은 둘째 줄 쪽(30)
T_push = M_far * 41.0 / (11.0 ** 2 + 41.0 ** 2) / 2             # 누름: 받침점 = 팔 끝 모서리 Y -457, 둘째 줄 팔 41
W3 = 3 * G * (2.0 + sig('P_M08_HMI_PLATE_SM')['mass'] / 1000)
P1['플랜지 볼트 CB5-16 x4'] = {'당김 첫 줄 볼트 하나 N': round(T_pull, 1), '누름 둘째 줄 볼트 하나 N': round(T_push, 1),
                            'handcalc(물림 9.0, T너트 SS400, 4 N·m)': hc.calc(5, 9.0, T_pull, 4.0, '12.9', 'SS400', 8.5, 5.5, sf_min=NEED_MIS),
                            '무게 3 g N': round(W3, 1), '무게가 만드는 면 밖 모멘트(팔 138) -> 볼트 당김 N/개': round(W3 * 138.0 / 40.0 / 2, 1),
                            '면 안 돌림(팔 49) -> 홈 방향(Y) 전단 N/개 · 마찰 600 N 대비': [round(W3 * 49.0 / (4 * 25.0) * 20.0 / 25.0, 1), round(MU * FV / (W3 * 49.0 / (4 * 25.0) * 20.0 / 25.0), 1)]}
R['P_M08_HMI_PLATE_SM'] = P1
tb = P1['표 모델(detail_2026-11-28_handcalc.py 식, 지금 형상)']
row('P_M08_HMI_PLATE_SM', '손 100 N 먼 끝 — 굽힘 구석(표 모델, 폭 214 · Kt 1.3)', tb['손 100 N 먼 끝(오조작)']['SF 굽힘 구석'], NEED_MIS,
    '보충: 팔 높이 80으로 몰린다고 보면 누름 방향 %s(패널이 단단하다는 가정)' % sup['누름(+Y)']['팔 구역 굽힘 구석(폭 80, Kt 1.3) MPa · SF'][1])
row('P_M08_HMI_PLATE_SM', '누름 30 N 먼 끝 — 굽힘 구석', tb['누름 30 N 먼 끝(운전)']['SF 굽힘 구석'], NEED_RUN, '운전 쪽은 과사양으로 보이나 지배는 오조작(손)')
row('P_M08_HMI_PLATE_SM', '손 100 N 먼 끝 — 플랜지 첫 볼트 줄(표 모델: M 전부 · 볼트 2 + 45도 폭 61)', tb['손 100 N 먼 끝(오조작)']['SF 플랜지'], NEED_MIS,
    '1.2 선에 걸림(경계). 참고 어림 %s ~ %s, 붕괴 하한 %s — 판 모형 FEA로 가릴 자리(환경 없음 D-16)' % (sup['당김(-Y)']['머리 둘레 국부 더한 어림 MPa · SF'][1], sup['당김(-Y)']['첫 줄(폭 61, 팔 구역 몫만) MPa · SF'][1],
                                                           sup['고르게 퍼짐(가장 유리 = 붕괴 하한)']['굽힘 구석 MPa · SF'][1]))
row('P_M08_HMI_PLATE_SM', '누름 30 N 먼 끝 — 플랜지 첫 볼트 줄(표 모델)', tb['누름 30 N 먼 끝(운전)']['SF 플랜지'], NEED_RUN)
row('CB5-16_M08_PX_HMI x4 + HNTT8-5', '손 100 N — 나사(T너트, 물림 9.0)', min(P1['플랜지 볼트 CB5-16 x4']['handcalc(물림 9.0, T너트 SS400, 4 N·m)']['sf_operating'].values()), NEED_MIS)

# ================================================================== 2) HMI 팔 뿌리 (H형 L 2 + T형 L 2 + 받침판)
gm = GEO['P_M08_HMI_MOUNT_ML']['new']
taps = sorted(tuple(c['center']) for c in cyl('P_M08_HMI_MOUNT_ML', 'Y', 2.1))
assert taps == [(1185.0, 370.0), (1185.0, 510.0), (1235.0, 420.0), (1235.0, 460.0)], taps
m_panel, m_plate, m_arm = 2.0, sig('P_M08_HMI_PLATE_SM')['mass'] / 1000, sig('HFS8-4080-567_M08_HMI')['mass'] / 1000
lev_pl, lev_arm = 590.0, 110.0 - (110.0 - 457.0) / 2      # 표의 590(패널 · 판), 팔 가운데 Y -173.5 -> 283.5
M1g = G * ((m_panel + m_plate) * lev_pl + m_arm * lev_arm)
V1g = G * (m_panel + m_plate + m_arm)
CASES = {'운전 3 g': (3 * M1g, 3 * V1g, NEED_RUN), '운전 1 g + 누름 30 N(아래)': (M1g + 30.0 * 632.0, V1g + 30.0, NEED_RUN), '오조작 1 g + 손 100 N(패널 끝 Y -522, 아래)': (M1g + 100.0 * 632.0, V1g + 100.0, NEED_MIS)}
# 길 1(마찰): 받침점 = 팔 밑 모서리 Z 400. 홈 방향(Y)으로 미끄러지는 T너트 3개 — H1(Z 480) · T형 L(Z 460 · 420). 높이에 비례해 걸린다
levs = [80.0, 60.0, 20.0]
M_slip1 = MU * FV * sum(x * x for x in levs) / max(levs)   # 맨 위가 먼저 미끄러질 때
M_slipA = MU * FV * sum(levs)                              # 셋 다 마찰 한도
# 길 2(형상): T형 L 팔 볼트(Y 50)가 홈 벽으로 세로 힘 R을 준다. 짝은 H형 L 팔 볼트 줄(Y 85) 또는 H1 굽힘 끝(Y 98) 접촉
Y_A, Y_B_bolt, Y_B_stiff = 50.0, 85.0, 98.0
# T형 L 자체: 긴 다리(팔 +X 면, 폭 30 · t6) 면 안 굽힘 -> 굽힘 선에서 짧은 다리(받침판 면, 폭 30 · t6)의 길이 방향 비틀림
b_L, t_L = 30.0, 6.0
arm_long = 110.0 - 12.0 - Y_A                  # 굽힘 끝(t + R = 12)까지 48
arm_T = 107.0 - Y_A                            # 짧은 다리 두께 가운데 Y 107까지 57
beta = 1 / 3 * (1 - 0.63 * t_L / b_L)          # 0.291(표의 '가로대 끝 비틀림'과 같은 계수)
T_y = TAU * SY_SUS * beta * b_L * t_L ** 2
T_p = TAU * SY_SUS * t_L ** 2 * (3 * b_L - t_L) / 6
R_y, R_p = T_y / arm_T, T_p / arm_T
R_open = FV * 15.0 / arm_T                     # 짧은 다리가 받침판에서 벌어지기 시작(볼트가 폭 가운데, 팔 15)
root = {'질량 kg(패널 임시 · 판 · 팔)': [m_panel, round(m_plate, 3), round(m_arm, 3)], 'M1g N·mm': round(M1g), 'V1g N': round(V1g, 1),
        '길 1 마찰 한도 N·mm(맨 위 T너트부터 · 셋 다)': [round(M_slip1), round(M_slipA)],
        'T형 L 하나가 받을 수 있는 세로 힘 N(짧은 다리 비틀림 탄성 · 소성 · 받침판에서 벌어짐)': [round(R_y), round(R_p), round(R_open)],
        '_식': 'τ = T/(β b t²), β %.3f, T = R x %g. 긴 다리 σ = 6·R·%g/(t·b²)' % (beta, arm_T, arm_long)}
for k, (M, V, need) in CASES.items():
    d = {'M N·mm': round(M), 'V N': round(V, 1), '길 1 마찰만 SF(맨 위부터 · 셋 다)': [round(M_slip1 / M, 2), round(M_slipA / M, 2)]}
    for tag, yb in (('짝 = H형 L 볼트 줄 Y 85', Y_B_bolt), ('짝 = H1 굽힘 끝 Y 98', Y_B_stiff)):
        Rl = (M - V * (110.0 - yb)) / (yb - Y_A) / 2
        s_long = 6 * Rl * arm_long / (t_L * b_L ** 2)
        tau = Rl * arm_T / (beta * b_L * t_L ** 2)
        M2y = 2 * R_y * (yb - Y_A) + V * (110.0 - yb)
        M2p = 2 * R_p * (yb - Y_A) + V * (110.0 - yb)
        d[tag] = {'T형 L 하나 세로 힘 R N': round(Rl, 0), '모델링부 식 볼트 전단 SF': round(BOLT_SHEAR / Rl, 2), '긴 다리 면 안 굽힘 MPa · SF': [round(s_long, 1), sf(SY_SUS, s_long)],
                  '짧은 다리 비틀림 MPa · SF(탄성)': [round(tau, 1), sf(TAU * SY_SUS, tau)], '짧은 다리 소성 비틀림 SF': round(R_p / Rl, 2),
                  '받침판 쪽 볼트 당김 N(= R x 57/15)': round(Rl * arm_T / 15.0, 0), '형상 길만 SF(탄성)': round(R_y / Rl, 2),
                  '마찰(셋 다) + 형상(탄성 한도) SF': round((M_slipA + M2y) / M, 2), '마찰(셋 다) + 형상(소성) SF': round((M_slipA + M2p) / M, 2),
                  '짝 쪽 힘 N(H2 볼트 당김 또는 H1 접촉)': round(2 * Rl - V, 0)}
    root[k] = d
# 짝 쪽: H2 누운 다리(구석에서 25, t6 · 폭 30) — 볼트 당김으로 다 받는다고 보면
RB = root['운전 3 g']['짝 = H형 L 볼트 줄 Y 85']['짝 쪽 힘 N(H2 볼트 당김 또는 H1 접촉)']
s_h2 = 6 * RB * (25.0 - 12.0 - R_HEAD) / (30.0 * 36.0) * KT
root['H2 누운 다리(짝 쪽 힘을 볼트 당김으로 다, 3 g)'] = {'MPa': round(s_h2, 1), 'SF': sf(SY_SUS, s_h2), 'note': 'H1 누운 다리 접촉이 같이 받으면 줄어든다. T너트 뽑힘 허용 하중은 카탈로그 값 없음(D-54)'}
# 받침판 A5052 t10: 보 볼트 4(X 1170 · 1210, Z 350 · 530), T형 L 탭 X 1235 · Z 420 · 460 — 가장 가까운 보 볼트까지 sqrt(25² + 70²)
Tb = root['운전 3 g']['짝 = H형 L 볼트 줄 Y 85']['받침판 쪽 볼트 당김 N(= R x 57/15)']
d_near = math.hypot(25.0, 70.0)
root['받침판 P_M08_HMI_MOUNT_ML'] = {
    'T형 L 탭 ~ 가장 가까운 보 볼트 mm': round(d_near, 1),
    'T형 L 탭 M5 관통 10 — handcalc(3 g 형상 길만일 때 당김)': hc.calc(5, 10.0, Tb, 4.5, '12.9', 'A5052', 8.5, 5.5, sf_min=NEED_RUN),
    '보 볼트 CB5-20 x4 당김 N/개(레버 180, 2개 — 표와 같은 식)': {k: round(v[0] / 180.0 / 2, 0) for k, v in CASES.items()},
    'note': '형상 길이 힘을 다 받으면 탭 2곳이 판을 보 면에서 당긴다(당김 합 %d N, 보 볼트까지 %d) — 판 굽힘 어림 %d MPa(폭 150 가정). 길 1 마찰이 받는 동안은 0' % (
        2 * Tb, d_near, 6 * 2 * Tb * (d_near - 20.0) / (150.0 * 100.0))}
root['고칠 안 (나) 높이 80 한 장 L(SUS304 t6)'] = {
    '팔 쪽': '옆 홈 2줄에 볼트 2개씩(Y 50 · 85) — 세로 힘 짝(간격 35 x 2줄)',
    '볼트 하나 세로 힘 N(손 100 N)': round(CASES['오조작 1 g + 손 100 N(패널 끝 Y -522, 아래)'][0] / 35.0 / 2, 0),
    '볼트 전단 SF': round(BOLT_SHEAR / (CASES['오조작 1 g + 손 100 N(패널 끝 Y -522, 아래)'][0] / 35.0 / 2), 2),
    '긴 다리(높이 80) 면 안 굽힘 MPa': round(6 * CASES['오조작 1 g + 손 100 N(패널 끝 Y -522, 아래)'][0] / (6.0 * 80.0 ** 2), 1),
    '받침판 쪽 볼트 2(Z 410 · 470, 구석에서 20) 당김 N': round(CASES['오조작 1 g + 손 100 N(패널 끝 Y -522, 아래)'][0] * 70.0 / (70.0 ** 2 + 10.0 ** 2), 0),
    '짧은 다리 굽힘(팔 20 - 12 - 4.25, 폭 30 + 45도, Kt 1.3) MPa · SF': [round(6 * 1300.0 * 3.75 / (38.0 * 36.0) * KT, 1), sf(SY_SUS, 6 * 1300.0 * 3.75 / (38.0 * 36.0) * KT)]}
R['HMI_arm_root'] = root
for k, (M, V, need) in CASES.items():
    d = root[k]['짝 = H형 L 볼트 줄 Y 85']
    crit = 2.0 if k != '운전 1 g + 누름 30 N(아래)' else need            # 완료 판정: 3 g · 손 100 N 에 ≥ 2
    row('HMI 팔 뿌리(T형 L 2 + T너트)', k + ' — 형상 길만(T형 L 짧은 다리 비틀림, 탄성)', d['형상 길만 SF(탄성)'], crit,
        '모델링부 값(볼트 전단) %s. 소성 %s. 짝을 Y 98로 보면 %s' % (d['모델링부 식 볼트 전단 SF'], d['짧은 다리 소성 비틀림 SF'], root[k]['짝 = H1 굽힘 끝 Y 98']['형상 길만 SF(탄성)']), judge=False)
    row('HMI 팔 뿌리(T형 L 2 + T너트)', k + ' — 마찰(T너트 3, D-54) + 형상(탄성 한도)', d['마찰(셋 다) + 형상(탄성 한도) SF'], crit,
        '마찰만 %s · 소성까지 %s' % (root[k]['길 1 마찰만 SF(맨 위부터 · 셋 다)'], d['마찰(셋 다) + 형상(소성) SF']))

# ================================================================== 3) 라이트 커튼 받침 P_M08_LC_BRKT_FR_SM_1 · _2 (t4 -> t6 R6)
def leg(t, r_in, b, hole, force, rp=SY_SUS):
    """굽힘 구석 고정 외팔(표 모델): 팔 = 구멍 - (t + R) - 머리 반지름, Kt 1.3"""
    arm = max(hole - (t + r_in) - R_HEAD, 1.0)
    s = 6 * force * arm / (b * t * t) * KT
    return {'t': t, 'b': b, 'hole': hole, 'arm': round(arm, 2), 'F_N': round(force, 1), 'sigma_MPa': round(s, 1), 'sf': sf(rp, s)}


for n in ('P_M08_LC_BRKT_FR_SM_1', 'P_M08_LC_BRKT_FR_SM_2'):
    gg = GEO[n]['new']
    assert sorted(c['r'] for c in gg['cyl'] if c['axis'] == 'Z') == [6.0, 12.0]
    assert all(abs(c['center'][0] + 1580.0) < 1e-6 for c in cyl(n, 'X', 2.75)) and all(abs(c['center'][0] - 315.0) < 1e-6 for c in cyl(n, 'Y', 2.75))
H_top, z1, z2 = 805.0, -290.0, -52.0
R_up = 100.0 * (H_top - z1) / (z2 - z1); R_lo = R_up - 100.0
lc = {'단 힘 N(위 SM_2 · 아래 SM_1)': [round(R_up, 1), round(R_lo, 1)],
      'SM_2 X 기댐(기둥 쪽 다리, 구멍 60, 폭 72)': leg(6.0, 6.0, 72.0, 60.0, R_up), 'SM_1 X 기댐(폭 80)': leg(6.0, 6.0, 80.0, 60.0, R_lo),
      'SM_2 -Y 당김(레일 쪽 다리, 구멍 45)': leg(6.0, 6.0, 72.0, 45.0, R_up),
      '전(t4) 같은 식': [leg(4.0, 4.0, 72.0, 60.0, R_up)['sf'], leg(4.0, 4.0, 80.0, 60.0, R_lo)['sf'], leg(4.0, 4.0, 72.0, 45.0, R_up)['sf']],
      'X 기댐 — 레일 쪽 볼트 2개 홈 방향(X) 전단 ↔ 마찰 2 x 600 N': round(2 * MU * FV / R_up, 2),
      '볼트 CB5-16(물림 8.06) 당김 = 단 힘/2 x 지렛대 2': hc.calc(5, 8.06, R_up, 4.0, '12.9', 'SS400', 8.5, 5.5, sf_min=NEED_MIS)}
R['P_M08_LC_BRKT_FR_SM'] = lc
row('P_M08_LC_BRKT_FR_SM_2', '손 100 N X 기댐 — 기둥 쪽 다리 굽힘 구석', lc['SM_2 X 기댐(기둥 쪽 다리, 구멍 60, 폭 72)']['sf'], NEED_MIS, '모델링부 값 3.1(t4 값 x 2.25 — 팔이 47.75 -> 43.75로 준 것을 안 넣음)')
row('P_M08_LC_BRKT_FR_SM_1', '손 100 N X 기댐', lc['SM_1 X 기댐(폭 80)']['sf'], NEED_MIS)
row('P_M08_LC_BRKT_FR_SM_2', '손 100 N -Y 당김 — 레일 쪽 다리', lc['SM_2 -Y 당김(레일 쪽 다리, 구멍 45)']['sf'], NEED_MIS)
row('P_M08_LC_BRKT_FR_SM_2', 'X 기댐 — 레일 쪽 볼트 홈 방향 미끄럼(마찰, D-54)', lc['X 기댐 — 레일 쪽 볼트 2개 홈 방향(X) 전단 ↔ 마찰 2 x 600 N'], NEED_MIS)
row('CB5-16_M08_PX_DP2 · PY_DP2 x8', '손 100 N — 나사(T너트, 물림 8.06)', min(lc['볼트 CB5-16(물림 8.06) 당김 = 단 힘/2 x 지렛대 2']['sf_operating'].values()), NEED_MIS)

# ================================================================== 4) R2 받이 L P_RX12C2_LBRK_COL_U · _L (t4 -> t6 R6, 받이 다리 볼트 2)
for n, zb in (('P_RX12C2_LBRK_COL_U', -220.0), ('P_RX12C2_LBRK_COL_L', -360.0)):
    assert [tuple(c['center']) for c in cyl(n, 'Y', 2.75)] == [(1290.0, zb)]
    assert sorted(tuple(c['center']) for c in cyl(n, 'Z', 2.75)) == [(1305.0, 67.0), (1305.0, 93.0)]
m_r2, m_roll, m_140 = 97204e-9 * 7930, 0.20, sig('HFS8-4080-140_RX12C2')['mass'] / 1000
W_tip, W_140 = (m_r2 + m_roll) * 3 * G, m_140 * 3 * G
Y_face, Y_pin, Z_pin, Z_bot, Z_top = 120.0, -20.0, 15.0, -330.0, -250.0
Z_bU, Z_bL = -220.0, -360.0
lev_U, lev_L = Z_bU - Z_bot, Z_top - Z_bL          # 110 · 110 (전 100)
arm_leg = Z_bU - Z_top                             # 볼트 중심 ~ 꺾임(받이 윗면) 30 (전 20)
b_net, t6 = 40.0 - 5.5, 6.0
Z_leg = b_net * t6 ** 2 / 6
col = {'지레 mm(볼트 줄 ~ 맞댐 모서리) · 세운 다리 팔(볼트 중심)': [lev_U, arm_leg], '순폭 x t': [b_net, t6]}
for k, (Fy, Fz, need) in {'운전(테이프 16 N -Y)': (16.0, W_tip, 3.0), '오조작(손 100 N -Y 당김 + 테이프 + 자중 3 g)': (116.0, W_tip, 2.0), '오조작(손 100 N 아래 + 테이프 + 자중)': (0.0, 116.0 + W_tip, 2.0)}.items():
    M = Fy * (Z_pin - Z_bot) + Fz * (Y_face - Y_pin) + W_140 * 70.0
    T = M / lev_U + Fy
    s = T * arm_leg / Z_leg
    s_old = (M / 100.0 + Fy) * 20.0 / (b_net * 16.0 / 6)
    s_k1 = 6 * T * (arm_leg - 12.0 - R_HEAD) / (40.0 * 36.0) * KT
    col[k] = {'M N·mm': round(M), 'T N': round(T, 1), 'MPa(표 모델: 볼트 중심 외팔 30, 순폭)': round(s, 1), 'SF': sf(SY_SUS, s), '전(t4 · 팔 20 · 지레 100) SF': sf(SY_SUS, s_old),
              '참고: 굽힘 구석 고정 모델(M07-K1 식, 팔 13.75 · Kt 1.3) SF': sf(SY_SUS, s_k1), 'need': need}
M = 100.0 * (Z_pin - Z_top) + W_tip * (Y_face - Y_pin) + W_140 * 70.0
T = M / lev_L
col['아래 L — 오조작(손 100 N +Y 밀기)'] = {'T N': round(T, 1), 'SF': sf(SY_SUS, T * 30.0 / Z_leg)}
Mz = 100.0 * (Y_face - Y_pin)
beta40 = 1 / 3 * (1 - 0.63 * 6.0 / 40.0)
tau_up = Mz / (beta40 * 40.0 * 36.0)
col['옆 손 100 N 돌림(받이 끝, 팔 140)'] = {'M N·mm': Mz, '볼트 2개 짝힘 N(간격 26, L 하나가 다)': round(Mz / 26.0, 1), '볼트 전단 SF': round(BOLT_SHEAR / (Mz / 26.0), 2),
                                    '구멍 지압 MPa(Ø5 x t6)': round(Mz / 26.0 / 30.0, 1), '세운 다리 비틀림 MPa · SF(L 하나가 다)': [round(tau_up, 1), sf(TAU * SY_SUS, tau_up)],
                                    '전: 볼트 1개 마찰 5,600 N·mm의 배수': 2.5}
T_max = max(v['T N'] for k, v in col.items() if isinstance(v, dict) and 'T N' in v)
col['볼트 CB5-16 + HNTT8-5(물림 8.06)'] = hc.calc(5, 8.06, T_max, 4.0, '12.9', 'SS400', 8.5, 5.5, sf_min=NEED_MIS)
R['P_RX12C2_LBRK_COL'] = col
row('P_RX12C2_LBRK_COL_U', '오조작 손 -Y 100 N — 세운 다리(표 모델)', col['오조작(손 100 N -Y 당김 + 테이프 + 자중 3 g)']['SF'], NEED_MIS, '모델링부 값 3.76(t4 값 x 2.25 — 볼트가 구석에서 20 -> 30으로 간 것을 안 넣음)')
row('P_RX12C2_LBRK_COL_U', '운전 테이프 16 N + 자중 3 g', col['운전(테이프 16 N -Y)']['SF'], NEED_RUN)
row('P_RX12C2_LBRK_COL_L', '오조작 손 +Y 100 N', col['아래 L — 오조작(손 100 N +Y 밀기)']['SF'], NEED_MIS)
row('P_RX12C2_LBRK_COL_U · _L', '옆 손 100 N 돌림 — 볼트 2개(간격 26) 전단', col['옆 손 100 N 돌림(받이 끝, 팔 140)']['볼트 전단 SF'], NEED_MIS, '홈 수직 힘(형상). T너트 · 홈 턱 허용 하중은 D-54')
row('P_RX12C2_LBRK_COL_U · _L', '옆 손 100 N 돌림 — 세운 다리 비틀림(L 하나가 다)', col['옆 손 100 N 돌림(받이 끝, 팔 140)']['세운 다리 비틀림 MPa · SF(L 하나가 다)'][1], NEED_MIS)
row('CB5-16_M07K_NZ + HNTT8-5', '오조작 — 나사(물림 8.06)', min(col['볼트 CB5-16 + HNTT8-5(물림 8.06)']['sf_operating'].values()), NEED_MIS)

# ================================================================== 5) 가스 스프링 판 쪽 받이: 핀 P 양쪽 받침 · 귀판 2 · 사이 블록 · 맞춤 핀 2 · CB5-45 2
for n in ('P_RX12C1_GS_LUG', 'P_RX12C1_GS_LUG_O'):
    assert sorted(tuple(c['center']) for c in cyl(n, 'Y', 2.5)) == [(1046.0, -19.0), (1074.0, -19.0)]
    assert [tuple(c['center']) for c in cyl(n, 'Y', 4.0)] == [(1055.0, -48.0)]
pin = cyl('P_RX12C1_GS_PIN_P', 'Y', 4.0)[0]
assert (pin['from'], pin['to']) == (-1260.0, -1222.0)
rows = GS['cases']['Lext327_F1232']['rows']
F_OP = max(r['F'] for r in rows)
F_MIS = 20.339 / (15.0 / 1000.0) * 1.5              # 펴짐 끝 감쇠 순 인장(RX-DC-02 식)
H, P0, A = (1105.0, -48.0), (1055.0, -48.0), (1073.0, -368.0)
DW = [(1046.0, -19.0), (1074.0, -19.0)]
cen = (1060.0, -19.0)
A5 = math.pi * 2.5 ** 2


def local_force(phi_deg, F, tension=False):
    """플랩 각 phi(0 = 펴짐, -90 = 접힘)에서 핀 P가 받는 힘을 플랩에 붙은 좌표(0도 때의 X · Z)로."""
    al = math.radians(-phi_deg)
    px, pz = P0[0] - H[0], P0[1] - H[1]
    Pg = (H[0] + px * math.cos(al) - pz * math.sin(al), H[1] + px * math.sin(al) + pz * math.cos(al))
    L = math.hypot(Pg[0] - A[0], Pg[1] - A[1])
    u = ((Pg[0] - A[0]) / L, (Pg[1] - A[1]) / L)           # 압축: A에서 P 쪽으로 민다
    if tension: u = (-u[0], -u[1])
    fx, fz = F * u[0], F * u[1]
    return (fx * math.cos(al) + fz * math.sin(al), -fx * math.sin(al) + fz * math.cos(al)), L


def dowel(fl):
    """안 귀판 ↔ 팔 블록 면: 힘 전부 + 핀 P 치우침 돌림을 맞춤 핀 2개만으로(마찰 · 볼트 뺌)."""
    rx, rz = P0[0] - cen[0], P0[1] - cen[1]
    Tq = rx * fl[1] - rz * fl[0]
    out = []
    for dx, dz in DW:
        ex, ez = dx - cen[0], dz - cen[1]
        tx, tz = -Tq * ez / 392.0, Tq * ex / 392.0
        out.append(math.hypot(fl[0] / 2 + tx, fl[1] / 2 + tz))
    return Tq, max(out)


gsr = {'F_op_N(공차 끝 최대)': F_OP, 'F_misuse_N(펴짐 끝 감쇠 순 인장, 0도)': round(F_MIS, 0), '각도별': []}
worst = None
for r in rows:
    fl, L = local_force(r['phi'], r['F'])
    assert abs(L - r['L']) < 0.6, (r['phi'], L, r['L'])
    Tq, Fp = dowel(fl)
    gsr['각도별'].append({'phi': r['phi'], 'F': r['F'], '플랩 좌표 힘 X · Z': [round(fl[0]), round(fl[1])], '돌림 N·mm': round(Tq), '맞춤 핀 하나 N': round(Fp)})
    if worst is None or Fp > worst[0]: worst = (Fp, r['phi'], r['F'], Tq, fl)
fl_m, _ = local_force(0, F_MIS, tension=True)
Tq_m, Fp_m = dowel(fl_m)
gsr['각도별'] = [x for x in gsr['각도별'] if x['phi'] in (0, -30, -60, -90)]
tau_op, tau_mis = worst[0] / A5, Fp_m / A5
gsr['맞춤 핀 Ø5 x2(재질 S45C 임시)'] = {
    '운전 가장 불리 각 · 핀 하나 N · MPa · SF': [worst[1], round(worst[0]), round(tau_op, 1), sf(TAU * SY_S45C, tau_op)],
    '오조작(0도 인장) 핀 하나 N · MPa · SF': [round(Fp_m), round(tau_mis, 1), sf(TAU * SY_S45C, tau_mis)],
    '모델링부 식(직접 전단만 F/2) SF 운전 · 오조작': [sf(TAU * SY_S45C, F_OP / 2 / A5), sf(TAU * SY_S45C, F_MIS / 2 / A5)],
    '운전 SF 3이 되는 핀 항복 MPa': round(3 * tau_op / TAU, 0),
    'Ø6이면(S45C) 운전 SF': sf(TAU * SY_S45C, worst[0] / (math.pi * 9.0)),
    '마찰(2 x 4.5 kN x 0.15)을 직접 전단에서 빼면 운전 SF': sf(TAU * SY_S45C, max(worst[0] - 1350.0 / 2, 1.0) / A5),
    '팔 블록 구멍 지압(Ø5 x 깊이 9, A5052) MPa · SF': [round(worst[0] / 45.0, 1), sf(SY_AL, worst[0] / 45.0)],
    '귀판 구멍 지압(Ø5 x t6, SUS304) MPa · SF': [round(worst[0] / 30.0, 1), sf(SY_SUS, worst[0] / 30.0)]}
d8 = 8.0; A8 = math.pi * 16.0; Zp = math.pi * d8 ** 3 / 32
span = (-1227.0) - (-1257.0)      # 귀판 두께 가운데 사이 30
pinP = {'받침 간격 mm': span, '하중점': '눈 가운데 Y -1242(간격 한가운데)'}
for tag, F, need in (('운전', F_OP, NEED_RUN), ('오조작', F_MIS, NEED_MIS)):
    s = F * span / 4 / Zp
    s_d = (F / 2 * span / 2 - F / 2 * 2.5) / Zp           # 눈 폭 10에 고르게
    pinP[tag] = {'F N': round(F), '굽힘 MPa(가운데 한 점) · SF': [round(s, 1), sf(SY_SCM, s)], '눈 폭 10에 고르게 SF(참고)': sf(SY_SCM, s_d),
                 '두 면 전단 MPa · SF': [round(F / 2 / A8, 1), sf(TAU * SY_SCM, F / 2 / A8)], '귀판 핀 구멍 지압 MPa · SF(F/2, Ø8 x t6)': [round(F / 2 / 48.0, 1), sf(SY_SUS, F / 2 / 48.0)],
                 '전(외팔 15) SF': sf(SY_SCM, F * 15.0 / Zp), 'need': need}
gsr['P_RX12C1_GS_PIN_P'] = pinP
# 겹친 묶음(바깥 귀판 6 + 사이 블록 24 + 안 귀판 6)이 팔 블록에서 외팔 — CB5-45 x2(Z -28, X 1048 · 1072) 예압 4.5 kN
pre = 4500.0
st = {}
Fz0 = max(abs(local_force(0, rows[0]['F'])[0][1]), 1.0)
st['운전 0도(위로 %d N) — 팔 블록 면, 받침 = 윗 모서리 Z -13(볼트까지 15)' % rows[0]['F']] = round(2 * pre * 15.0 / (rows[0]['F'] / 2 * 33.0 + rows[0]['F'] / 2 * 3.0), 2)
st['운전 -90도(X로 %d N) — 팔 블록 면, 받침 = X 1080 모서리(볼트까지 8 · 32)' % F_OP] = round(pre * 40.0 / (F_OP / 2 * 36.0), 2)
st['오조작 0도(아래로 %d N) — 팔 블록 면, 받침 = 팔 블록 밑 모서리 Z -43(15)' % F_MIS] = round(2 * pre * 15.0 / (F_MIS / 2 * 36.0), 2)
st['오조작 0도 — 사이 블록 ↔ 안 귀판 면(Y -1230), 받침 = 사이 블록 밑 모서리 Z -35(볼트까지 7)'] = round(2 * pre * 7.0 / (F_MIS / 2 * 27.0), 2)
st['모델링부 식(1,573 N · 15)'] = round(2 * pre * 15.0 / (F_OP / 2 * 36.0), 2)
st['CB5-45 handcalc(물림 9.0, A5052 탭, 4.5 N·m, 바깥 하중 = 열렸다고 볼 때 당김)'] = hc.calc(5, 9.0, F_MIS / 2 * 36.0 / 15.0 / 2, 4.5, '12.9', 'A5052', 8.5, 5.5, sf_min=NEED_MIS)
gsr['겹친 묶음 벌어짐(예압 ↔ 모멘트)'] = st
gsr['바깥 귀판 면 안(X 힘 F/2, 사이 블록 밑 모서리에서 13)'] = {'MPa': round(F_OP / 2 * 13.0 / (6.0 * 40.0 ** 2 / 6), 1), 'SF': sf(SY_SUS, F_OP / 2 * 13.0 / (6.0 * 40.0 ** 2 / 6))}
R['GS_plate_side'] = gsr
dp = gsr['맞춤 핀 Ø5 x2(재질 S45C 임시)']
row('P_RX12C1_GS_PIN_P', '운전 %d N — 굽힘(양쪽 받침 30)' % F_OP, pinP['운전']['굽힘 MPa(가운데 한 점) · SF'][1], NEED_RUN, '눈 폭에 고르게 보면 %s' % pinP['운전']['눈 폭 10에 고르게 SF(참고)'])
row('P_RX12C1_GS_PIN_P', '오조작 %d N — 굽힘' % F_MIS, pinP['오조작']['굽힘 MPa(가운데 한 점) · SF'][1], NEED_MIS)
row('P_RX12C1_GS_PIN_P', '운전 — 두 면 전단', pinP['운전']['두 면 전단 MPa · SF'][1], NEED_RUN, '지름은 굽힘이 정한다')
row('STEP대기_MSTH5-45_DP6 x2', '운전 — 팔 블록 면 전단(직접 + 돌림, %d도, 핀만)' % worst[1], dp['운전 가장 불리 각 · 핀 하나 N · MPa · SF'][3], NEED_RUN,
    '재질 S45C 임시. 모델링부 값 %s(직접 전단만). 항복 %d MPa 이상(담금질 핀)이면 3' % (dp['모델링부 식(직접 전단만 F/2) SF 운전 · 오조작'][0], dp['운전 SF 3이 되는 핀 항복 MPa']))
row('STEP대기_MSTH5-45_DP6 x2', '오조작(0도 인장) — 팔 블록 면 전단', dp['오조작(0도 인장) 핀 하나 N · MPa · SF'][2], NEED_MIS)
row('P_RX12C1_GS_ARM_BLK', '운전 — 맞춤 핀 구멍 지압(A5052, 깊이 9)', dp['팔 블록 구멍 지압(Ø5 x 깊이 9, A5052) MPa · SF'][1], NEED_RUN)
row('P_RX12C1_GS_LUG · _LUG_O', '운전 — 맞춤 핀 구멍 지압(t6)', dp['귀판 구멍 지압(Ø5 x t6, SUS304) MPa · SF'][1], NEED_RUN, '귀판 두께는 이 값이 정한다(핀 P 구멍 지압 %s)' % pinP['운전']['귀판 핀 구멍 지압 MPa · SF(F/2, Ø8 x t6)'][1])
row('STEP대기_CB5-45_DP6 x2', '오조작 — 겹친 묶음 벌어짐(사이 블록 밑 모서리 받침, 팔 7)', st['오조작 0도 — 사이 블록 ↔ 안 귀판 면(Y -1230), 받침 = 사이 블록 밑 모서리 Z -35(볼트까지 7)'], NEED_MIS)
row('STEP대기_CB5-45_DP6 x2', '운전 0도 — 겹친 묶음 벌어짐(팔 블록 면)', st['운전 0도(위로 %d N) — 팔 블록 면, 받침 = 윗 모서리 Z -13(볼트까지 15)' % rows[0]['F']], NEED_RUN)
row('STEP대기_CB5-45_DP6 x2', '조임 4.5 N·m — 팔 블록 암나사(물림 9.0)', st['CB5-45 handcalc(물림 9.0, A5052 탭, 4.5 N·m, 바깥 하중 = 열렸다고 볼 때 당김)']['sf_tightening']['조임 암나사 전단'], 1.0)
row('P_RX12C1_GS_SPC_BLK · P_RXDC02_GS_SPACER_PO', '눌림만(예압 9 kN ÷ 맞닿는 넓이)', round(SY_AL / (2 * pre / (40.0 * 22.0 - 2 * math.pi * 2.75 ** 2 - 2 * A5)), 1), NEED_RUN, '하중 길 아님(고리는 길이만 채움)')

# ================================================================== 6) 완충 패드 t5 -> t8, 브래킷 턱 11 -> 8 (fix1 식 그대로)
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
    return {'형상계수': round(S, 3), 'Ec MPa': round(Ec, 2), 'k 한 개 N/mm': round(k1, 1), 'F 한쪽 N': round(F_one, 1), '눌림 mm': round(F_one / k1, 2), '변형률': round(F_one / k1 / t, 3)}


def pad_set(t, A, perim):
    return {'운전 20 mm/s': pad_model(t, A, perim, 20.0), '오조작 31 mm/s': pad_model(t, A, perim, 31.0), '오조작 손 100 N 위로': pad_model(t, A, perim, hand=True)}


assert GEO['P_RX12C1_BUMP_PAD_A']['new']['cyl'][0]['r'] == 5.0 and GEO['P_RX12C1_BUMP_PAD_A']['new']['cyl'][0]['depth'] == 8.0
A10 = math.pi * 25.0
pd = {'E MPa(A70, Gent)': round(E_u, 3), '한도': '되풀이 ≤ 0.25 · 한 번 ≤ 0.40(일반 설계 지침 — models.json)',
      '전 Ø10 t5(fix1 값 다시)': pad_set(5.0, A10, math.pi * 10), '지금 Ø10 t8': pad_set(8.0, A10, math.pi * 10),
      '모델링부 식(형상계수를 t5 값 0.5로 둠)': {'운전': 0.245, '오조작': 0.369},
      '안: Ø10 t10': pad_set(10.0, A10, math.pi * 10), '안: Ø10 t11': pad_set(11.0, A10, math.pi * 10), '안: Ø10 t12': pad_set(12.0, A10, math.pi * 10),
      '안: 10 x 16 네모 t8': pad_set(8.0, 160.0, 52.0), '안: 10 x 20 네모 t8': pad_set(8.0, 200.0, 60.0), '안: Ø10 2개 나란히 t8(한쪽에)': None}
two = {}
for nm, v, hand in (('운전 20 mm/s', 20.0, False), ('오조작 31 mm/s', 31.0, False), ('오조작 손 100 N 위로', None, True)):
    S = A10 / (math.pi * 10 * 8.0); Ec = E_u * (1 + 2 * S * S); k1 = 2 * Ec * A10 / 8.0; ktot = 2 * k1; Kth = ktot * 1e3 * 0.707 ** 2
    if hand: F1 = 0.6 * (71.0 + M_net) / 0.707
    else:
        w = v / lever_rod; KE = 0.5 * I_fl * w * w; th0 = gap / r_pad
        F1 = 0.6 * ktot * (M_net + math.sqrt(M_net ** 2 + 2 * Kth * (KE + M_net * th0))) / Kth * r_pad
    two[nm] = {'F 한쪽 N': round(F1, 1), '변형률': round(F1 / k1 / 8.0, 3)}
pd['안: Ø10 2개 나란히 t8(한쪽에)'] = two
now = pd['지금 Ø10 t8']
gb = GEO['P_RX12C1_BUMP_BRKT_A']
assert ('Z', -28.0) in [tuple(x) for x in gb['planes_new']] and ('Z', -31.0) in [tuple(x) for x in gb['planes_old']]
Z_tooth = 24.0 * 8.0 ** 2 / 6
F_run, F_mis = now['운전 20 mm/s']['F 한쪽 N'], max(now['오조작 31 mm/s']['F 한쪽 N'], now['오조작 손 100 N 위로']['F 한쪽 N'])
pd['브래킷 턱(두께 11 -> 8, 폭 24, 팔 8, Kt 2.5)'] = {'운전 MPa · SF': [round(F_run * 8.0 * 2.5 / Z_tooth, 1), sf(SY_AL, F_run * 8.0 * 2.5 / Z_tooth)],
                                              '오조작 MPa · SF': [round(F_mis * 8.0 * 2.5 / Z_tooth, 1), sf(SY_AL, F_mis * 8.0 * 2.5 / Z_tooth)],
                                              '10 x 16 네모 패드로 바꾸면 운전 SF': sf(SY_AL, pd['안: 10 x 16 네모 t8']['운전 20 mm/s']['F 한쪽 N'] * 8.0 * 2.5 / Z_tooth)}
R['P_RX12C1_BUMP_PAD'] = pd
row('P_RX12C1_BUMP_PAD_A · B', '운전 20 mm/s — 변형률 %s (한도 0.25)' % now['운전 20 mm/s']['변형률'], round(0.25 / now['운전 20 mm/s']['변형률'], 2), 1.0,
    '한도 ÷ 변형률. 모델링부 값 0.245는 형상계수를 t5 때 값(0.5)으로 둔 것. t8이면 0.3125라 더 무르다', limit=True)
row('P_RX12C1_BUMP_PAD_A · B', '오조작 31 mm/s — 변형률 %s (한도 0.40)' % now['오조작 31 mm/s']['변형률'], round(0.40 / now['오조작 31 mm/s']['변형률'], 2), 1.0, '한도 ÷ 변형률', limit=True)
row('P_RX12C1_BUMP_BRKT_A · B', '운전 — 턱 뿌리(두께 8)', pd['브래킷 턱(두께 11 -> 8, 폭 24, 팔 8, Kt 2.5)']['운전 MPa · SF'][1], NEED_RUN, '턱은 패드 자리(폭 24 · 내밈 13)가 정한다')
row('P_RX12C1_BUMP_BRKT_A · B', '오조작 — 턱 뿌리', pd['브래킷 턱(두께 11 -> 8, 폭 24, 팔 8, Kt 2.5)']['오조작 MPa · SF'][1], NEED_MIS)

# ================================================================== 7) 윗 멈춤: M6 -> M5 탭 + 조임 슬릿
gu = GEO['P_RX12C1_UPSTOP_BLK']['new']
tap = [c for c in gu['cyl'] if c['axis'] == 'Z'][0]
assert tap['r'] == 2.1 and (tap['from'], tap['to']) == (-52.0, -40.0)
F_stop = 596.957                                   # 빗장 뺀 0도 순 올림 공차 끝(mech_RX-12-C1_handcalc.json UPSTOP_TONGUE_static)
h1 = hc.calc(5, 8.12, F_stop, 0.0, '12.9', 'A5052', 8.5, 5.5, sf_min=NEED_RUN)
kerf = 1.0 - 1.0 / (math.pi * 5.0)                 # 슬릿 폭 1이 나사 둘레 한쪽을 자른다
h2 = hc.calc(5, 7.5, 1.0, 4.5, '12.9', 'A5052', 8.5, 5.5, sf_min=NEED_RUN)
I_pr = 17.0 * 11.5 ** 3 / 12; hh = -46.0 - (-54.0)
close = sum(pre * hh ** 3 / (3 * E_AL * 17.0 * w ** 3 / 12) + 1.2 * pre * hh / (G_AL * 17.0 * w) for w in (11.5, 14.5))
up = {'멈춤 하중 N': round(F_stop, 1), 'M5 탭 깊이 12 · 물림 8.12 handcalc': h1, '슬릿이 나사 둘레를 자른 몫': round(1 - kerf, 3),
      '암나사 전단 SF(슬릿 뺌)': round(h1['sf_operating']['암나사 전단'] * kerf, 2), '전 M6(물림 9.06) SF': 16.18, '모델링부 값': 11.44,
      '가로 조임 CB5-20(물림 7.5) 4.5 N·m 조임 암나사 전단': h2['sf_tightening']['조임 암나사 전단'],
      '슬릿 닫힘 mm(예압 4.5 kN, 슬릿 깊이 14 중 볼트 높이 8, 두 벽 11.5 · 14.5 x 길이 17)': round(close, 3),
      'note': '슬릿이 블록을 끝까지 가르지 않아(바닥 Z -54에서 이어짐) 벽이 거의 안 닫힌다 — 나사를 무는 힘은 기대하기 어렵다. 강도에는 영향 없음'}
R['P_RX12C1_UPSTOP_BLK'] = up
row('CB5-20_RX12C1_UPSTOP -> P_RX12C1_UPSTOP_BLK', '멈춤 597 N — M5 암나사 전단(물림 8.12, 슬릿 뺌)', up['암나사 전단 SF(슬릿 뺌)'], NEED_RUN, 'M5가 통일 지름이라 더 줄일 것 없음')
row('CB5-20_DP2:11(가로 조임)', '조임 4.5 N·m — 암나사(물림 7.5)', up['가로 조임 CB5-20(물림 7.5) 4.5 N·m 조임 암나사 전단'], 1.0)

R['_judge'] = JUDGE
json.dump(R, open(ROOT + '/fea/results/detail_DP-6_handcalc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
bad = [j for j in JUDGE if j['판정'].startswith(('미달', '동작'))]
print('판정', len(JUDGE), '줄 · 미달/동작', len(bad))
for j in JUDGE:
    print(' ', str(j['SF']).rjust(6), '/', j['필요'], '|', j['판정'][:14].ljust(14), '|', j['부품'][:34].ljust(34), '|', j['경우'][:70])
