# -*- coding: utf-8 -*-
"""디테일링 2회째 해석부 손계산(FSAP_v2.33.3, 2026-11-29). FEA 못 함 — 환경 없음(D-16). CAD 안 씀.
새로 푸는 것(나머지는 지난 손계산 수치를 다시 쓰고 판정만 새로 — tools/out/detail/fea/r2_judge.py)
 1) 보 P_M07_BEAM 끝 얹힘 넘어짐: DP-3 계열 스크립트(detail_DP-3_handcalc.py + 수정 1회차 입력 바꿈)를 v2.33.3 서명으로 다시 돌림
    (FEA-DP3-3 "전체 해석부가 하중 표를 서명 질량(HMI 팔 포함)으로 고쳐 다시 판정")
 2) HMI 팔 뿌리: X 치우침 비틀림(DP6-D6 "해석부가 다음에 표에 넣음")
 3) 플랩 막대 XN 가운데 탭 순단면: DP-2 순단면 x DP-6 패드 힘(213.3 · 321.1 N)
 4) PET-CF 좌면 조임: K 0.2 · 0.14 x 1.0 · 1.5 N·m (결정로그 DP-3 "1.0 N·m로 낮출지는 해석부 · PM이 정한다")
 5) 출력 방향 지정안(판금부 PR-02 · PR-05)의 층 방향 강도
 6) 레벨러 한 개 몫 하중(구매부 "다리 수는 해석부")
실행: python -X utf8 -B fea/cases/detail_2026-11-29_handcalc.py -> fea/results/detail_2026-11-29_handcalc.json"""
import json, math, sys
ROOT = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP'
OUT = ROOT + '/fea/results/detail_2026-11-29_handcalc.json'
G = 9.81
RES = {}

# ------------------------------------------------------------------ 1) 보 계열 다시
src = open(ROOT + '/fea/cases/detail_DP-3_handcalc.py', encoding='utf-8').read()
SUBS = [("'/fea/results/detail_DP-3_stepgeo.json'", "'/fea/results/detail_DP-3_fea1_stepgeo.json'"),
        ("+ 4 * 0.00374", "+ 4 * PARTS['U1_FRAME/CB5-16_M07_CAP']['mass'] / 1000.0"),
        ("'덮개 CB5-12 x8 -> 덮개 플랜지 탭 t3(1.5 N·m 지정)'", "'덮개 CB5-16 x8 -> 덮개 플랜지 탭 t3(상한 1.5 N·m)'")]
for a, b in SUBS:
    assert src.count(a) == 1, a
    src = src.replace(a, b)
TAIL = "\njson.dump(R, open(ROOT + '/fea/results/detail_DP-3_handcalc.json'"
assert src.count(TAIL) == 1
src = src.split(TAIL)[0]                      # 앞 묶음 결과 파일은 쓰지 않는다
ns = {'__name__': 'r2_beam'}
exec(compile(src, 'detail_DP-3_handcalc.py(v2.33.3 입력)', 'exec'), ns)
R3, PARTS = ns['R'], ns['PARTS']
assert R3['_doc'].replace('\\', '/').endswith('FSAP_v2.33.3.sc'), R3['_doc']
PREV = json.load(open(ROOT + '/fea/results/detail_DP-3_fea1_handcalc.json', encoding='utf-8'))
RUN, MIS = '운전 3 g + 끌림 Y 30 N', '오조작 3 g + 손 500 N + 끌림 Y 100 N'
tip = {}
for k, v in R3['1d_tipping'].items():
    if k == 'note': continue
    pk = [p for p in PREV['1d_tipping'] if p[:3] == k[:3] and (('이음판' in p) == ('이음판' in k))]
    pv = PREV['1d_tipping'][pk[0]] if pk else None
    tip[k] = {'운전': v[RUN]['볼트 복원 포함 SF'], '오조작': v[MIS]['볼트 복원 포함 SF'], '끝': v[RUN]['끝'], 'e_mm': v[RUN]['e_mm'], 'T_Nmm': v[RUN]['T_Nmm'], 'R_N': v[RUN]['R_N'],
              '기준 대비 %(운전)': v[RUN]['기준 대비 %'],
              'v2.31.1 운전 · 오조작': [pv[RUN]['볼트 복원 포함 SF'], pv[MIS]['볼트 복원 포함 SF']] if pv else None}
