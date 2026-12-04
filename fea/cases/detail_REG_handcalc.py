# -*- coding: utf-8 -*-
"""REG 해석부 손계산(v2.33.3) — U6 관 미끄럼 안내 P_M08_TUBE_BRKT_U6(다시 그림) · 블록 P_RX19_BLOCK_밀링(턱 걷음 + 선반 M5 관통 탭 2).
FEA 못 함 — 환경 없음(자료대기 D-16). CAD 안 씀.
입력: fea/results/detail_REG_stepgeo.json(바뀐 STEP 2 + 전 STEP 2), tools/out/signatures.json(v2.33.3, 해시 20671be21ddbfc52),
      앞 결과 fea/results/mech_RX-19_handcalc.json(블록 — 바뀐 자리 밖 형상 그대로) · detail_DP-4_handcalc.json(옛 받침)
하중(fea/models.json 표, D-38 전 임시): 운전 = 압력 펴짐 6.3 N + 관 몫 30 g x 3 g, 오조작 = 관 1줄 손 당김 50 N(가장 불리한 방향).
판정(요구서 6-1 = M-09 기본값): 운전 SF 3, 오조작 SF 2, SF < 1.2 = 영구 변형(동작). 과사양 = 지배 SF가 필요치의 3배 이상.
모델에서 달라진 것(이유는 보고서 0절): 받침이 '블록 -X 면에 세운 판 + 관 턱(구멍 축 Y)'에서 '선반 윗면 ㄴ 안내(구멍 축 X)'로 바뀌어
  고정 · 접촉 · 하중 자리가 달라졌다(설계 변경). 옛 표의 식 3개(볼트 줄 굽힘 · 턱 뿌리 굽힘 · 구멍 옆 살 당김)를 새 형상의 같은 종류 단면에 풀고,
  새로 생긴 얇은 자리(관 구멍 벽 2.0 · 2.5 · 지붕 4.5)의 국부 굽힘과 X(미끄럼 방향) 당김, 블록 선반의 새 탭 2개 단면을 더했다.
실행: python -X utf8 -B fea/cases/detail_REG_handcalc.py -> fea/results/detail_REG_handcalc.json"""
import json, math, sys
ROOT = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP'
sys.path.insert(0, 'C:/Users/hyeun/OneDrive/Documents/workspace/MechDesign_Engine/engine/tools')
import handcalc as hc
GEO = json.load(open(ROOT + '/fea/results/detail_REG_stepgeo.json', encoding='utf-8'))
SIG = json.load(open(ROOT + '/tools/out/signatures.json', encoding='utf-8'))
assert SIG['doc'].replace('\\', '/').endswith('FSAP_v2.33.3.sc') and SIG['doc_hash'] == '20671be21ddbfc52', (SIG['doc'], SIG['doc_hash'])
PARTS = SIG['parts']
RX19 = json.load(open(ROOT + '/fea/results/mech_RX-19_handcalc.json', encoding='utf-8'))
DP4 = json.load(open(ROOT + '/fea/results/detail_DP-4_handcalc.json', encoding='utf-8'))

SY_AL, E_AL = 195.0, 70000.0                          # A5052-H32(handcalc 표)
SY_PET, SY_PET_LAYER, E_PET = 60.0, 30.0, 5000.0      # PET-CF(handcalc 표) · 층간 0.5배(DP-3 · DP-4와 같은 가정)
g = 9.81
F_MIS = 50.0
F_RUN = 6.3 + 0.03 * g * 3                            # 표 그대로: 압력 펴짐 0.5 MPa x Ø4 + 관 몫 30 g x 3 g
NEED_RUN, NEED_MIS = 3.0, 2.0
TQ, K, D = 1.5, 0.2, 5.0                              # 조임 지시 1.5 N·m(가공 BOM, DP-4 지시 그대로)
PRE = TQ * 1000 / (K * D)
R = {'_doc': SIG['doc'].replace('\\', '/'), '_doc_hash': SIG['doc_hash'],
     '_assume': {'오조작 손 당김 N(D-38 전 임시)': F_MIS, '운전 N(표)': round(F_RUN, 2), '무게 배수': 3, 'A5052-H32 항복': SY_AL,
                 'PET-CF 항복 · 층간(0.5배 가정)': [SY_PET, SY_PET_LAYER], 'PET-CF 좌면 한계 MPa': 60, '조임 N·m · K': [TQ, K], '예압 N': PRE,
                 '출력 방향': '장착면(발 밑면 Z 250) 아래 — 층이 XY, 관 구멍 축 X는 층에 나란함'}}


def sf(s, sy): return round(sy / s, 2) if s > 0 else None


