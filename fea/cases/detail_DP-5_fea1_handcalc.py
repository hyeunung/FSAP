# -*- coding: utf-8 -*-
"""DP-5 해석부 수정 1회차 손계산(v2.32.1) — 체인 팔 t5 · 대차판(윗변 탭 밑구멍 16) · 관 브래킷 팔 1(플랜지 Y 106, 볼트 Y 100) · 볼트 3종.
FEA 못 함 — 환경 없음(D-16). CAD 안 씀.
입력: fea/results/detail_DP-5_fea1_stepgeo.json(다시 내보낸 STEP 3 + 그대로인 5의 sha 대조), tools/out/signatures.json(v2.32.1, 해시 1358403308d01328),
      첫 회차 결과 fea/results/detail_DP-5_handcalc.json(형상 · 하중이 그대로인 부품의 수치는 다시 쓰고 판정만 새로 낸다 — E-17),
      fea/results/mech_M03_handcalc.json(체인 끝 무게 · X 관성 · 볼트 하중)
하중 · 고정 · 접촉: fea/models.json 표 그대로(체인 팔의 관 손 당김 50 N 줄은 첫 회차에 더한 것). 이번에 표의 뜻은 바꾸지 않고 자리 좌표만 v2.32.1로 고친다.
첫 회차 식에 더 본 단면 3곳(모델은 그대로, 단면만 더 봄 — 보고서 0절): 발 볼트 줄 순단면, 윗판 뿌리, 팔 자중 1 g.
판정(요구서 6-1 = M-09 기본값): 운전 SF 3, 오조작 SF 2, SF < 1.2 = 영구 변형(동작). 과사양 = 지배하는 경우의 SF가 필요치의 3배 이상.
실행: python -X utf8 -B fea/cases/detail_DP-5_fea1_handcalc.py -> fea/results/detail_DP-5_fea1_handcalc.json"""
import json, math, sys
ROOT = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP'
sys.path.insert(0, 'C:/Users/hyeun/OneDrive/Documents/workspace/MechDesign_Engine/engine/tools')
import handcalc as hc
GEO = json.load(open(ROOT + '/fea/results/detail_DP-5_fea1_stepgeo.json', encoding='utf-8'))
SIG = json.load(open(ROOT + '/tools/out/signatures.json', encoding='utf-8'))
assert SIG['doc'].replace('\\', '/').endswith('FSAP_v2.32.1.sc') and SIG['doc_hash'] == '1358403308d01328', (SIG['doc'], SIG['doc_hash'])
PARTS = SIG['parts']
R0 = json.load(open(ROOT + '/fea/results/detail_DP-5_handcalc.json', encoding='utf-8'))
M03 = json.load(open(ROOT + '/fea/results/mech_M03_handcalc.json', encoding='utf-8'))
assert all(v['same'] for v in GEO['_same_as_round0'].values()), GEO['_same_as_round0']

g = 9.81
SY_SUS, E_SUS, RHO_SUS = 205.0, 193000.0, 7.93e-6
SY_AL = 195.0
SY_PET, SY_PET_LAYER, PG_PET = 60.0, 30.0, 60.0
NEED_RUN, NEED_MIS = 3.0, 2.0
F_TUBE = 50.0
R = {'_doc': SIG['doc'].replace('\\', '/'), '_doc_hash': SIG['doc_hash'],
     '_assume': {'SUS304 · A5052 항복': [SY_SUS, SY_AL], 'PET-CF 항복 · 층간 · 한계 면압': [SY_PET, SY_PET_LAYER, PG_PET],
                 '관 1줄 손 당김 N(임시, D-38 전)': F_TUBE, '무게 배수(운전)': 3,
                 '조임 N·m(K 0.2) 발 볼트(M03 표 G5) / PET-CF 좌면 · 귀 탭(DP5-EX3) / M6 MGP 몸 / M6 MGP 끝판 목표 · 상한(DP5-EX1)': [4.0, 1.5, 6.0, 6.0, 8.0]}}
JUDGE = []


def sf(s, sy): return round(sy / s, 2) if s > 0 else None


def sig(key):
    hit = [v for k, v in PARTS.items() if k.endswith('/' + key) or k == key]
    assert len(hit) == 1, (key, len(hit)); return hit[0]


def cyl(part, axis, r):
    return [c for c in GEO[part]['new']['cyl'] if c['axis'] == axis and abs(c['r'] - r) < 1e-6]


def planes(part, axis):
    return sorted(v for a, v in GEO[part]['planes_new'] if a == axis)


def verdict(v, need):
    if need == 1.0: return '됨' if v >= 1.0 else '미달(조임)'
    if v < 1.2: return '동작(영구 변형, SF < 1.2)'
    if v < need: return '미달'
    if v < 1.1 * need: return '됨(기준 +10 % 안 — FEA 확인 대상, 환경 없음 D-16)'
    if v >= 3 * need: return '됨(과사양 note)'
    return '됨'


def row(part, case, value, need, note='', src='새로 셈(v2.32.1)'):
    JUDGE.append({'부품': part, '경우': case, 'SF': value, '필요': need, '판정': verdict(value, need), 'note': note, '수치': src})


def ki_rect(ri, t):
    ro, rc = ri + t, ri + t / 2.0
    rn = t / math.log(ro / ri); e = rc - rn
    return ((rn - ri) / (t * e * ri)) / (6.0 / t ** 2)


def vm(s, tau): return math.sqrt(s * s + 3 * tau * tau)


def pick(d, keys): return {k: d[k] for k in keys if k in d}