now = R3['1c_on_beam_now(서명 상자 가운데 어림)']
RES['1_beam'] = {'doc': R3['_doc'], 'doc_hash': R3['_doc_hash'], 'tipping': tip,
                 '보에 걸린 질량 kg(서명 어림) 지금 · v2.31.1 · 표 모델': [now['합 kg'], PREV['1c_on_beam_now(서명 상자 가운데 어림)']['합 kg'], now['표 모델 합 kg']],
                 '유닛별(지금)': now['유닛별'], '유닛별(v2.31.1)': PREV['1c_on_beam_now(서명 상자 가운데 어림)']['유닛별'],
                 'note': 'A · B · E = 표 하중(v2.3.4), C · D = 서명 질량 어림(상자 가운데 — 기본 재질 임시 형상이 섞인 민감도). 판정은 B(표 모델 + 지금 형상), C · D는 표 하중을 고칠 근거'}
# 고친 하중 표: 표 모델(v2.3.4, 카탈로그 질량)에 그 뒤 보 앞벽에 달린 HMI 팔 묶음을 더한다(표에 없던 하중 길).
# 패널은 설계안 임시 2.0 kg(모델 4.28 kg은 기본 재질 — E-09), 나머지는 서명 질량 · 상자 가운데.
HMI = [('HMI 패널(임시 2.0 kg)', 2.0, 'U8_PNEU/U8_HMI_PANEL')] + [(n, None, 'U8_PNEU/' + n) for n in
       ('P_M08_HMI_PLATE_SM', 'HFS8-4080-562_M08_HMI', 'P_M08_HMI_MOUNT_ML', 'P_M08_HMI_LBRK_RT_SM', 'P_M08_LBRK_H1_SM', 'P_M08_LBRK_H2_SM')]
add = []
for nm, m, key in HMI:
    v = PARTS[key]; bx = v['bbox']
    add.append((nm, m if m is not None else v['mass'] / 1000.0, (bx[0] + bx[1]) / 2, (bx[2] + bx[3]) / 2))
m_hw = sum(v['mass'] for k, v in PARTS.items() if k.startswith('U8_PNEU/') and '_HMI' in k and (k.split('/')[-1].startswith(('CB5', 'HNTT', 'HFC')))) / 1000.0
add.append(('HMI 볼트 · T너트 · 캡', m_hw, 1185.0, -150.0))
T_old = list(ns['LOADS_T'])
ns['LOADS_T'] = T_old + add
XA, XB, mb, xe, EN, ro = ns['XA'], ns['XB'], ns['m_beam_now'], ns['xe_now'], ns['END_N'], ns['ro']
fixd = {'F 고친 표(표 + HMI 팔 묶음) + 지금 형상': ns['tipping']('table', XA, XB, mb, xe, EN, 0.0),
        'G 고친 표 + 받침 Y 132부터(바깥 R12)': ns['tipping']('table', XA, XB, mb, xe, EN, ro)}
_F = ns['F_SPL']; ns['F_SPL'] = 6 * ns['FP'] * 0.15
fixd['F + 이음판 기둥 쪽 CB5-16 4 -> 6'] = ns['tipping']('table', XA, XB, mb, xe, EN, 0.0)
fixd['G + 이음판 기둥 쪽 CB5-16 4 -> 6'] = ns['tipping']('table', XA, XB, mb, xe, EN, ro)
ns['F_SPL'] = 8 * ns['FP'] * 0.15
fixd['G + 이음판 기둥 쪽 CB5-16 4 -> 8'] = ns['tipping']('table', XA, XB, mb, xe, EN, ro)
ns['F_SPL'] = _F; ns['LOADS_T'] = T_old
RES['1_beam']['고친 하중 표'] = {'더한 줄(이름 · kg · X · Y)': [(n, round(m, 3), round(x, 1), round(y, 1)) for n, m, x, y in add], '더한 합 kg': round(sum(a[1] for a in add), 2),
                               '경우': {k: {'운전': v[RUN]['볼트 복원 포함 SF'], '오조작': v[MIS]['볼트 복원 포함 SF'], '끝': v[RUN]['끝'], 'e_mm': v[RUN]['e_mm'], 'T_Nmm': v[RUN]['T_Nmm'], 'R_N': v[RUN]['R_N'],
                                           '볼트 없이(반폭/e)': v[RUN]['볼트 없이(반폭/e)'], '정지 1 g': v['정지 1 g']['볼트 복원 포함 SF'], '기준 대비 %(운전)': v[RUN]['기준 대비 %']} for k, v in fixd.items()}}