def judge(v, need):
    return '동작(영구 변형)' if v < 1.2 else ('미달' if v < need else ('기준 ±10 % 안(FEA 대기)' if v < 1.1 * need else '됨'))


def sig(key):
    hit = [v for k, v in PARTS.items() if k.endswith('/' + key) or k == key]
    assert len(hit) == 1, (key, len(hit)); return hit[0]


def cyl(part, axis, r):
    return [c for c in GEO[part]['new']['cyl'] if c['axis'] == axis and abs(c['r'] - r) < 1e-6]


def planes(part, axis):
    return sorted(v for a, v in GEO[part]['planes_new'] if a == axis)


# ================================================================== 1) 관 미끄럼 안내 P_M08_TUBE_BRKT_U6 (PET-CF, 다시 그림)
G = 'P_M08_TUBE_BRKT_U6'
bb = GEO[G]['new']['bbox']; s1 = sig(G)
assert s1['material'] == 'PET-CF' and all(abs(a - b_) < 1e-3 for a, b_ in zip(s1['bbox'], [x for p in bb for x in p])), s1
tube = cyl(G, 'X', 3.5); bolt = cyl(G, 'Z', 2.75); fil = cyl(G, 'X', 1.5)
assert len(tube) == 1 and len(bolt) == 2 and len(fil) == 1, (tube, bolt, fil)
tube, fil = tube[0], fil[0]
Lx = bb[0][1] - bb[0][0]                                 # 32
y0, y1 = bb[1]; z0, z1 = bb[2]                           # -6 · 38, 250 · 270
y_up = [v for v in planes(G, 'Y') if y0 < v < y1]; z_ft = [v for v in planes(G, 'Z') if z0 < v < z1]
assert y_up == [26.5] and z_ft == [258.0], (y_up, z_ft)
y_up, z_ft = y_up[0], z_ft[0]
t_f, t_u = z_ft - z0, y1 - y_up                          # 발 8, 세움 11.5
yt, zt, rt = tube['center'][0], tube['center'][1], tube['r']   # 32, 262, 3.5
yb = bolt[0]['center'][1]; xb = sorted(c['center'][0] for c in bolt)   # 20.5, [-218, -202]
assert all(abs(c['center'][1] - yb) < 1e-6 and c['from'] == z0 and c['to'] == z_ft for c in bolt)
w_neg, w_pos, roof, floor = (yt - rt) - y_up, y1 - (yt + rt), z1 - (zt + rt), (zt - rt) - z0      # 2.0 · 2.5 · 4.5 · 8.5
D_TUBE, D_HEAD, D_HOLE = 6.0, 8.5, 5.5
y_fil0 = fil['center'][0]                                # 구석 R이 발 윗면에 닿는 Y 25.0
m1 = {'형상(STEP · 서명 상자와 같음)': {'상자': bb, '길이 X': Lx, '발 Y · Z · t': [[y0, y_up], [z0, z_ft], t_f], '세움 Y · Z · t': [[y_up, y1], [z0, z1], t_u],
                               '관 구멍(축 X) 가운데 (Y, Z) · r · X': [[yt, zt], rt, [tube['from'], tube['to']]], '구멍 벽 -Y · +Y · 지붕 · 바닥(선반까지)': [w_neg, w_pos, roof, floor],
                               '볼트 구멍 Ø5.5(축 Z) X · Y': [xb, yb], '구석 R · 가운데 (Y, Z)': [fil['r'], fil['center']],
                               '볼트 구멍 살: X 끝 · 구멍 사이 · 발 -Y 끝': [xb[0] - 2.75 - bb[0][0], xb[1] - xb[0] - D_HOLE, yb - 2.75 - y0],
                               '머리 Ø8.5 끝 ~ 구석 R 시작 · 세움 면': [round(y_fil0 - (yb + D_HEAD / 2), 3), round(y_up - (yb + D_HEAD / 2), 3)]},
      '서명 부피 · 질량 · 재질': [s1['volume'], s1['mass'], s1['material']],
      '전(v2.33.2) 상자 · 서명 질량 g': [GEO[G]['old']['bbox'], 25.6]}
KT_FIL = 1.7                                             # 구석 R1.5(r/t 0.13~0.19) 어깨 굽힘 — 어림(Peterson 어깨 필릿 1.5~1.8의 위쪽)


def wall(F, t, be, coef):
    """관이 구멍 벽을 미는 국부 굽힘: 길이 = 구멍 지름 2r(벽은 원호라 가운데가 가장 얇다 — 가운데 두께를 전 길이에 씀, 보수), 가운데 하중."""
    M = coef * F * 2 * rt
    return M / (be * t ** 2 / 6.0)