KI = ki_rect(5.0, 5.0)                    # 판금 변환 뒤 안쪽 R = t -> 1.288(비가 같아 t3 때와 같은 계수)
R['_assume']['굽은 보 계수(안쪽 R = t)'] = round(KI, 3)

# ================================================================== 1) 체인 팔 P_M03_CHAIN_ARM (SUS304 t3 -> t5, 한 덩어리)
P = 'P_M03_CHAIN_ARM'
px, py, pz = planes(P, 'X'), planes(P, 'Y'), planes(P, 'Z')
bb = GEO[P]['new']['bbox']
assert px == [-1950.0, -1945.0, -1940.0, -1910.0], px
assert py == [78.0, 83.0, 92.0, 110.0, 131.0, 136.0, 184.0, 189.0, 275.0], py
assert pz == [420.0, 425.0, 595.0, 600.0, 648.0, 653.0, 800.0, 845.0, 850.0], pz
tw = py[1] - py[0]; tf = pz[1] - pz[0]; tt = pz[8] - pz[7]; te = px[1] - px[0]
assert tw == tf == tt == te == 5.0, (tw, tf, tt, te)                       # 두께가 한 값(M-04 "한 부품 안에서 두께가 같다")
bw = px[3] - px[0]; bn = px[3] - px[2]                                   # 폭 40, 릴리프 자리 순폭 30(X -1940~-1910)
relief_r = cyl(P, 'Y', 1.5) + cyl(P, 'Z', 1.5); assert len(relief_r) == 8   # 릴리프 구석 R1.5 x8
foot_h = cyl(P, 'Z', 2.75); foot = [c for c in foot_h if c['from'] == 420.0]; top_h = [c for c in foot_h if c['from'] == 845.0]
taps = cyl(P, 'X', 2.1); assert len(foot) == 2 and len(top_h) == 2 and len(taps) == 4
y_bolt = foot[0]['center'][1]; assert y_bolt == 88.0
z_root, z_top, y_web, x_web = pz[1], pz[7], (py[0] + py[1]) / 2, (px[0] + px[3]) / 2       # 425 · 845 · 80.5 · -1930
y_in = py[1]                                                             # 웨브 안쪽 면 Y 83
CH = M03['chain_arm']
Fz1 = CH['m_end_kg'] * g
y_end = 236.5
arm = y_end - y_web                                                      # 156
# 팔 자중 1 g(윗판 Y 83~275 + 귀 2 + 팔 2 + 볼트) — 첫 회차 식에는 없던 줄(t3 때 177 N·mm, t5에서 커져 넣는다)
m_top = RHO_SUS * bw * tt * (py[8] - y_in); y_topc = (py[8] + y_in) / 2
m_ear2 = RHO_SUS * (py[6] - py[5]) * (z_top - pz[6]) * te
m_arm2 = sig('P_M08_TUBE_BRKT_ARM_2')['mass'] / 1000 + 2 * 0.0044
M_self = g * (m_top * (y_topc - y_web) + (m_ear2 + m_arm2) * (160.0 - y_web))
Zw, Zs, Jw = bw * tw ** 2 / 6, tw * bw ** 2 / 6, bw * tw ** 2 / 3          # 166.7 · 1333 · 333.3
Zn, Zsn, Jn = bn * tw ** 2 / 6, tw * bn ** 2 / 6, bn * tw ** 2 / 3         # 125 · 750 · 250


def web(b, t, Mx, My, Tz):
    """단면(폭 b, 두께 t): Mx 약축 굽힘, My 강축 굽힘, Tz 비틀림."""
    s = Mx / (b * t ** 2 / 6) + My / (t * b ** 2 / 6); tau = Tz / (b * t ** 2 / 3)
    return round(s, 1), round(tau, 1), round(vm(s, tau), 1)


chain = {'형상(STEP)': {'상자': bb, '두께(웨브 · 발 · 윗판 · 귀)': [tw, tf, tt, te], '폭 · 릴리프 순폭': [bw, bn], '릴리프 구석 R1.5 개수': len(relief_r),
                      '발 구멍 Ø5.5 (X, Y)': [c['center'] for c in foot], '윗판 구멍 Ø5.5 (X, Y)': [c['center'] for c in top_h],
                      '귀 M5 탭 밑구멍 Ø4.2 (Y, Z) · X 구간': [[c['center'], c['from'], c['to']] for c in taps],
                      '서명 부피 mm3 · 질량 g': [sig(P)['volume'], sig(P)['mass']], '팔 자중 1 g 모멘트(웨브 가운데 기준) N·mm': round(M_self, 1)}}
