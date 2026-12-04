"""DP-6 넘기기 전 손계산(E-22 — 해석부 detail_fea.md FEA-01~06 과 같은 하중 · 같은 모델, 형상 값은 v2.33.1 측정). 결과 handcalc.json
usage: python -X utf8 -B hc.py <출력 json>"""
import json, math, sys
SUS, A5052, SCM, S45C = 205.0, 195.0, 785.0, 345.0     # 항복 MPa (handcalc.py 재질 표, SCM435 는 mech_RX-DC-02_fea 의 785)
TAU = 0.577
R = []


def row(part, case, model, value, sf, need, note=''):
    R.append(dict(part=part, case=case, model=model, value=value, sf=round(sf, 2) if sf is not None else None, need=need, ok=(sf is None or sf >= need), note=note))


# 1. HMI 판 (SUS304 t4, 폭 214, 굽힘 구석 Kt 1.3 — FEA-01 모델: t2 값 0.81 / 2.69 가 같은 식에서 나온다)
b, t, L, Kt = 214.0, 4.0, 1442.0 - 1161.0, 1.3
for F, need, nm in ((100.0, 2, '손 100 N 먼 끝(오조작)'), (30.0, 3, '누름 30 N 먼 끝(운전)')):
    s = Kt * 6 * F * L / (b * t * t)
    row('P_M08_HMI_PLATE_SM', nm + ' — 판 굽힘 구석', 'σ = Kt·6·F·L/(b·t²), L 281 · b 214 · t 4 · Kt 1.3', '%.1f MPa' % s, SUS / s, need, 't2 일 때 0.81 / 2.69 (FEA-01)')
# 플랜지 볼트 줄: FEA-01 의 t2 값(0.49 / 1.63)을 두께 제곱 비례 x 볼트 두 줄(해석부 '두 줄 4개로 늘리면 3.9')
row('P_M08_HMI_PLATE_SM', '손 100 N — 플랜지 볼트 줄(FEA-01 모델)', 't2 값 0.49 x (4/2)² x 두 줄 2', '-', 0.49 * 4 * 2, 2, '해석부 값 3.9')
row('P_M08_HMI_PLATE_SM', '누름 30 N — 플랜지 볼트 줄(FEA-01 모델)', 't2 값 1.63 x (4/2)² x 두 줄 2', '-', 1.63 * 4 * 2, 3)
# 보수 확인: 떼는 방향(당김)에서 첫 줄(Y -446)이 굽힘 안쪽 끝(Y -457)에서 11 mm — 45° 퍼짐 폭 40 + 2·11 = 62 가 모멘트 전부를 받는다고 보면
M = 100.0 * L
for be, nm in ((62.0, '45° 퍼짐 폭 62(첫 줄이 전부)'), (214.0, '플랜지 전체 폭 214')):
    s = 6 * M / (be * t * t)
    row('P_M08_HMI_PLATE_SM', '손 100 N 당김 — 플랜지 첫 볼트 줄, ' + nm, 'σ = 6·M/(b_eff·t²), M 28,100', '%.1f MPa' % s, SUS / s, 2, '두 값 사이가 실제 — 해석부가 판 모델로 확인할 자리')
# 2. 팔 뿌리: 무게 모멘트를 Z 방향 형상 받침(옆 홈 T너트 2 · Y 50 ↔ H1/H2 다리 Y 65~110 가운데 87.5)으로
g = 9.81
masses = [('패널(임시 2.0 kg)', 2.0, 110 + 463.0), ('판 2.301', 2.301, 110 + 457.2), ('팔 1.707', 1.707, 110 + 173.5)]
M1 = sum(m * g * a for _, m, a in masses); V1 = sum(m * g for _, m, a in masses)
lever = 87.5 - 50.0
for nm, Mroot, V, need in (('3 g', 3 * M1, 3 * V1, 2), ('1 g + 손 100 N(먼 끝 Y -465)', M1 + 100 * 575.0, V1 + 100, 2)):
    MB = Mroot - V * (110 - 87.5)
    RA = MB / lever; per = RA / 2
    shear = TAU * 1100 * 14.2          # CB5 12.9 나사부 전단
    bear = 145.0 * 5.0 * 6.0            # 볼트 Ø5 x 브래킷 t6 는 SUS — 약한 쪽은 형재 홈 벽(A6063-T5 145 MPa 가정) x 너트 닿는 길이 6 로 어림
    sb = 6 * per * (60 - 12) / (6 * 30.0 ** 2)     # T형 L 긴 다리(폭 30 · t6) 면 안 굽힘, 굽힘 끝(12)에서 볼트(60)까지
    row('팔 뿌리 P_M07_LBRKT_PX_PZ x2 + HNTT8-5', nm + ' — 옆 홈 T너트 1개가 받는 홈 수직 힘', 'R = (M_root − V·22.5)/37.5 ÷ 2', '%.0f N' % per, shear / per, need, '볼트 전단 %.0f N 기준. 홈 턱 허용 하중은 카탈로그 확인(D-54)' % shear)
    row('팔 뿌리 P_M07_LBRKT_PX_PZ x2 + HNTT8-5', nm + ' — T형 L 긴 다리 면 안 굽힘', 'σ = 6·R·48/(6·30²)', '%.1f MPa' % sb, SUS / sb, need, '미끄럼은 마찰이 아니라 홈 벽(형상)이 받는다')