def guide_case(F):
    out = {'F N': round(F, 2)}
    # (a) +Z 당김: 발, 볼트 줄 단면(구멍 2 뺌) — 옛 표의 '밑판 볼트 줄'과 같은 식. 층 안(60)
    Zb = (Lx - 2 * D_HOLE) * t_f ** 2 / 6.0
    s_foot = F * (yt - yb) / Zb
    # (b) +Z 당김: 발-세움 구석(R 시작 Y 25.0, 폭 32 x t8) x Kt
    s_corner = KT_FIL * F * (yt - y_fil0) / (Lx * t_f ** 2 / 6.0)
    # (c) ±Y 당김: 세움 뿌리(Z 258 단면 32 x 11.5), 팔 = 관 축 - 발 윗면. +Y일 때 구석 R 쪽이 당김 -> Kt. 층간(30)
    s_root = KT_FIL * F * (zt - z_ft) / (Lx * t_u ** 2 / 6.0)
    # (d) +Z 당김: 구멍 양옆 벽 당김(층간) — 옛 표의 '관 구멍 옆 살'과 같은 식(전 길이)
    s_lig = F / ((w_neg + w_pos) * Lx)
    # (e) 국부: 관이 구멍 어귀에서 벽을 민다. 유효 폭 = 관 지름 6 + 벽 두께(한쪽 45도 퍼짐), 양 끝 고정(위 · 아래가 두꺼운 살)
    loc = {}
    for nm, t, sy in (('-Y 벽 2.0(−Y 당김, 층간)', w_neg, SY_PET_LAYER), ('+Y 벽 2.5(+Y 당김, 층간)', w_pos, SY_PET_LAYER), ('지붕 4.5(+Z 당김, 층 안)', roof, SY_PET)):
        be = D_TUBE + t
        s = wall(F, t, be, 1 / 8.0)
        loc[nm] = {'유효 폭': be, 'MPa': round(s, 2), 'SF': sf(s, sy),
                   '보수 변형 — 폭 6(퍼짐 없음) SF': sf(wall(F, t, D_TUBE, 1 / 8.0), sy), '보수 변형 — 위 끝 핀(5/32) SF': sf(wall(F, t, be, 5 / 32.0), sy),
                   '보수 변형 — 둘 다 SF': sf(wall(F, t, D_TUBE, 5 / 32.0), sy), '고르게 닿음(폭 32) SF': sf(wall(F, t, Lx, 1 / 8.0), sy)}
    # +Z 당김: 지붕 끝 모멘트가 얇은 벽(2.0)에 넘어감 + 벽 당김(층간), 폭 = 6 + 지붕 4.5(한쪽 퍼짐)
    be_r = D_TUBE + roof
    s_fr = (F * 2 * rt / 8.0) / (be_r * w_neg ** 2 / 6.0) + (F / 2.0) / (be_r * w_neg)
    loc['+Z 당김: 지붕 끝 모멘트 + 당김이 -Y 벽 2.0에(층간)'] = {'유효 폭': be_r, 'MPa': round(s_fr, 2), 'SF': sf(s_fr, SY_PET_LAYER)}
    # (f) X(미끄럼 방향) 당김: 관이 걸렸을 때. 세움 X 방향 굽힘(11.5 x 32, 팔 4) · 층 사이 전단
    s_x = F * (zt - z_ft) / (t_u * Lx ** 2 / 6.0); tau_x = F / (t_u * Lx)
    out.update({'발 볼트 줄(+Z, 층 안) MPa': round(s_foot, 2), '발-세움 구석(+Z, Kt %.1f, 층 안) MPa' % KT_FIL: round(s_corner, 2),
                '세움 뿌리(±Y, Kt %.1f, 층간) MPa' % KT_FIL: round(s_root, 3), '구멍 옆 벽 당김(+Z, 전 길이, 층간) MPa': round(s_lig, 3),
                '세움 X 굽힘 · 층 사이 전단(X 당김) MPa': [round(s_x, 3), round(tau_x, 3)], '국부(구멍 벽)': loc})
    cand = [('발 볼트 줄', sf(s_foot, SY_PET)), ('발-세움 구석', sf(s_corner, SY_PET)), ('세움 뿌리', sf(s_root, SY_PET_LAYER)), ('구멍 옆 벽 당김', sf(s_lig, SY_PET_LAYER)),
            ('세움 X 굽힘', sf(s_x, SY_PET_LAYER)), ('층 사이 전단', sf(tau_x, SY_PET_LAYER * 0.577))] + [(k, v['SF']) for k, v in loc.items()]
    out['자리별 SF'] = dict(cand); gov = min(cand, key=lambda x: x[1]); out['지배'] = [gov[0], gov[1]]
    # 옛 표 식만(볼트 줄 · 뿌리 · 옆 살) — 층간 30으로 한데 본 값(DP-4와 같은 읽기)
    out['옛 표 식 3개만(층간 30으로 한데)'] = sf(max(s_foot, F * (zt - z_ft) / (Lx * t_u ** 2 / 6.0), s_lig), SY_PET_LAYER)
    # 볼트 당김(개당)
    T_heel = F * (yt - y0) / (yb - y0) / 2.0                           # +Z, 받침점 = 발 -Y 끝(Y -6)
    y_piv = yb - D_HEAD / 2.0                                          # +Z, 받침점 = 머리 -Y 끝(Y 16.25, 무른 발이 휜다고 본 보수)
    T_cons = F * (yt - y_piv) / (yb - y_piv) / 2.0
    T_py = F * (zt - z0) / (y1 - yb) / 2.0                             # +Y, 받침점 = 세움 +Y 끝(Y 38)
    T_ny = F * (zt - z0) / (yb - y0) / 2.0                             # -Y, 받침점 = 발 -Y 끝
    a, b = xb[0] - bb[0][0], xb[1] - bb[0][0]                          # X 당김, 받침점 = 발 X 끝: 8 · 24
    T_x = F * (zt - z0) * b / (a ** 2 + b ** 2)
    out['볼트 당김 N/개'] = {'+Z 받침점 발 끝(Y %g)' % y0: round(T_heel, 1), '+Z 받침점 머리 끝(Y %g, 보수)' % y_piv: round(T_cons, 1), '+Y': round(T_py, 1), '-Y': round(T_ny, 1), 'X(먼 볼트)': round(T_x, 1)}
    out['미끄럼(예압 마찰 μ 0.2, 볼트 2)'] = round(2 * PRE * 0.2 / F, 1)
    out['예압이 풀렸을 때 볼트 축이 구멍 벽을 누름 MPa'] = round(F / (2 * D * t_f), 2)
    out['관 축 처짐 mm(+Z, 발 외팔 %.1f)' % (yt - yb)] = round(F * (yt - yb) ** 3 / (3 * E_PET * (Lx - 2 * D_HOLE) * t_f ** 3 / 12.0), 4)
    return out