# (가) 옛 모델(체인 3 g + X 관성)을 새 형상에
old = {}
for cn, need in (('운전', NEED_RUN), ('오조작', NEED_MIS)):
    Fz, Fx = CH[cn]['Fz_3g_N'], CH[cn]['Fx_N']
    a = web(bw, tw, Fz * arm + 3 * M_self, Fx * (pz[8] - z_root), Fx * arm)
    n = web(bn, tw, Fz * arm + 3 * M_self, Fx * (pz[8] - pz[2]), Fx * arm)
    s_tr = (Fz * (y_end - y_in) + 3 * M_self) / Zw + Fx * (y_end - y_in) / Zs
    s_tn = Fz * (y_end - py[4]) / Zn + Fx * (y_end - py[4]) / Zsn
    old[cn] = {'밑동 Z 425 vm · SF': [a[2], sf(a[2], SY_SUS)], '웨브 릴리프 Z 595(순폭 30) vm · SF': [n[2], sf(n[2], SY_SUS)],
               '윗판 뿌리 Y 83 sigma · SF': [round(s_tr, 1), sf(s_tr, SY_SUS)], '윗판 릴리프 Y 131(순폭 30) sigma · SF': [round(s_tn, 1), sf(s_tn, SY_SUS)],
               't3(v2.32.0) 밑동 · 릴리프 SF': [R0[P]['옛 모델을 새 형상에'][cn]['밑동 Z 423 vm · SF'][1], R0[P]['옛 모델을 새 형상에'][cn]['웨브 릴리프 Z 597(순폭 34) sigma · tau · vm · SF'][3]]}
    worst = min(sf(a[2], SY_SUS), sf(n[2], SY_SUS), sf(s_tr, SY_SUS))
    row(P, '%s(옛 모델: 체인 3 g + X 관성, 자중 3 g 더함) — 밑동 · 릴리프 · 윗판 뿌리 가운데 낮은 값' % cn, worst, need,
        't3 때 릴리프 %s. 지배하는 경우는 관 손 당김(아래) — 과사양 판정은 그 줄로' % R0[P]['옛 모델을 새 형상에'][cn]['웨브 릴리프 Z 597(순폭 34) sigma · tau · vm · SF'][3])
chain['옛 모델을 새 형상에'] = old
# (나) 관 1줄 손 당김 50 N(팔 1 · 팔 2의 먼 관 구멍). 관은 구멍을 그냥 지나므로(틈 0.25) 관 축 방향 힘은 전하지 않는다 — 팔 1(관 축 Z)은 X · Y, 팔 2(관 축 Y)는 X · Z
A1 = {'x': -1979.0, 'y': 56.0, 'z': 620.0}
A2 = {'x': -1979.0, 'y': 160.0, 'z': 808.0}
Mc1, Mc3 = Fz1 * arm, CH['운전']['Fz_3g_N'] * arm
new = {}


def case(name, Mx_hand, My, Tz, b=bw, t=tw):
    out = {}
    for lbl, Mc in (('손만', 0.0), ('손 + 체인 1 g', Mc1), ('손 + 체인 1 g + 팔 자중 1 g', Mc1 + M_self), ('손 + 체인 3 g + 자중 3 g(보수)', Mc3 + 3 * M_self)):
        s, tau, v = web(b, t, Mx_hand + Mc, My, Tz)
        out[lbl] = {'sigma': s, 'tau': tau, 'vm': v, 'SF': sf(v, SY_SUS)}
    new[name] = out
    return out


L1 = A1['z'] - z_root                                                    # 195
T1 = F_TUBE * abs(A1['x'] - x_web)                                       # 2450
c1 = case('팔 1 관을 Y로 50 N — 웨브 밑동 Z 425(약축 굽힘, 팔 %.0f)' % L1, F_TUBE * L1, 0.0, T1)
case('팔 1 관을 X로 50 N — 웨브 밑동', 0.0, F_TUBE * L1, F_TUBE * abs(A1['y'] - y_web))
c2 = case('팔 2 관을 Z로 50 N — 웨브 밑동(팔 Y %.1f)' % (A2['y'] - y_web), F_TUBE * (A2['y'] - y_web), F_TUBE * abs(A2['x'] - x_web), 0.0)
c2n = case('팔 2 관을 Z로 50 N — 웨브 릴리프 순폭 30', F_TUBE * (A2['y'] - y_web), F_TUBE * abs(A2['x'] - x_web), 0.0, b=bn)
c3 = case('팔 2 관을 X로 50 N — 웨브 밑동', 0.0, F_TUBE * (A2['z'] - z_root), F_TUBE * (A2['y'] - y_web))
c3n = case('팔 2 관을 X로 50 N — 웨브 릴리프 Z 653(순폭 30)', 0.0, F_TUBE * (A2['z'] - pz[5]), F_TUBE * (A2['y'] - y_web), b=bn)
# 윗판 뿌리(Y 83, 폭 40): 팔 2 관 Z 50 N -> 약축 굽힘 + Y축 비틀림
s_tp = (F_TUBE * (A2['y'] - y_in) + Fz1 * (y_end - y_in) + M_self) / Zw; tau_tp = F_TUBE * abs(A2['x'] - x_web) / Jw
new['팔 2 관을 Z로 50 N + 체인 1 g + 자중 — 윗판 뿌리 Y 83'] = {'sigma': round(s_tp, 1), 'tau': round(tau_tp, 1), 'vm': round(vm(s_tp, tau_tp), 1), 'SF': sf(vm(s_tp, tau_tp), SY_SUS)}
# 굽힘 안쪽 겉면(판금 변환 SH-10 뒤, 안쪽 R = t): 굽힘 응력만 굽은 보 계수
M1 = F_TUBE * L1 + Mc1 + M_self
vk = vm(M1 / Zw * KI, T1 / Jw); vk0 = vm((F_TUBE * L1 + Mc1) / Zw * KI, T1 / Jw)
new['판금 변환(SH-10, 안쪽 R = t) 뒤 굽힘 안쪽 겉면'] = {'계수': round(KI, 3), '손 + 체인 1 g SF': sf(vk0, SY_SUS), '손 + 체인 1 g + 자중 SF': sf(vk, SY_SUS)}
# 발: 볼트 줄 순단면(Y 88, 폭 40 - 2 x Ø5.5). 받침점이 발 끝(Y 92)이면 볼트 ~ 받침점 짝힘이 M 전부를 받으므로 볼트 줄 단면 모멘트 = M
b_fn = bw - 2 * 5.5
s_fn = M1 / (b_fn * tf ** 2 / 6); s_fn0 = (F_TUBE * L1 + Mc1) / (b_fn * tf ** 2 / 6)
new['발 볼트 줄 순단면(Y 88, 순폭 %.0f, 머리 누름 무시 — 보수)' % b_fn] = {'손 + 체인 1 g MPa · SF': [round(s_fn0, 1), sf(s_fn0, SY_SUS)], '손 + 체인 1 g + 자중 MPa · SF': [round(s_fn, 1), sf(s_fn, SY_SUS)],
                                                             'note': '볼트 머리 Ø8.5 가장자리(Y 83.75)가 웨브 안쪽 면에서 0.75 — 실제 꺾이는 단면은 모서리(총폭 40)이고, 구멍 줄은 머리에 눌려 있다. 구멍만 뺀 값은 아래 한계'}
