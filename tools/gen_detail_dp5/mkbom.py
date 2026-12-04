"""DP-5: 가공 BOM을 새 번호로 복사해 이 묶음이 바꾼 행만 고친다(E-09 재질 불일치 0). mach_props.json의 바뀐 품번도 세션 측정값으로 고친다.
구매 BOM · 설계검토서는 문서 담당 몫이라 만들지 않는다.
usage(작업 폴더 tools/out/detail/DP-5/m0): python -X utf8 -B ../../../../gen_detail_dp5/mkbom.py <새 버전 예: 2.32.0>"""
import csv, json, shutil, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fx
VER = sys.argv[1]
ROOT = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/'
SRC = ROOT + 'docs/bom/FSAP_v2.31.3_made.csv'
DST = ROOT + 'docs/bom/FSAP_v%s_made.csv' % VER
MP = ROOT + 'tools/out/mach_props.json'
GC, RB, CP, CA, SH, SP, B1, B2, CL = ('P_M03_GCOV_SM', 'P_M03_GCOV_RBRKT_SM', 'P_M03_CAR_PLATE', 'P_M03_CHAIN_ARM', 'P_M03_IDLER_SHAFT', 'P_M03_IDLER_SPACER',
                                      'P_M08_TUBE_BRKT_ARM_1', 'P_M08_TUBE_BRKT_ARM_2', 'P_M08_TUBE_CLAMP_CAR')