# 그 밖 보 계열 값(형상 · 식 같음 — 값이 v2.31.1과 같은지)
same = []
for key in ('1g_beam_stress', '1h_beam_deflection_Z_mm', '2_splice', '3_cap', '4_pet_cf_parts', '1f_web_crippling', '1e_open_end_distortion'):
    same.append((key, json.dumps(R3.get(key), ensure_ascii=False, sort_keys=True) == json.dumps(PREV.get(key), ensure_ascii=False, sort_keys=True)))
RES['1_beam']['다른 절이 v2.31.1 결과와 같은가'] = dict(same)
RES['1_beam']['열린 끝 찌그러짐(B · C) 운전 · 오조작'] = R3['1e_open_end_distortion'] if not dict(same)['1e_open_end_distortion'] else '같음(15.1 · 12.2 / 가장 보수 3.27 · 2.65)'

# ------------------------------------------------------------------ 2) HMI 팔 뿌리 X 치우침 비틀림
SY_SUS, SY_AL, SHEAR = 205.0, 195.0, 0.577
arm = PARTS['U8_PNEU/HFS8-4080-562_M08_HMI']['bbox']; pan = PARTS['U8_PNEU/U8_HMI_PANEL']['bbox']; plt = PARTS['U8_PNEU/P_M08_HMI_PLATE_SM']
xa = (arm[0] + arm[1]) / 2
m_pan, m_plt = 2.0, plt['mass'] / 1000.0            # 패널 2.0 kg = 설계안 임시(모델 4.28 kg은 기본 재질, E-09)
dx_pan, dx_plt, dx_far = (pan[0] + pan[1]) / 2 - xa, (plt['bbox'][0] + plt['bbox'][1]) / 2 - xa, pan[1] - xa
T1g = (m_pan * dx_pan + m_plt * dx_plt) * G
cases = {'운전 3 g': (3 * T1g, 2.0), '운전 1 g(누름 30 N은 Y 힘 — 비틀림 없음)': (T1g, 3.0), '오조작 1 g + 손 100 N 먼 구석(X %g, 아래)' % pan[1]: (T1g + 100.0 * dx_far, 2.0)}
FP_T, FP_TAP, MU = 4000.0, 4500.0, 0.15           # T너트 4 N·m(D-54 임시) · 받침판 탭 4.5 N·m
V_M5 = SHEAR * 1080.0 * 14.2                        # CB(12.9) 전단 한도
hm = {'팔 축 X': xa, '치우침 mm(패널 · 판 · 먼 구석)': [round(dx_pan, 1), round(dx_plt, 1), round(dx_far, 1)], 'T 1 g N·mm': round(T1g), '경우': {}}
MAIN = {'운전 3 g': (74.4, 1409.0), '운전 1 g(누름 30 N은 Y 힘 — 비틀림 없음)': (205.0 / 5.25, 738.0), '오조작 1 g + 손 100 N 먼 구석(X %g, 아래)' % pan[1]: (205.0 / 2.84, 1366.0)}
for nm, (T, need) in cases.items():
    # 팔 쪽: 한 장 L 긴 다리 볼트 4(Z 420 · 460, 높이 80의 밑 · 윗 모서리가 받침) — 먼 줄 당김
    f_arm = T * 60.0 / (2 * (60.0 ** 2 + 20.0 ** 2))
    # 받침판 쪽: 한 장 L 짧은 다리 볼트 2(Z 412 · 468, 사이 56) 옆힘(X)
    f_side_L = T / 56.0
    # H형 L 2(받침판 볼트 Z 370 · 510, X 1185)가 같이 받으면: 볼트 4개 무리(가운데 X 1208 · Z 440)
    pts = [(1185.0, 370.0), (1185.0, 510.0), (1231.0, 412.0), (1231.0, 468.0)]
    cx, cz = sum(p[0] for p in pts) / 4, sum(p[1] for p in pts) / 4
    rr = [math.hypot(p[0] - cx, p[1] - cz) for p in pts]
    f_grp = [T * r / sum(x * x for x in rr) for r in rr]
    sig_main, pull = MAIN[nm]
    sig_in = T / (6.0 * 80.0 ** 2 / 6.0)              # 짧은 다리 면 안 굽힘(t6 x 높이 80)
    fric = (FP_TAP - pull / 2.0) * MU                  # 받침판 쪽 볼트 하나 마찰(당김을 뺀 예압)
    hm['경우'][nm] = {'T N·mm': round(T), '필요': need,
                    '팔 쪽 먼 줄 볼트 당김 N/개': round(f_arm, 1), 'T너트 예압 대비(분리)': round(FP_T / f_arm, 1),
                    '받침판 쪽 옆힘 N/개(한 장 L 혼자)': round(f_side_L, 1), '〃 H형 L 같이(H · L)': [round(f_grp[0], 1), round(f_grp[2], 1)],
                    '마찰 N/개(예압 4.5 kN - 당김 몫)': round(fric, 1), '마찰만 SF(L 혼자 · H 같이)': [round(fric / f_side_L, 2), round(FP_TAP * MU / f_grp[0], 2)],
                    '형상 길 — 볼트 전단 SF(L 혼자)': round(V_M5 / f_side_L, 1), '형상 길 — 구멍 지압 SF(Ø5 x t6, SUS304)': round(SY_SUS / (f_side_L / 30.0), 1),
                    '짧은 다리: 면 밖 굽힘(표 모델) + 면 안 굽힘 MPa': [round(sig_main, 1), round(sig_in, 1)], '합 SF': round(SY_SUS / (sig_main + sig_in), 2), '비틀림 넣기 전 SF': round(SY_SUS / sig_main, 2)}