m1['오조작 50 N'] = guide_case(F_MIS); m1['운전'] = guide_case(F_RUN)
m1['판정'] = {'오조작(필요 2)': judge(m1['오조작 50 N']['지배'][1], NEED_MIS), '운전(필요 3)': judge(m1['운전']['지배'][1], NEED_RUN)}
worst_var = m1['오조작 50 N']['국부(구멍 벽)']['-Y 벽 2.0(−Y 당김, 층간)']
m1['국부 벽 가정 폭'] = {'판정 모델(양 끝 고정 · 폭 8)': worst_var['SF'], '폭 6': worst_var['보수 변형 — 폭 6(퍼짐 없음) SF'], '위 끝 핀': worst_var['보수 변형 — 위 끝 핀(5/32) SF'],
                    '둘 다(가장 불리)': worst_var['보수 변형 — 둘 다 SF'], '고르게(폭 32)': worst_var['고르게 닿음(폭 32) SF'],
                    'SF 2가 되는 손 당김 N(판정 모델)': round(F_MIS * worst_var['SF'] / NEED_MIS, 1)}
# 볼트 CB5-16_M08_PX :4 · :5 -> 블록 선반 M5 관통 탭
bz = [sig('U4_WHEEL_N/CB5-16_M08_PX (U4_WHEEL_N:1/CB5-16_M08_PX:%d)' % i)['bbox'] for i in (4, 5)]
le = z0 - bz[0][4]                                                     # 250 - 242 = 8.0
assert all(abs(z0 - b_[4] - 8.0) < 1e-6 and abs(b_[5] - 263.0) < 1e-6 for b_ in bz), bz
ab = math.pi / 4 * (D_HEAD ** 2 - D_HOLE ** 2)
Tm = m1['오조작 50 N']['볼트 당김 N/개']; Tr = m1['운전']['볼트 당김 N/개']
m1['볼트 CB5-16_M08_PX :4 · :5 -> 블록 선반 M5 관통 탭(A5052)'] = {
    '볼트 상자 Z': [bz[0][4], bz[0][5]], '물림 mm': le, '물림 / 1.5d': round(le / 7.5, 3),
    '오조작 handcalc(보수 받침점 %.1f N, sf_min 2)' % max(Tm.values()): hc.calc(5, le, max(Tm.values()), TQ, '12.9', 'A5052', D_HEAD, D_HOLE, sf_min=2.0),
    '운전 handcalc(%.1f N, sf_min 3)' % max(Tr.values()): hc.calc(5, le, max(Tr.values()), TQ, '12.9', 'A5052', D_HEAD, D_HOLE, sf_min=3.0),
    '좌면(PET-CF 한계 60 MPa, 머리 Ø8.5 / 구멍 Ø5.5)': {'넓이 mm2': round(ab, 1), '한도 N': round(60 * ab),
                                                 '좌면 SF': {'%.1f N·m' % tq: round(60 * ab / (tq * 1000 / (K * D)), 2) for tq in (4.5, 3.0, 2.0, 1.5)}},
    '조임 지시': '1.5 N·m + 나사 고정제, 와셔 없이(가공 BOM의 DP-4 지시 그대로 — 볼트 자리만 바뀜)'}