# 3. 라이트 커튼 받침 t4 -> t6 (FEA-03 값의 두께 제곱 비례, R6 로 팔이 조금 늘어 해석부 값 3.38 과 차이)
for nm, v in (('SM_2 X 기댐 손 100 N', 1.38), ('SM_1 X 기댐', 1.96), ('−Y 당김', 2.01)):
    row('P_M08_LC_BRKT_FR_SM_1 · _2', nm, 't4 값 %.2f x (6/4)²' % v, '-', v * 2.25, 2, '해석부 예상 3.38 · 4.80 · 5.15')
# 4. R2 받이 L t4 -> t6
row('P_RX12C2_LBRK_COL_U', '손 −Y 100 N 세운 다리', 't4 값 1.67 x (6/4)²', '-', 1.67 * 2.25, 2)
row('P_RX12C2_LBRK_COL_L', '손 −Y 100 N', 't4 값 3.02 x (6/4)²', '-', 3.02 * 2.25, 2)
Mz = 100.0 * 140.0; Fb = Mz / 26.0
row('P_RX12C2_LBRK_COL_U · _L', '옆 손 100 N 돌림(받이 끝, 팔 140) — 볼트 2개(간격 26) 짝힘, 받침 하나가 다 받는다고 봄', 'F = 14,000/26', '%.0f N/볼트' % Fb, TAU * 1100 * 14.2 / Fb, 2,
    '둥근 구멍 Ø5.5 + 받이 홈(Y 방향) T너트 — 홈 수직(X) 힘이라 형상 받침. 구멍 지압 %.1f MPa' % (Fb / 30.0))
# 5. 가스 스프링 핀 P (SCM435 Ø8) — 양쪽 받침(귀판 가운데 Y -1227 · -1257, 간격 30), 눈 가운데 Y -1242
Z8 = math.pi * 8 ** 3 / 32
for nm, F, need in (('운전 1,573 N', 1573.0, 3), ('오조작 2,034 N', 2034.0, 2)):
    s = F * 30 / 4 / Z8
    row('P_RX12C1_GS_PIN_P', nm + ' — 굽힘(가운데 한 점 하중, 단순 받침)', 'σ = F·L/4 ÷ (πd³/32), L 30', '%.1f MPa' % s, SCM / s, need, '외팔 15 일 때 1.67 / 1.29')
    tau = F / (2 * math.pi * 16)
    row('P_RX12C1_GS_PIN_P', nm + ' — 두 면 전단', 'τ = F/(2A)', '%.1f MPa' % tau, TAU * SCM / tau, need)
    tp = F / (2 * math.pi * 2.5 ** 2)
    row('STEP대기_MSTH5-45_DP6 x2', nm + ' — 안 귀판 ↔ 팔 블록 면에서 맞춤 핀 전단(마찰 · 볼트 빼고 핀만)', 'τ = F/(2·π·2.5²)', '%.1f MPa' % tp, TAU * S45C / tp, need, '핀 재질 S45C 임시(형번 확인 전)')
    br = F / 2 / (8 * 6.0)
    row('P_RX12C1_GS_LUG · _LUG_O', nm + ' — 핀 구멍 지압(귀판 하나 F/2)', 'p = F/2 ÷ (8·6)', '%.1f MPa' % br, SUS / br, need)
    Mo = F / 2 * 33 + F / 2 * 3
    row('STEP대기_CB5-45_DP6 x2', nm + ' — 겹친 묶음이 팔 블록 면에서 벌어지는 모멘트 ↔ 예압', 'M = F/2·33 + F/2·3 ↔ 2·4,500 N x 15', '%.0f N·mm' % Mo, 2 * 4500 * 15.0 / Mo, need, '4.5 N·m 조임 예압 4.5 kN/볼트, 볼트 줄에서 블록 끝까지 15')
# 6. 완충 패드 Ø10 A70: t5 운전 204 N 0.31 · 오조작 307 N 0.47 (선형 강성, mech_RX-12-C1_fea1) -> t8
E = 204.0 / (math.pi * 25 * 0.31)
for nm, F5, lim in (('운전', 204.0, 0.25), ('오조작', 307.0, 0.40)):
    F8 = F5 * math.sqrt(5.0 / 8.0)          # 부딪는 속도가 같으면 힘은 √강성에 비례(강성 5/8)
    e8 = F8 / (E * math.pi * 25)
    R.append(dict(part='P_RX12C1_BUMP_PAD_A · B', case=nm + ' — t8 변형률(부딪는 에너지 같음)', model='ε = F/(E·A), F = F5·√(5/8)', value='%.3f (힘 %.0f N)' % (e8, F8), sf=round(lim / e8, 2), need=1.0, ok=e8 <= lim,
                  note='한도 %.2f. 지시서의 두께 비례 값은 %.2f' % (lim, F5 / (E * math.pi * 25) * 5 / 8)))
# 7. 윗 멈춤 볼트 M6 -> M5
row('CB5-20_RX12C1_UPSTOP', '멈춤 하중 — 나사(M6 물림 9.25 일 때 16.2)', '16.2 x (14.2/20.1)', '-', 16.2 * 14.2 / 20.1, 2, '물림 8.12(탭 깊이 12). 블록 미끄럼 2.01 은 그대로(블록 볼트 안 바뀜)')
json.dump(R, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
for r in R:
    print('%-5s %5s / %s | %s | %s | %s' % ('OK' if r['ok'] else 'LOW', r['sf'], r['need'], r['part'][:34], r['case'][:60], r['value']))