m = fx.meas([GC, RB, CP, CA, SH, SP, B1, B2, CL], 'm_bom')
json.dump(m, open('meas_bom.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
if not os.path.exists('mach_props_before_DP5.json'):
    shutil.copyfile(MP, 'mach_props_before_DP5.json')
mp = json.load(open(MP, encoding='utf-8'))
mp.pop('P_M03_IDLER_WASHER_I', None)
for pn in (GC, RB, CP, CA, SH, SP, B1, B2, CL):
    mp[pn] = dict(mats=[m[pn]['material']], mass_g=m[pn]['mass'], nb=1)
    print(pn, mp[pn])
json.dump(mp, open(MP, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
rows = list(csv.reader(open(SRC, encoding='utf-8-sig')))
H = rows[0]; I = {h: i for i, h in enumerate(H)}
out = [H]; n = 0
T = 'DP-5(v%s): ' % VER
def upd(r, note, **kw):
    global n
    for k, v in kw.items(): r[I[k]] = v
    r[I['질량 g(1개)']] = '%.1f' % m[r[I['품번']]]['mass']
    r[I['비고']] = T + note + ' / ' + r[I['비고']]
    n += 1
for r in rows[1:]:
    pn = r[I['품번']]
    if pn == 'P_M03_IDLER_WASHER_I':
        n += 1
        continue   # 없앰(축 턱으로 한 덩어리)
    if pn == GC:
        upd(r, '솔 창 립 높이 28 → 13 · 립 자리 Y 44~46 → 47.25~49.25(B1–B3 안 너비 15 → 18.25 ≥ 립 13), 창 Y 46~90 → 49.25~88.5, 앞벽 밑 끝 · 밑 날개 Z 290 → 286(앞 구멍 Ø5.5–B2 6.51), '
               '앞 구멍 Ø4.5 → Ø5.5 ×9(CB5-12), 클린칭 너트 구멍 Ø5.4 → Ø6.4 ×18(M5, 줄 Y 37.5 · 96 → 38.25 · 95.75). M-04 표: 구멍–굽힘 최소 6.06 ≥ 6 · 구멍–창 4.05 ≥ 4 · 굽힘 사이 18.77 ≥ 8 · 플랜지 최소 8.26 ≥ 8 · 전개 1859.0 × 328.6. '
               '절곡 순서 B5 · B6(끝 날개) → B3(립) → B2(밑 날개) → B1(앞벽) → B4(뒤 날개). 2994.4 → %.1f g' % m[GC]['mass'],
            **{'형상': 't2 R2, X −2180~−420 · Y 27~120 · Z 286~520, 윗판 솔 창 X −2015~−515 × Y 49.25~88.5, 립 X −2005~−525 높이 13, 앞벽(Ø5.5 ×9 Z 297) · 밑 날개 · 뒤 날개(보 앞면 CB5-12 ×7) · 끝 날개 ×2, 클린칭 너트 M5 자리 Ø6.4 ×18, 굽힘 6 · 오림 35'})
    elif pn == RB:
        upd(r, 't3 R3 → t2 R2(FEA-23 과사양 · SH-09): 다리 Z 247~250 → 248~250, 세운 판 Y 114~117 → 114~116, 윗 날개 Y 100~117 → 99~116 · Z 258~261 → 259~261(홀더 좌면 Z 261 그대로), 윗 구멍 Ø4.5 → Ø5.5(CB5-12). '
               'M-04 표: 굽힘 사이 9.52 ≥ 8 · 플랜지 15.26 ≥ 8 · 구멍–굽힘 6.51 ≥ 6 · 구멍–판 끝 3.25 ≥ 3 · 전개 1720 × 59.05. 손계산 손 100 N 아래 다리 볼트 줄 SF 2.88(≥ 2) · 세운 판 뿌리 10.67. 787.7 → %.1f g' % m[RB]['mass'],
            **{'형상': 't2 R2, X −2160~−440 · Y 99~150 · Z 248~261, 보 밑면 CB5-12 ×7(Ø5.5, Y 140) · 밑 솔 B4 홀더 CB5-12 ×9(Ø5.5, Y 105)'})
    elif pn == CP:
        upd(r, 'MGP 통과 Ø6.6 4자리(X −1937/−1903 · Z 197/241)의 +Y 면(Y 92)에 좌면 Ø11 깊이 1.5(U-11: 볼트 길이·물림을 맞추려면 머리를 내려야 함) — CB6-20 물림 7.75 → 9.24(구매품 M6 탭, 탭 11.46 안). 1827.4 → %.1f g' % m[CP]['mass'],
            **{'형상': r[I['형상']] + ' · MGP 볼트 좌면 Ø11 깊이 1.5 ×4(Y 92 면)'})
    elif pn == CA:
        upd(r, '관 브래킷 볼트 CB5-16_M08_PX 4개의 나사 짝이 없어(축 위에 팔 살 없음) −X 변에 탭 귀 2개를 굽혀 냄: 귀 1(웨브에서 +Y로, X −1950~−1947 · Y 83~102 · Z 600~648, M5 관통 탭 ×2 — Y 94 · Z 612/636), '
               '귀 2(윗판에서 −Z로, X −1950~−1947 · Y 138~182 · Z 800~845, M5 관통 탭 ×2 — Y 146/174 · Z 818). 굽힘 끝 릴리프 3 × 6 ×4. 판 직접 탭 t3 ≥ 피치 0.8 × 3(M-04). 굽힘 2 → 4(판금 기능 변환은 SH-10과 함께 — 안쪽 R3 기준 구멍–굽힘 9.29 ≥ 9로 자리 잡음). 596.3 → %.1f g' % m[CA]['mass'],
            **{'형상': 't3 Z자 X −1950~−1910 · Z 420~848 · Y 80~275 + −X 변 탭 귀 2(굽힘, M5 관통 탭 ×4)'})
    elif pn == SH:
        upd(r, '보 쪽 끝에 턱 Ø13(Y 115~118)을 한 덩어리로 — 안 접시 와셔 P_M03_IDLER_WASHER_I와 SFB5-12 삭제(보 쪽을 보는 나사 0, M-02). 축 Ø10 Y 90.5~115(웨브 앞면 Y 90보다 0.5 안 — 바깥 와셔가 웨브를 누르게), 가운데 어깨 Ø14는 사이 고리 P_M03_IDLER_SPACER로. '
               '앞 M5 탭 하나(밑구멍 깊이 12, CB5-12_M03_IDL 물림 8.5). 조립: 축을 보 쪽에서 베어링 · 사이 고리 · 웨브에 꿰고 앞에서 볼트 1개. 14.8 → %.1f g' % m[SH]['mass'],
            **{'형상': 'Ø10 Y 90.5~115 + 턱 Ø13 Y 115~118(한 덩어리) + 앞 M5 탭(밑구멍 Ø4.2 깊이 12)', '이름': '아이들러 축(턱 한 덩어리)'})
    elif pn in (B1, B2, CL):
        note = {B1: '재질 A5052 → PET-CF(MF-01, 출력). 체인 팔 탭 귀에 맞춰 볼트 구멍 Y 92 → 94(구멍–굽힘 M-04). 바깥 치수 · 관 구멍 그대로.',
                B2: '재질 A5052 → PET-CF(MF-01, 출력). 관 구멍 2개 Z 824 · 812 → 828 · 808(볼트 축 Z 818에서 10 — 머리 위 Ø8.5 × 30 프로브 겹침 0, 관까지 2.75). 바깥 치수 · 볼트 구멍 그대로.',
                CL: '재질 A5052 → PET-CF(MF-01, 출력). 형상 그대로.'}[pn]
        kw = {'재질': 'PET-CF', '만드는 법': '출력', '가공법': 'FDM(H2C) PET-CF · 볼트 구멍 Ø5.5 다듬기'}
        if pn == B1: kw['형상'] = 'bbox [-1990, -1950, 46, 100, 604, 644], 관 구멍 Ø6.5 ×2(Z축, X −1965 Y 68 · X −1979 Y 56), 볼트 구멍 Ø5.5 ×2(X축, Y 94 · Z 612/636), CB5-16 ×2'
        if pn == B2: kw['형상'] = 'bbox [-1990, -1950, 140, 180, 800, 836], 관 구멍 Ø6.5 ×2(Y축, X −1965 Z 828 · X −1979 Z 808), 볼트 구멍 Ø5.5 ×2(X축, Y 146/174 · Z 818), CB5-16 ×2'
        upd(r, note + ' %.1f g' % m[pn]['mass'], **kw)
    out.append(r)
    if pn == 'P_M03_IDLER_WASHER_O':
        nr = [''] * len(H)
        nr[I['품번']] = SP; nr[I['이름']] = '아이들러 축 사이 고리(웨브 ↔ 베어링 안쪽 고리)'; nr[I['컴포넌트']] = 'U5_WHEEL_F'; nr[I['모델 바디']] = SP + ' ×1'; nr[I['수량']] = '1'
        nr[I['재질']] = 'SUS304'; nr[I['만드는 법']] = '가공'; nr[I['가공법']] = '선반'; nr[I['형상']] = '바깥 Ø14 · 안 Ø10 · 길이 3(Y 94~97)'
        nr[I['질량 g(1개)']] = '%.1f' % m[SP]['mass']; nr[I['가격']] = '미확인'
        nr[I['비고']] = T + '새로. 옛 축의 어깨 Ø14(Y 94~97) 구실 — 축을 보 쪽에서 꿰게 되어 어깨를 고리로 뗌. 앞 볼트 1개가 바깥 와셔–웨브–사이 고리–베어링 안쪽 고리 2–축 턱을 한 줄로 조인다'
        out.append(nr); n += 1
w = csv.writer(open(DST, 'w', encoding='utf-8-sig', newline=''))
w.writerows(out)
print('rows', len(rows) - 1, '->', len(out) - 1, 'changed', n, DST)