gov_mis = m1['오조작 50 N']['지배'][1]
m1['과사양'] = {'오조작 지배 SF / 필요': round(gov_mis / NEED_MIS, 2), '문턱': 3.0, '판정': '아님',
               'note': '발 t8은 굽힘으로는 남는다(볼트 줄 SF %s / 2). t5로 줄여도 볼트 줄 %s · CB5-16 그대로 물림 11.0(선반 t14 안)이지만 줄어드는 것은 약 %.1f g(출력) — 금액 차이 없음. 세움 · 벽은 관 구멍과 볼트 머리 자리가 정한다' % (
                   m1['오조작 50 N']['자리별 SF']['발 볼트 줄'], sf(F_MIS * (yt - yb) / ((Lx - 2 * D_HOLE) * 5.0 ** 2 / 6.0), SY_PET), (y_up - y0) * 3.0 * Lx * 1.35 / 1000.0)}
old3 = DP4['3_tube_brkt_u6']
m1['전(v2.31.2~v2.33.2, DP-4 값)'] = {'오조작 층간 SF': old3['오조작 50 N']['SF(층간 30)'], '운전 층간 SF': old3['운전']['SF(층간 30)'], '볼트 당김 N/개': max(old3['오조작 50 N']['볼트 당김 N/개 [-X, Z]'])}
# 새 국부 벽 식을 옛 형상에(차이 남김): 턱 X -356~-338, 구멍 Ø6.5 축 Y (X -347, Z 262) -> 벽 5.75, 길이 6.5
ob = GEO[G]['old']; oc = [c for c in ob['cyl'] if c['axis'] == 'Y' and abs(c['r'] - 3.25) < 1e-6][0]
t_old = oc['center'][0] - oc['r'] - ob['bbox'][0][0]                    # -347 - 3.25 - (-356) = 5.75
s_old = (F_MIS * 2 * oc['r'] / 8.0) / ((D_TUBE + t_old) * t_old ** 2 / 6.0)
m1['새 국부 식을 옛 형상에(벽 5.75)'] = {'벽 mm': round(t_old, 2), 'MPa': round(s_old, 2), 'SF(층간 30)': sf(s_old, SY_PET_LAYER)}
R['1_guide'] = m1

# ================================================================== 2) 블록 P_RX19_BLOCK_밀링 (A5052, 턱 걷음 + 선반 M5 관통 탭 2)
B = 'P_RX19_BLOCK_밀링'
s2 = sig(B)
gb = GEO[B]
assert s2['material'] == 'A5052' and abs(s2['volume'] - 925960.867) < 0.01, s2
# 바뀐 것이 턱 · 옛 탭 2 · 새 탭 2뿐인지(STEP 전 · 후 차이)
rem, add = gb['cyl_removed'], gb['cyl_added']
assert len(rem) == 2 and all(c[0] == 'X' and abs(c[1] - 2.1) < 1e-6 for c in rem), rem
assert len(add) == 2 and all(c[0] == 'Z' and abs(c[1] - 2.1) < 1e-6 and c[3] == 236.0 and c[4] == 250.0 for c in add), add
assert sorted(map(tuple, gb['planes_removed'])) == [('X', -320.5), ('X', -318.0), ('Y', -16.0), ('Y', 16.0), ('Z', 226.0)] and gb['planes_added'] == [], gb['planes_removed']
assert gb['new']['bbox'] == gb['old']['bbox']
px, py, pz = planes(B, 'X'), planes(B, 'Y'), planes(B, 'Z')
for v in (-268.5, -260.0, -264.0, -216.0, -240.0): assert v in px, v
for v in (-44.46, -34.48, 5.0, 29.0, 45.0): assert v in py, v
assert 236.0 in pz and 250.0 in pz
t_sh = 250.0 - 236.0; z_mid = 243.0
taps = sorted((c[2][0], c[2][1]) for c in add)                          # [(-218, 20.5), (-202, 20.5)]
D_MAJ = 5.0                                                             # 단면 손실은 나사 바깥지름으로(밑구멍 Ø4.2보다 보수)
# 이웃 구멍까지 살
near = []
for c in gb['new']['cyl']:
    if c['axis'] != 'Z' or (c['center'][0], c['center'][1]) in taps: continue
    if c['from'] <= 236.0 and c['to'] >= 250.0 or (c['from'] < 250.0 and c['to'] > 236.0):
        for tx, ty in taps:
            near.append((round(math.hypot(c['center'][0] - tx, c['center'][1] - ty) - c['r'] - D_MAJ / 2.0, 2), c['r'], c['center'], (tx, ty)))