k_mis = list(cases)[2]
slip = 0.5 / 56.0
hm['미끄러지면(구멍 틈 한쪽 0.25)'] = {'돌림 rad': round(slip, 4), '패널 먼 구석 처짐 mm': round(slip * dx_far, 1)}
hm['note'] = '비틀림은 Z 힘(무게 · 아래로 누르는 손)이 팔 축에서 +X로 치우쳐 생긴다. 화면 누름 30 N은 Y 힘이라 팔 축 둘레 비틀림이 아니라 Z 축 둘레 옆 굽힘(30 x %.0f = %.0f N·mm) — 팔 쪽 볼트 4개의 Y 간격 34로 %.0f N/개(마찰 600 N 안)' % (dx_far, 30 * dx_far, 30 * dx_far / 34.0 / 2)
RES['2_hmi_torsion'] = hm

# ------------------------------------------------------------------ 3) 플랩 막대 XN 가운데 탭 순단면 x 지금 패드 힘
dp2 = json.load(open(ROOT + '/fea/results/detail_DP-2_handcalc.json', encoding='utf-8'))['FLAP_BAR_XN']['net_at_center_tap']['후(깊이 15)']
f_old, f_new = (204.0, 307.0), (213.3, 321.1)
xn = {}
for key, need, i in (('bump_run(순단면 × Ktn 2.377)', 3.0, 0), ('bump_mis(순단면 × Ktn 2.377)', 2.0, 1)):
    s = dp2[key]['sigma_MPa'] * f_new[i] / f_old[i]
    xn[key] = {'DP-2 MPa · SF(패드 힘 %g N)' % f_old[i]: [dp2[key]['sigma_MPa'], dp2[key]['SF']], '지금 MPa(패드 힘 %g N)' % f_new[i]: round(s, 2), 'SF': round(SY_AL / s, 2), '필요': need,
               '기준 대비 %': round((SY_AL / s / need - 1) * 100, 1)}