# 처짐 · 소성 모멘트
I_w = bw * tw ** 3 / 12
d1 = F_TUBE * L1 ** 3 / (3 * E_SUS * I_w); th1 = F_TUBE * L1 ** 2 / (2 * E_SUS * I_w)
Mp = bw * tw ** 2 / 4 * SY_SUS
new['팔 1 Y 50 N 처짐 mm(팔 자리 · 윗판 Z 845)'] = [round(d1, 2), round(d1 + th1 * (z_top - A1['z']), 2)]
new['밑동 소성 모멘트 / (손 + 체인 1 g + 자중) 모멘트'] = round(Mp / M1, 2)
beam1 = hc.beam(t=tw, b=bw, length=L1, load=F_TUBE, e=E_SUS, sy=SY_SUS, sf_min=NEED_MIS)
new['handcalc.beam(t 5, b 40, L 195, 50 N — 손만, 굽힘만)'] = pick(beam1, ('stress_MPa', 'sf', 'thin', 'needs_fea', 'deflection_mm'))
# 릴리프 구석 R1.5: 순단면 SF가 2가 되기까지 받을 수 있는 응력 집중 배수
k_allow = min(c2n['손 + 체인 1 g + 팔 자중 1 g']['SF'], c3n['손만']['SF']) / NEED_MIS
new['릴리프 구석 R1.5 — 겉면 응력이 순단면의 몇 배까지 SF 2인가'] = round(k_allow, 2)
# 두께 대조(같은 식, 같은 하중 — 과사양 · 하한 확인)
cmp_t = {}
for t_ in (3.0, 4.0, 5.0, 6.0):
    zr = 420.0 + t_
    Ms = M_self * t_ / 5.0
    M_ = F_TUBE * (A1['z'] - zr) + Fz1 * (y_end - (83.0 - t_ / 2)) + Ms
    v_ = vm(M_ / (bw * t_ ** 2 / 6), T1 / (bw * t_ ** 2 / 3)); vk_ = vm(M_ / (bw * t_ ** 2 / 6) * KI, T1 / (bw * t_ ** 2 / 3))
    cmp_t['t%.0f' % t_] = {'밑동 SF(손 + 체인 1 g + 자중)': sf(v_, SY_SUS), '굽힘 안쪽 겉면 SF': sf(vk_, SY_SUS), '발 볼트 줄 순단면 SF': sf(M_ / (b_fn * t_ ** 2 / 6), SY_SUS),
                           '질량 g(어림, 141,747 mm3 x t/5)': round(sig(P)['mass'] * t_ / 5.0)}
new['두께 대조'] = cmp_t
chain['관 손 당김 50 N'] = new
# (다) 발 볼트 CB5-16_M03_ARM_3 · _4 (대차판 A5052 탭, 물림 11.0): 받침점 발 끝 Y 92(볼트에서 4) · 받침점이 0.5 안으로 들어오면(3.5)
T4, T35 = M1 / 4.0 / 2, M1 / 3.5 / 2
fb = {}
for tq in (4.0, 4.5):
    c = hc.calc(d=5, le=11.0, load=round(T4, 1), torque=tq, base='A5052', dw=8.5, dh=5.5, sf_min=NEED_MIS)
    fb['%.1f N·m' % tq] = pick(c, ('sf_operating', 'sf_tightening', 'ok', 'engage_ratio'))
fb['당김 N/개(받침점 Y 92 · 받침점 Y 91.5)'] = [round(T4, 1), round(T35, 1)]
fb['받침점 3.5일 때 외력 암나사 전단'] = hc.calc(d=5, le=11.0, load=round(T35, 1), torque=4.0, base='A5052', dw=8.5, dh=5.5, sf_min=NEED_MIS)['sf_operating']
fb['머리 좌면(체인 팔 SUS304 한계 면압 400, 4.0 N·m)'] = round(400 * math.pi / 4 * (8.5 ** 2 - 5.5 ** 2) / 4000, 2)
fb['t3 · CB5-12(물림 9) 때 당김 N/개'] = R0[P]['새 하중(관 손 당김 50 N)']['발 볼트 CB5-12 x2(물림 9, A5052) 당김 N/개 · 손계산'][0]
chain['발 볼트 CB5-16_M03_ARM_3 · _4 -> 대차판 탭(물림 11.0, A5052)'] = fb
# 체인 끝 볼트 CB5-16_M03_ARM_5 · _6 (끝 브래킷 임시 형상, 물림 10.0): 외력 = 체인 끝 3 g + X 관성, 끝 브래킷 재질 미정 -> 표에서 가장 약한 POM(60 MPa)으로 아래 한계
F_end = (CH['오조작']['Fz_3g_N'] + CH['오조작']['Fx_N']) / 2
ce = hc.calc(d=5, le=10.0, load=round(F_end, 1), torque=0.0, base='POM', dw=8.5, dh=5.5, sf_min=NEED_MIS)
chain['체인 끝 볼트 CB5-16_M03_ARM_5 · _6 -> 끝 브래킷(임시 형상, 물림 10.0)'] = {'외력 N/개(체인 3 g + 오조작 X 관성, 반씩)': round(F_end, 1), 'sf_operating(모재를 POM 60 MPa로 본 아래 한계)': ce['sf_operating'],
                                                                 'note': '끝 브래킷은 임시 형상이라 조임 값은 실물 형번이 온 뒤(자리 · 하중은 그대로, 길이만 12 -> 16)'}