near.sort()
# 하중(RX-19 표 그대로): 스톱 받침 기둥(X -268.5~-260 · Y 5~29) -Y 힘 @ Z 155, 실린더 다리(X -264~-216 · Y -44.46~-34.48) Y 힘 @ Z 180
L = RX19['loads']
M_post = {'운전': L['F_stop_run_N'] * (z_mid - 155.0), '오조작': L['F_stop_mis_N'] * (z_mid - 155.0)}
M_leg = {'운전': L['F_pull_run_N'] * (z_mid - 180.0), '오조작': L['F_pull_mis_N'] * (z_mid - 180.0), '들기': L['F_lift_N'] * (z_mid - 180.0)}
M = {'운전': M_post['운전'] + M_leg['운전'], '오조작': M_post['오조작'] + M_leg['오조작'], '들기(스톱 안 닿음)': M_leg['들기']}
d_h = D_MAJ / t_sh
KT_HOLE = 1.79 + 0.25 / (0.39 + d_h) + 0.81 / (1 + d_h ** 2) - 0.26 / (1 + d_h ** 3)     # 넓은 판 · 둥근 구멍 · 면 밖 굽힘(Pilkey)


def shelf(Mx, w):
    """선반(t14)을 Y 20.5(새 탭 줄)에서 자른 단면, 유효 폭 w. 구멍 2개가 모두 그 폭 안에 있다고 봄."""
    Zg = w * t_sh ** 2 / 6.0; Zn = (w - 2 * D_MAJ) * t_sh ** 2 / 6.0
    return {'폭': w, '구멍 없음 MPa · SF': [round(Mx / Zg, 1), sf(Mx / Zg, SY_AL)], '구멍 2 뺌 MPa · SF': [round(Mx / Zn, 1), sf(Mx / Zn, SY_AL)],
            '구멍 가장자리 탄성 최대(Kt %.2f x 구멍 없는 값) MPa · 항복 대비' % KT_HOLE: [round(KT_HOLE * Mx / Zg, 1), sf(KT_HOLE * Mx / Zg, SY_AL)]}


W_STRIP = 3 * t_sh                                                      # 보수 띠: 몸 모서리 X -240에서 +X로 3t = 42(X -240 ~ -198, 탭 2개가 모두 안)
W_FRONT = -135.0 - (-240.0)                                             # 넓게: 몸 앞 선반 전 폭 X -240 ~ -135
assert -240.0 + W_STRIP >= taps[1][0] + D_MAJ / 2.0
m2 = {'형상(STEP 전 · 후 차이)': {'없어진 원통(옛 M5 탭 2, 축 X)': rem, '새 원통(M5 관통 탭 2, 축 Z, 선반 Z 236~250)': add, '없어진 평면(턱 X -330~-318 · Y ±16 · Z 226~236)': gb['planes_removed'],
                             '상자': gb['new']['bbox'], '그 밖 원통 · 평면': '같음(원통 24 · 평면 %d)' % len(gb['planes_new'])},
      '서명 부피 · 질량': [s2['volume'], s2['mass']], '전 부피 · 질량(모델링부)': [929925.557, 2492.2],
      '새 탭 자리 (X, Y)': taps, '새 탭 ~ 이웃 Z 구멍 살(가장 가까운 3)': near[:3],
      '선반 t · d/t · Kt': [t_sh, round(d_h, 3), round(KT_HOLE, 2)],
      '선반 가운데면(Z 243) 둘레 모멘트 N·mm': {k: round(v) for k, v in M.items()},
      '하중 길': '기둥 뿌리(X -268.5~-260 · Y 5~29)와 다리 뿌리(X -264~-216 · Y -44.46~-34.48)에서 선반으로 들어가 몸(X -240~ · Y 45~, Z 250 위)으로 간다. '
               '기둥 뿌리 ~ 몸 모서리(-240, 45)는 X 20 · Y 16, 새 탭(X -218 · -202, Y 20.5)은 기둥에서 +X로 42 · 58 — 몸보다 멀다(곧은 길 밖)'}
for k in ('운전', '오조작', '들기(스톱 안 닿음)'):
    m2['보수 띠 3t = %g(모멘트 전부가 탭 줄을 지난다고 봄) — %s' % (W_STRIP, k)] = shelf(M[k], W_STRIP)