xn['note'] = 'DP-6이 패드를 10 x 16 t8로 바꿔 한쪽 힘이 204 · 307 -> 213.3 · 321.1 N. DP-6 표는 옛 모델(온 단면 Kt 2) 4.90 · 3.26만 다시 냈다. 여기는 DP-2의 탭 자리 순단면 x Ktn 2.377(E-18 "측정 자료의 최소 단면")에 같은 힘 비를 곱했다'
RES['3_flap_bar_xn'] = xn

# ------------------------------------------------------------------ 4) PET-CF 좌면 조임
A_seat = math.pi / 4 * (8.5 ** 2 - 5.5 ** 2)
lim = 60.0 * A_seat
seat = {'좌면 넓이 mm2(머리 Ø8.5 · 구멍 Ø5.5)': round(A_seat, 2), '한도 N(PET-CF 60 MPa)': round(lim), '표': {}}
for K in (0.2, 0.14):
    for Tq in (1.0, 1.2, 1.5, 2.0):
        Fv = Tq * 1000.0 / (K * 5.0)
        seat['표']['K %.2f · %.1f N·m' % (K, Tq)] = {'예압 N': round(Fv), '좌면 SF': round(lim / Fv, 2), '관 당김 50 N 미끄럼 SF(볼트 1개 마찰 μ 0.15)': round(Fv * MU / 50.0, 1),
                                                    '턱 1,800 N·mm 돌림에 마찰 돌림(머리 평균 반지름 3.5)': round(Fv * MU * 3.5 / 1800.0, 2)}
seat['판정'] = '1.5 N·m는 K 0.2(마른 나사)에서 1.32, 나사 고정제로 K 0.14가 되면 0.92(< 1). 1.0 N·m는 K 0.14에서도 1.39(K 0.2면 1.98)이고 관 당김 50 N 미끄럼 SF는 3.0 이상. -> 목표 1.0 N·m · 상한 1.2 N·m(K 0.14에서 1.15) + 나사 고정제로 적는 것이 맞다(덮개 DP3-EX1의 "목표 1.0 · 상한 1.5"와 같은 틀, 상한만 1.2)'
RES['4_petcf_seat'] = seat

# ------------------------------------------------------------------ 5) 출력 방향 지정안의 층 방향 강도(층간 30 MPa = 항복 60의 0.5배 가정)
RES['5_print_dir'] = {
    'P_M06_CARR(PR-02: -Y 면 바닥, 층이 Y로 쌓임)': {'지난 값(항복 60, 다리 굽힘 X 팔 111.5 · 오조작 손 100 N)': 10.9, '다리 굽힘 응력 방향': 'Z(다리 길이 방향) — 층(XZ 면) 안',
                                               '층 안 SF': 10.9, '가장 불리(전부 층간으로 봐도)': round(10.9 * 0.5, 2), '필요': 2.0, '판정': '됨 — 어느 방향으로 뽑아도 2 이상'},
    'P_M08_TUBE_BRKT_ARM_1(PR-05: +Z, 층 XY)': {'플랜지 볼트 줄(-X 당김, 응력 Y 방향)': {'층간 30': 2.37, '층 안 60(이 방향)': 4.75}, '판 뿌리(Z 당김, 판 t8이 XY에 누움 — 굽힘 응력 X 방향 = 층 안)': {'층간 30': 4.08, '층 안 60(이 방향)': 8.16},
                                           '볼트 줄 ~ 플랜지 끝 살 전단(반력 367 N, 전단면이 층을 가로지름 — 층 안)': {'층간 전단': 5.48, '층 안': round(5.48 * 2, 2)}, '필요': 2.0, '판정': '됨 — +Z(층 XY)가 지배 자리 둘을 모두 층 안으로 돌린다. 지배 4.75'},
    'P_M08_TUBE_BRKT_ARM_2(PR-05: +Z, 층 XY)': {'판 뿌리': {'층간 30': 4.72, '층 안 60': 9.44}, '필요': 2.0, '판정': '됨'},
    'P_M08_TUBE_CLAMP_CAR(PR-05: +Z)': {'귀 면 단면': {'층간 30': 4.4, '층 안 60': 8.8}, '필요': 2.0, '판정': '됨'},
    'P_M08_TUBE_CLAMP_SO_2 · SO_3(FEA-DP3-6: 판 t8 면을 바닥에)': {'판 t8 폭 20 외팔 38': {'층 안 60': 4.55, '층간 30': 2.27}, '필요': 2.0, '판정': '됨(눕히면 4.55, 세우면 2.27 = 기준 +14 %) — 출력 방향 지정 필요'},
    'note': 'PET-CF 층간 강도 0.5배는 가정값(시편 값 없음). 방향을 정해도 층간 값이 2 이상인 것만 됨으로 냈다'}