# (라) 탭 귀 · M5 탭(물림 5.0). 팔 1 플랜지 끝 Y 106, 볼트 Y 100
y_fl_end, y_tap = 106.0, taps[0]['center'][0]; assert y_tap == 100.0
T_px = F_TUBE * (y_fl_end - A1['y']) / (y_fl_end - y_tap) / 2
Rp = F_TUBE * (y_tap - A1['y']) / (y_fl_end - y_tap)
h1 = pz[4] - pz[3]; h2 = py[6] - py[5]                                    # 귀 1 높이 Z 600~648 = 48, 귀 2 폭 Y 136~184 = 48
M_e1 = F_TUBE * (y_in - A1['y']); Z_e = h1 * te ** 2 / 6; Z_en = (h1 - 2 * 5.0) * te ** 2 / 6
M_e2 = F_TUBE * (z_top - A2['z'])
ear = {'귀 1 뿌리(Y 83, 48 x t5) MPa · SF': [round(M_e1 / Z_e, 1), sf(M_e1 / Z_e, SY_SUS)],
       '귀 1 볼트 줄 순단면(-X 당김, 받침점 팔 1 플랜지 끝 Y 106) MPa · SF': [round(Rp * (y_fl_end - y_tap) / Z_en, 1), sf(Rp * (y_fl_end - y_tap) / Z_en, SY_SUS)],
       '귀 2 뿌리(Z 845, 48 x t5, 팔 2 관 X 50 N) MPa · SF': [round(M_e2 / (h2 * te ** 2 / 6), 1), sf(M_e2 / (h2 * te ** 2 / 6), SY_SUS)],
       'CB5-16_M08_PX :6 · :7 당김 N/개(팔 1, -X 당김)': round(T_px, 1), 't3 때': R0[P]['탭 귀 · 탭']['CB5-16_M08_PX 당김 N/개(팔 1, -X 당김)']}
tap = {('%.1f N·m' % tq): hc.calc(d=5, le=5.0, load=round(T_px, 1), torque=tq, base='SUS304', dw=8.5, dh=5.5, sf_min=NEED_MIS) for tq in (1.5, 2.0, 3.0, 4.5)}
ear['M5 탭(귀 t5, 물림 5.0, SUS304)'] = {k: pick(v, ('sf_operating', 'sf_tightening', 'engage_ratio')) for k, v in tap.items()}
ear['나사가 뭉개지는 조임 토크 N·m(K 0.2 · 나사 고정제 K 0.14)'] = [round(0.6 * SY_SUS * math.pi * 5 * 5.0 * 0.75 * 0.5 * k_ * 5 / 1000, 2) for k_ in (0.2, 0.14)]
ear['1.5 N·m, K 0.14(나사 고정제)면 조임 암나사 전단'] = round(0.6 * SY_SUS * math.pi * 5 * 5.0 * 0.375 / (1500 / (0.14 * 5)), 2)
chain['탭 귀 · 탭'] = ear
R[P] = chain
k1 = '손 + 체인 1 g + 팔 자중 1 g'
row(P, '오조작 관 손 당김 50 N(팔 1, Y) + 체인 1 g + 자중 — 웨브 밑동 Z 425', c1[k1]['SF'], NEED_MIS,
    't3 1.13. 손만 %s · 자중 빼면 %s · 3 g 합 %s. 판금 변환 뒤 굽힘 안쪽 겉면 %s. 소성 모멘트 비 %s' % (
        c1['손만']['SF'], c1['손 + 체인 1 g']['SF'], c1['손 + 체인 3 g + 자중 3 g(보수)']['SF'], sf(vk, SY_SUS), new['밑동 소성 모멘트 / (손 + 체인 1 g + 자중) 모멘트']))