m2['넓게(몸 앞 선반 전 폭 %g) — 오조작' % W_FRONT] = shelf(M['오조작'], W_FRONT)
net_mis = m2['보수 띠 3t = %g(모멘트 전부가 탭 줄을 지난다고 봄) — 오조작' % W_STRIP]; net_run = m2['보수 띠 3t = %g(모멘트 전부가 탭 줄을 지난다고 봄) — 운전' % W_STRIP]
w_need = 2 * D_MAJ + M['오조작'] * NEED_MIS / SY_AL / (t_sh ** 2 / 6.0)
m2['SF 2가 되는 띠 폭 mm(구멍 2 뺀 단면, 오조작)'] = round(w_need, 1)
m2['판정(새 탭 단면, 보수 띠)'] = {'오조작(필요 2)': [net_mis['구멍 2 뺌 MPa · SF'][1], judge(net_mis['구멍 2 뺌 MPa · SF'][1], NEED_MIS)],
                           '운전(필요 3)': [net_run['구멍 2 뺌 MPa · SF'][1], judge(net_run['구멍 2 뺌 MPa · SF'][1], NEED_RUN)],
                           '탭 넣기 전 같은 모델': [net_mis['구멍 없음 MPa · SF'][1], net_run['구멍 없음 MPa · SF'][1]]}
# 그대로인 자리(형상 · 하중 같음) — 앞 수치로 다시 판정(E-17)
post, lug = RX19['block_stop_support'], RX19['block_lug']
m2['그대로인 자리 다시 판정(mech_RX-19 수치)'] = {
    '스톱 받침 기둥(8.5 x 24) 운전 · 오조작': [post['run']['post']['SF'], post['mis']['post']['SF'], judge(post['run']['post']['SF'], NEED_RUN), judge(post['mis']['post']['SF'], NEED_MIS)],
    '머리 보 운전 · 오조작': [post['run']['head']['SF'], post['mis']['head']['SF']],
    '러그 운전 · 오조작': [lug['run']['SF'], lug['mis']['SF'], judge(lug['run']['SF'], NEED_RUN), judge(lug['mis']['SF'], NEED_MIS)],
    '스톱 받침 처짐 운전 · 오조작 mm(뜸 0.5)': [post['run']['defl_total_Y'], post['mis']['defl_total_Y']],
    '메모': '기둥 오조작 1.71은 디테일링 점검 FEA-07 — detail_plan.md 144행 보류(기록): 기둥이 U4 블록의 헤드 쪽 외곽(RX-16이 다시 그릴 자리, C-55). 이번 묶음이 바꾼 자리가 아니다'}
m2['질량 변화 g'] = {'블록': round(s2['mass'] - 2492.2, 1), '안내': round(s1['mass'] - 25.6, 1), '합': round(s2['mass'] - 2492.2 + s1['mass'] - 25.6, 1),
                  '메모': 'U4 X 캐리지에 실린 묶음 약 12 kg의 0.14 % — 레일 블록 · 바퀴 접지 계산(mech_RX-06R · RX-13)은 그대로'}
R['2_block'] = m2

# ================================================================== 판정 줄
gm, gr = m1['오조작 50 N'], m1['운전']
hb = m1['볼트 CB5-16_M08_PX :4 · :5 -> 블록 선반 M5 관통 탭(A5052)']
hk = [k for k in hb if k.startswith('오조작 handcalc')][0]; hkr = [k for k in hb if k.startswith('운전 handcalc')][0]
J = []


def row(part, item, crit, val, need, extra=''):
    J.append({'부품': part, '항목': item, '기준': crit, '값': val, '판정': judge(val, need), '메모': extra})