# ------------------------------------------------------------------ 6) 레벨러 한 개 몫(서명 질량 — 기본 재질 섞임, E-09)
by = {}
lev = {}
for k, v in PARTS.items():
    u = v.get('unit') or k.split('/')[0]
    by.setdefault(u, [0.0, 0.0]); by[u][0] += (v.get('mass') or 0) / 1000.0
    if v.get('material') == 'Default': by[u][1] += (v.get('mass') or 0) / 1000.0
    if 'LEVELER' in k: lev[u] = lev.get(u, 0) + 1
tot = sum(a[0] for a in by.values()); dflt = sum(a[1] for a in by.values())
RES['6_leveler'] = {'레벨러 수(유닛별)': lev, '모델 질량 합 kg': round(tot, 1), '그 가운데 기본 재질 kg(E-09 — 판정에서 뺌)': round(dflt, 1),
                    '유닛별 kg(합 · 기본 재질)': {u: [round(a[0], 1), round(a[1], 1)] for u, a in sorted(by.items()) if a[0] > 1},
                    '고른 평균 N/개(1 g, 전체 ÷ 레벨러 수)': round(tot * G / max(sum(lev.values()), 1), 1),
                    '판정': '못 함 — 레벨러 형번 · 허용 하중 없음(D-119 · D-128), 질량 합에 기본 재질 %.1f kg이 섞임. 평균 몫만 기록' % dflt}

json.dump(RES, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('문서', RES['1_beam']['doc'].replace('\\', '/').split('/')[-1], RES['1_beam']['doc_hash'])
for k, v in tip.items(): print(' 넘어짐', k[:44], '운전', v['운전'], '오조작', v['오조작'], '| v2.31.1', v['v2.31.1 운전 · 오조작'])
for k, v in RES['1_beam']['고친 하중 표']['경우'].items(): print(' 고친 표', k[:40], v)
print(' 더한', RES['1_beam']['고친 하중 표']['더한 줄(이름 · kg · X · Y)'])
print(' 보 걸린 질량', RES['1_beam']['보에 걸린 질량 kg(서명 어림) 지금 · v2.31.1 · 표 모델'], '| 다른 절 같음', dict(same))
for nm, c in hm['경우'].items(): print(' HMI', nm[:24], 'T', c['T N·mm'], '옆힘', c['받침판 쪽 옆힘 N/개(한 장 L 혼자)'], '마찰만', c['마찰만 SF(L 혼자 · H 같이)'], '전단', c['형상 길 — 볼트 전단 SF(L 혼자)'], '합 SF', c['합 SF'], '전', c['비틀림 넣기 전 SF'])
print(' XN', {k: (v['SF'], v['기준 대비 %']) for k, v in xn.items() if k != 'note'})
print(' 좌면', {k: v['좌면 SF'] for k, v in seat['표'].items()})
print(' 레벨러', RES['6_leveler']['레벨러 수(유닛별)'], RES['6_leveler']['모델 질량 합 kg'], RES['6_leveler']['고른 평균 N/개(1 g, 전체 ÷ 레벨러 수)'])
print('->', OUT)