row(P, '오조작 관 손 당김 50 N(팔 1, Y) + 체인 1 g + 자중 — 발 볼트 줄 순단면(머리 누름 무시)', sf(s_fn, SY_SUS), NEED_MIS, '첫 회차에 안 본 단면(t3이면 %s). 자중 빼면 %s' % (cmp_t['t3']['발 볼트 줄 순단면 SF'], sf(s_fn0, SY_SUS)))
row(P, '오조작 관 손 당김 50 N(팔 2, Z) + 체인 1 g + 자중 — 웨브 릴리프 순폭 30', c2n[k1]['SF'], NEED_MIS, 't3 2.10. 구석 R1.5 — 응력 집중 %s배까지 SF 2' % new['릴리프 구석 R1.5 — 겉면 응력이 순단면의 몇 배까지 SF 2인가'])
row(P, '오조작 관 손 당김 50 N(팔 2, X) — 웨브 릴리프 Z 653', c3n['손만']['SF'], NEED_MIS, 't3 3.01')
row(P, '오조작 관 손 당김 50 N(팔 2, Z) + 체인 1 g + 자중 — 윗판 뿌리 Y 83', new['팔 2 관을 Z로 50 N + 체인 1 g + 자중 — 윗판 뿌리 Y 83']['SF'], NEED_MIS, '')
row(P, '오조작 관 손 당김 — 탭 귀 1 볼트 줄', ear['귀 1 볼트 줄 순단면(-X 당김, 받침점 팔 1 플랜지 끝 Y 106) MPa · SF'][1], NEED_MIS, 't3 6.15')
row('CB5-16_M03_ARM_3 · _4(발)', '오조작 — 외력 암나사 전단(대차판 A5052 물림 11.0, 당김 %.0f N/개)' % T4, fb['4.0 N·m']['sf_operating']['암나사 전단'], NEED_MIS, '받침점이 0.5 들어오면 %s' % fb['받침점 3.5일 때 외력 암나사 전단']['암나사 전단'])
row('CB5-16_M03_ARM_3 · _4(발)', '조임 암나사 전단(4.0 N·m)', fb['4.0 N·m']['sf_tightening']['조임 암나사 전단'], 1.0, '4.5 N·m면 %s' % fb['4.5 N·m']['sf_tightening']['조임 암나사 전단'])
row('CB5-16_M08_PX :6~:9', '조임 암나사 전단(귀 t5 물림 5.0, 1.5 N·m — DP5-EX3 조건 ②)', tap['1.5 N·m']['sf_tightening']['조임 암나사 전단'], 1.0,
    't3 1.45. 3.0 N·m %s · 4.5 N·m %s(뭉개짐)' % (tap['3.0 N·m']['sf_tightening']['조임 암나사 전단'], tap['4.5 N·m']['sf_tightening']['조임 암나사 전단']))
row('CB5-16_M08_PX :6~:9', '오조작 — 외력 암나사 전단(당김 %.0f N/개)' % T_px, tap['1.5 N·m']['sf_operating']['암나사 전단'], NEED_MIS, '')

# ================================================================== 2) 대차판 P_M03_CAR_PLATE (윗변 M5 탭 밑구멍 12 -> 16)
P = 'P_M03_CAR_PLATE'
seat = cyl(P, 'Y', 5.5); thr = cyl(P, 'Y', 3.3); ttap = cyl(P, 'Z', 2.1); stap = cyl(P, 'Y', 2.1)
assert len(seat) == 4 and all(abs(c['depth'] - 1.5) < 1e-6 for c in seat) and len(thr) == 4 and len(ttap) == 2 and len(stap) == 2
assert all(c['from'] == 404.0 and c['to'] == 420.0 and c['center'][1] == 88.0 for c in ttap), ttap
tp, pw = 12.0, 220.0
wall_minor = 92.0 - 88.0 - 2.1; wall_major = 92.0 - 88.0 - 2.5
Fv = 4.0 * 1000 / (0.2 * 5)
p_th = (Fv + T4) * math.tan(math.radians(30)) / (math.pi * 5 * 11.0)       # 나사산 쐐기(마찰 0, 보수)로 벽을 미는 압력
s_hoop = p_th * 2.5 / wall_major
# 체인 팔이 대차판 윗변에 거는 모멘트(X축 둘레) — 판 약축, 발 폭 40만 받는다고 봄(보수) / 지배 단면 Z 279에 더하면
s_top = M1 / (bw * tp ** 2 / 6)
Z279 = pw * tp ** 2 / 6
M_mis = 453.3 * 86 + 226.7 * 279
dist = min(math.hypot(c['center'][0] - (-1955.0), 0) for c in ttap)
R[P] = {'형상(STEP)': {'윗변 탭 밑구멍 Ø4.2 (X, Y) · Z 구간': [[c['center'], c['from'], c['to']] for c in ttap], '옆 탭 밑구멍 Ø4.2 (X, Z) · Y 구간': [[c['center'], c['from'], c['to']] for c in stap],
                      '좌면 Ø11 x4 깊이': 1.5, '서명 부피 mm3 · 질량 g': [sig(P)['volume'], sig(P)['mass']]},
        '윗변 탭 벽(+Y 면까지) mm — 밑구멍 Ø4.2 기준 · 나사 큰지름 Ø5 기준': [round(wall_minor, 2), round(wall_major, 2)],
        '얇은 벽 고리 응력(어림: 예압 4,000 + 당김 %.0f N, 나사산 30° 쐐기, 물림 11)' % T4: {'미는 압력 MPa': round(p_th, 1), '벽 1.5 고리 응력 MPa': round(s_hoop, 1), 'SF(A5052 195)': sf(s_hoop, SY_AL)},
        '윗변 국부 굽힘(체인 팔 모멘트 %.0f N·mm, 폭 40 x t12)' % M1: {'sigma MPa': round(s_top, 1), 'SF': sf(s_top, SY_AL)},
        '지배 단면 Z 279(폭 220)': {'운전 SF(그대로)': 30.5, '오조작 모멘트 N·mm · SF': [round(M_mis), sf(M_mis / Z279, SY_AL)],
                              '오조작 + 체인 팔 손 당김 모멘트(같이 걸린다고 본 보수 값) SF': sf((M_mis + M1) / Z279, SY_AL)},
        '좌면 줄 단면 Z 241': {'운전 SF(첫 회차 값, 형상 그대로)': R0[P]['좌면 줄 단면(Z 241, 구멍 Ø6.6 x2 + 좌면 Ø11 x2)']['운전 SF(지배 단면 Z 279의 30.5에서 환산)']},
        '윗변 탭 ↔ 옆 탭(X -1955, Z 410) 축 사이 mm': round(abs(-1940.0 - (-1955.0)), 1),
        'note': '밑구멍이 4 깊어진 것은 윗변에서 Z 404까지 — 지배 단면(Z 279)과 좌면 줄(Z 241)에서 125 넘게 떨어져 있다. t12 과사양(FEA-22)은 그대로'}