for k, v in gm['자리별 SF'].items(): row(G, '오조작 50 N — ' + k, 'SF >= 2', v, NEED_MIS)
for k, v in gr['자리별 SF'].items(): row(G, '운전 %.2f N — ' % F_RUN + k, 'SF >= 3', v, NEED_RUN)
row(G, '볼트 나사 인장(오조작, 보수 받침점)', 'SF >= 2', hb[hk]['sf_operating']['나사 인장'], NEED_MIS)
row(B, '선반 암나사 전단(오조작)', 'SF >= 2', hb[hk]['sf_operating']['암나사 전단'], NEED_MIS)
row(G, '볼트 분리(예압 / 외력, 오조작)', 'SF >= 2', hb[hk]['sf_operating']['분리(예압/외력)'], NEED_MIS)
row(G, '볼트 분리(운전)', 'SF >= 3', hb[hkr]['sf_operating']['분리(예압/외력)'], NEED_RUN)
row(B, '조임 암나사 전단(1.5 N·m, 물림 8.0)', 'SF >= 1(조임)', hb[hk]['sf_tightening']['조임 암나사 전단'], 1.0)
row(G, 'PET-CF 좌면(1.5 N·m)', 'SF >= 1(M-01 조임 좌면)', hb['좌면(PET-CF 한계 60 MPa, 머리 Ø8.5 / 구멍 Ø5.5)']['좌면 SF']['1.5 N·m'], 1.0, '4.5 N·m면 %s — 조임 지시 유지' % hb['좌면(PET-CF 한계 60 MPa, 머리 Ø8.5 / 구멍 Ø5.5)']['좌면 SF']['4.5 N·m'])
row(G, '미끄럼(마찰, 오조작)', 'SF >= 2', gm['미끄럼(예압 마찰 μ 0.2, 볼트 2)'], NEED_MIS)
row(B, '선반 새 탭 단면(보수 띠 42, 구멍 2 뺌) 오조작', 'SF >= 2', net_mis['구멍 2 뺌 MPa · SF'][1], NEED_MIS)
row(B, '선반 새 탭 단면(보수 띠 42, 구멍 2 뺌) 운전', 'SF >= 3', net_run['구멍 2 뺌 MPa · SF'][1], NEED_RUN)
row(B, '그대로: 러그 운전', 'SF >= 3', lug['run']['SF'], NEED_RUN); row(B, '그대로: 러그 오조작', 'SF >= 2', lug['mis']['SF'], NEED_MIS)
row(B, '그대로: 스톱 받침 기둥 운전', 'SF >= 3', post['run']['post']['SF'], NEED_RUN)
row(B, '그대로: 스톱 받침 기둥 오조작', 'SF >= 2', post['mis']['post']['SF'], NEED_MIS, '기존 FEA-07 보류(C-55) — 이번에 바뀐 자리 아님')
R['_judge'] = J
kt_key = [k for k in net_mis if k.startswith('구멍 가장자리')][0]
R['_reference'] = {'선반 새 탭 가장자리 탄성 최대 ÷ 항복(판정에 쓰지 않음 — 연성 재질 · 한 번 걸리는 오조작은 구멍 뺀 단면으로 판정, RX-13 장공 단면과 같은 읽기)':
                   {'보수 띠 42 오조작': net_mis[kt_key], '보수 띠 42 운전': net_run[kt_key], '넓게 105 오조작': m2['넓게(몸 앞 선반 전 폭 %g) — 오조작' % W_FRONT][kt_key]},
                   '새 국부 벽 식을 옛 형상(턱 20 x 20, 구멍 Ø6.5 축 Y, 벽 5.75)에': m1['새 국부 식을 옛 형상에(벽 5.75)']}
R['_summary'] = {'판정 줄': len(J), '됨': sum(1 for j in J if j['판정'] == '됨'), '됨 아님': [(j['부품'], j['항목'], j['값'], j['판정']) for j in J if j['판정'] != '됨'],
                 'needs_fea(handcalc)': [hb[hk]['needs_fea'], hb[hkr]['needs_fea']]}
json.dump(R, open(ROOT + '/fea/results/detail_REG_handcalc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('1 안내 형상', {k: v for k, v in m1['형상(STEP · 서명 상자와 같음)'].items() if k != '상자'})
print('1 오조작 자리별 SF', gm['자리별 SF']); print('  지배', gm['지배'], '| 운전 지배', gr['지배'], '| 옛 표 식만', gm['옛 표 식 3개만(층간 30으로 한데)'])
print('  국부 벽 가정 폭', m1['국부 벽 가정 폭'])
print('  볼트 당김', gm['볼트 당김 N/개'], '| 미끄럼', gm['미끄럼(예압 마찰 μ 0.2, 볼트 2)'], '| 처짐', [v for k, v in gm.items() if k.startswith('관 축 처짐')])
print('  handcalc 오조작', hb[hk]['sf_operating'], hb[hk]['sf_tightening'], 'needs_fea', hb[hk]['needs_fea'], '| 좌면', hb['좌면(PET-CF 한계 60 MPa, 머리 Ø8.5 / 구멍 Ø5.5)']['좌면 SF'])
print('  과사양', m1['과사양'])
print('2 블록 모멘트', m2['선반 가운데면(Z 243) 둘레 모멘트 N·mm'], 'Kt', round(KT_HOLE, 2), '이웃 살', near[:2])
print('  보수 띠 오조작', net_mis); print('  보수 띠 운전', net_run); print('  넓게', m2['넓게(몸 앞 선반 전 폭 %g) — 오조작' % W_FRONT])
print('  SF 2 띠 폭', m2['SF 2가 되는 띠 폭 mm(구멍 2 뺀 단면, 오조작)'], '| 질량', m2['질량 변화 g'])
print('참고', R['_reference'])
print('판정', R['_summary'])