row(P, '운전 — 좌면 줄 단면 Z 241', R0[P]['좌면 줄 단면(Z 241, 구멍 Ø6.6 x2 + 좌면 Ø11 x2)']['운전 SF(지배 단면 Z 279의 30.5에서 환산)'], NEED_RUN, '지배 단면 Z 279는 30.5 그대로. 과사양(FEA-22) 그대로', '첫 회차 수치 다시 씀(단면 그대로)')
row(P, '오조작(MGPM 머리 압력 + 접선) + 체인 팔 손 당김 — 지배 단면 Z 279', sf((M_mis + M1) / Z279, SY_AL), NEED_MIS, '체인 팔 모멘트 없이 %s' % sf(M_mis / Z279, SY_AL))
row(P, '오조작 — 윗변 탭 얇은 벽 1.5 고리 응력(어림)', sf(s_hoop, SY_AL), NEED_MIS, '살 1.9(밑구멍 기준)는 M-03 2.5 미달 — 검도 예외 요청 3의 강도 수치')
car_b = R0[P]['CB6-20_M03_CAR x4 -> MGPM25 몸(물림 9.24, 6 N·m)']
row('CB6-20_M03_CAR', '조임 암나사 전단(MGP 몸, 물림 9.24, 6 N·m)', car_b['운전']['sf_tightening']['조임 암나사 전단'], 1.0, '', '첫 회차 수치 다시 씀(볼트 · 탭 그대로)')

# ================================================================== 3) CB6-20_M03_LIFT_TOP x4 (MGPM 끝판 t9 관통 탭, 물림 8.48 — DP5-EX1)
lift = {}
for tq in (6.0, 8.0):
    lift['%.1f N·m' % tq] = {cn: pick(hc.calc(d=6, le=8.48, load=M03['bolts'][cn]['G1_TOP_MGP_CB6_le12_SS400']['inputs']['load_N'], torque=tq, base='SS400', dw=10.0, dh=6.6, sf_min=need),
                                      ('sf_operating', 'sf_tightening', 'engage_ratio', 'ok')) for cn, need in (('운전', NEED_RUN), ('오조작', NEED_MIS))}
R['CB6-20_M03_LIFT_TOP'] = {'하중': 'mech_M03 볼트 표 G1(운전 301 · 오조작 681.7 N/개 — FUNC-01 플로트 뒤로는 493 N이 4개에 나뉘어 이보다 작다, 보수)', '물림 8.48': lift,
                            '첫 회차 CB6-16 물림 7.74(8 N·m) 조임 암나사 전단': R0['CB6-16_M03_LIFT']['물림 7.74(8 N·m)']['오조작']['sf_tightening']['조임 암나사 전단'],
                            'note': '물림 8.48 = 1.41d < 1.5d — 구매품 끝판 두께가 정하는 최대(결정로그 DP5-EX1 조건부 승인). 볼트 끝 ↔ 실린더 몸 4.0은 검도 값'}
row('CB6-20_M03_LIFT_TOP', '조임 암나사 전단(끝판 물림 8.48, 목표 6.0 N·m)', lift['6.0 N·m']['오조작']['sf_tightening']['조임 암나사 전단'], 1.0, '상한 8.0 N·m면 %s. CB6-16 때 1.21' % lift['8.0 N·m']['오조작']['sf_tightening']['조임 암나사 전단'])
row('CB6-20_M03_LIFT_TOP', '오조작 — 외력 암나사 전단(681.7 N/개)', lift['6.0 N·m']['오조작']['sf_operating']['암나사 전단'], NEED_MIS, '')

# ================================================================== 4) 관 브래킷 팔 1 P_M08_TUBE_BRKT_ARM_1 (PET-CF, 플랜지 Y 46~106, 볼트 구멍 Y 100)
P = 'P_M08_TUBE_BRKT_ARM_1'
a1 = GEO[P]['new']
assert [c['center'][0] for c in a1['cyl'] if c['axis'] == 'X'] == [100.0, 100.0] and planes(P, 'Y') == [46.0, 78.0, 106.0]
y_contact = 78.0                                                          # 체인 팔 웨브 바깥 모서리(웨브 Y 78~83, 전에는 80) — 플랜지가 체인 팔에 닿기 시작하는 자리
Zp = (32 - 6.5) * 8 ** 2 / 6; Ze = 40 * 6 ** 2 / 6; Ze_n = (40 - 2 * 5.5) * 6 ** 2 / 6
s1 = F_TUBE * 40 / Zp
s2 = F_TUBE * (y_contact - A1['y']) / Ze
s3 = Rp * (y_fl_end - y_tap) / Ze_n
tau_l = Rp / ((40 - 2 * 5.5) * 6) * 1.5
tau = F_TUBE * 31 / (0.30 * 40 * 6 ** 2)
r0a = R0['관 브래킷(PET-CF)']['P_M08_TUBE_BRKT_ARM_1']
tb1 = {'판 뿌리(Z 하중, 팔 40) MPa · 층간 SF · 항복 SF': [round(s1, 2), sf(s1, SY_PET_LAYER), sf(s1, SY_PET)],
       '플랜지 Y 78 단면(+X 누름, 팔 22) MPa · 층간 SF': [round(s2, 2), sf(s2, SY_PET_LAYER)],
       '플랜지 볼트 줄 순단면(-X 당김, 받침점 플랜지 끝 Y 106, 볼트 Y 100) MPa · 층간 SF · 항복 SF': [round(s3, 2), sf(s3, SY_PET_LAYER), sf(s3, SY_PET)],
       '볼트 줄 ~ 플랜지 끝 살 전단(받침점 반력 %.0f N) MPa · 층간 전단 SF' % Rp: [round(tau_l, 2), sf(tau_l, SY_PET_LAYER / math.sqrt(3))],
       '플랜지 비틀림 MPa · 층간 SF': [round(tau, 2), sf(tau, SY_PET_LAYER / math.sqrt(3))],
       '볼트 구멍–플랜지 끝 살': y_fl_end - y_tap - 2.75, '볼트 당김 N/개': round(T_px, 1),
       '첫 회차(플랜지 끝 Y 100 · 볼트 Y 94)': {'볼트 줄 순단면 MPa · 층간 SF': r0a['귀 볼트 줄 순단면(-X 당김, 받침점 Y 100) MPa · 층간 SF · 항복 SF'][:2], '볼트 당김 N/개': R0['P_M03_CHAIN_ARM']['탭 귀 · 탭']['CB5-16_M08_PX 당김 N/개(팔 1, -X 당김)']},
       '서명 부피 mm3 · 질량 g': [sig(P)['volume'], sig(P)['mass']]}
A_seat = math.pi / 4 * (8.5 ** 2 - 5.5 ** 2)
tb1['머리 좌면(PET-CF 한계 면압 60) 1.5 N·m 예압 1,500 + 당김'] = round(PG_PET * A_seat / (1500 + T_px), 2)
R[P] = tb1
row(P, '오조작 관 손 당김 50 N(-X) — 플랜지 볼트 줄 순단면(층간 30 MPa)', sf(s3, SY_PET_LAYER), NEED_MIS, '첫 회차 2.75(볼트 Y 94). 먼 관 구멍 ~ 볼트 팔이 38 -> 44로 길어졌다. 항복 60이면 %s' % sf(s3, SY_PET))
row(P, '오조작 관 손 당김 50 N(Z) — 판 뿌리(층간 30 MPa)', sf(s1, SY_PET_LAYER), NEED_MIS, '판 · 관 구멍 그대로')
row('CB5-16_M08_PX :6 · :7', '조임 좌면(PET-CF, 1.5 N·m) + 오조작 당김 %.0f N' % T_px, tb1['머리 좌면(PET-CF 한계 면압 60) 1.5 N·m 예압 1,500 + 당김'], 1.0, '예압만이면 1.32')

# ================================================================== 5) 형상 · 하중이 그대로인 부품 — 첫 회차 수치를 다시 쓰고 판정만 새로(E-17 '설계 판정은 다시 쓰지 않는다', STEP sha 같음)
REUSE = ('P_M03_GCOV_RBRKT_SM', 'P_M03_GCOV_SM', 'P_M03_IDLER_SHAFT', 'P_M03_IDLER_SPACER', 'P_M08_TUBE_BRKT_ARM_2', 'P_M08_TUBE_CLAMP_CAR')
for j in R0['_judge']:
    if j['부품'] in REUSE:
        row(j['부품'], j['경우'], j['SF'], j['필요'], j['note'], '첫 회차 수치 다시 씀(STEP sha · 서명 같음)')
for k in REUSE:
    s0 = [v for kk, v in PARTS.items() if kk.endswith('/' + k)]
    assert len(s0) == 1
R['_reused_signature'] = {k: [sig(k)['volume'], sig(k)['mass'], sig(k)['material']] for k in REUSE}

# 과사양(M-09): 부품마다 지배하는 경우(SF / 필요가 가장 낮은 줄)
ov = {}
for j in JUDGE:
    if j['필요'] == 1.0 or not j['부품'].startswith('P_') or '어림' in j['경우']: continue      # 국부 어림(탭 벽)은 두께 판정에 안 씀
    r_ = j['SF'] / j['필요']
    if j['부품'] not in ov or r_ < ov[j['부품']]['배수']:
        ov[j['부품']] = {'배수': round(r_, 2), '경우': j['경우'], 'SF': j['SF'], '필요': j['필요'], '과사양': r_ >= 3}
R['_overspec'] = ov
R['_judge'] = JUDGE
R['_coverage'] = {'대상 부품(가공품 9 + 볼트 묶음 5)': sorted(set(j['부품'] for j in JUDGE)), '판정 줄 수': len(JUDGE), '못 한 부품': []}
json.dump(R, open(ROOT + '/fea/results/detail_DP-5_fea1_handcalc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('줄 %d, 부품 %d, 가장 낮은 5:' % (len(JUDGE), len(set(j['부품'] for j in JUDGE))))
for j in sorted([j for j in JUDGE if j['필요'] != 1.0], key=lambda j: j['SF'] / j['필요'])[:5]:
    print('  %-26s | %-60s | SF %-5s 필요 %s | %s' % (j['부품'], j['경우'][:60], j['SF'], j['필요'], j['판정']))
bad = [j for j in JUDGE if not j['판정'].startswith('됨')]
print('미달 · 동작 %d' % len(bad)); [print('  !!', j['부품'], j['경우'], j['SF']) for j in bad]
print('FEA 확인 대상(+10 %% 안) %d:' % len([j for j in JUDGE if 'FEA' in j['판정']]), [(j['부품'], j['SF']) for j in JUDGE if 'FEA' in j['판정']])
print('과사양:', {k: v['배수'] for k, v in ov.items() if v['과사양']})
print('-> fea/results/detail_DP-5_fea1_handcalc.json')
