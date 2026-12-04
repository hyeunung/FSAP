"""수정 1회차: 가공 BOM 을 새 번호로 복사해 바꾼 3행만 고친다(E-09 재질 불일치 0). mach_props.json 의 바뀐 품번도 세션 측정값으로.
구매 BOM · 설계검토서는 문서 담당 몫.
usage: python -X utf8 -B d0_bom.py 2.32.1"""
import csv, json, shutil, os, sys, f1
VER = sys.argv[1]
ROOT = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/'
SRC = ROOT + 'docs/bom/FSAP_v2.32.0_made.csv'
DST = ROOT + 'docs/bom/FSAP_v%s_made.csv' % VER
MP = ROOT + 'tools/out/mach_props.json'
CP, CA, B1 = 'P_M03_CAR_PLATE', 'P_M03_CHAIN_ARM', 'P_M08_TUBE_BRKT_ARM_1'
m = f1.meas([CP, CA, B1], 'm_bom')
json.dump(m, open('meas_bom.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
if not os.path.exists('mach_props_before_fix1.json'): shutil.copyfile(MP, 'mach_props_before_fix1.json')
mp = json.load(open(MP, encoding='utf-8'))
for pn in (CP, CA, B1):
    mp[pn] = dict(mats=[m[pn]['material']], mass_g=m[pn]['mass'], nb=1); print(pn, mp[pn])
json.dump(mp, open(MP, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
rows = list(csv.reader(open(SRC, encoding='utf-8-sig')))
H = rows[0]; I = {h: i for i, h in enumerate(H)}
T = 'DP-5 수정 1(v%s): ' % VER
n = 0
for r in rows[1:]:
    pn = r[I['품번']]
    if pn == CA:
        old = r[I['질량 g(1개)']]
        r[I['형상']] = 't5 Z자 X −1950~−1910 · Z 420~850 · Y 78~275(웨브 Y 78~83 · 발 Z 420~425 · 윗판 Z 845~850) + −X 변 탭 귀 2(굽힘, M5 관통 탭 ×4) · 굽힘 끝 릴리프 5 × 10 구석 R1.5 ×4'
        r[I['비고']] = (T + '두께 t3 → t5(폭 40 그대로) — 관 1줄 손 당김 50 N에서 웨브 밑동 SF 1.13 → 2.99(해석부 손계산, 필요 2). 웨브는 −Y 쪽으로 두꺼워짐(Y 80~83 → 78~83, 발 볼트 머리 자리 때문), 발 윗면 Z 423 → 425, 윗판 윗면 Z 848 → 850(체인 끝 브래킷 맞댐면 Z 845 · 발 밑면 Z 420 · 볼트 자리 그대로). '
                        '귀 1 X −1950~−1945 · Y 83~110 · Z 600~648(M5 탭 Y 94 → 100 — 구멍–굽힘 15.55 ≥ 2t + R 15, 구멍–판 끝 7.9 ≥ 7.5), 귀 2 Y 136~184 · Z 800~845(탭 Y 146/174 · Z 818 그대로 — 구멍–판 끝 7.9). 릴리프 3 × 6 → 5 × 10(너비 ≥ t, 깊이 ≥ R + t) 구석 R1.5. '
                        '귀 M5 탭 물림 3.0 → 5.0 — 조임 조건, M-01 예외 DP5-EX3. 발 볼트 · 체인 끝 볼트 CB5-12 → CB5-16. 판금 기능 변환(SH-10, 안쪽 R5)은 다음 디테일링 — 발 구멍–굽힘 · 구멍–판 끝은 그때 다시 본다. %s → %.1f g / ' % (old, m[CA]['mass'])) + r[I['비고']]
        r[I['질량 g(1개)']] = '%.1f' % m[CA]['mass']; n += 1
    elif pn == CP:
        old = r[I['질량 g(1개)']]
        r[I['형상']] = r[I['형상']].replace('윗면 M5 탭 2', '윗면 M5 탭 2(밑구멍 깊이 16)')
        r[I['비고']] = (T + '윗변 M5 탭 2자리(X −1940/−1920 · Y 88) 밑구멍 깊이 12 → 16 — 체인 팔 발이 t5가 되어 발 볼트를 CB5-16으로 바꿈(물림 11.0, 나사 깊이 13 이상으로 낼 것). %s → %.1f g / ' % (old, m[CP]['mass'])) + r[I['비고']]
        r[I['질량 g(1개)']] = '%.1f' % m[CP]['mass']; n += 1
    elif pn == B1:
        old = r[I['질량 g(1개)']]
        r[I['형상']] = 'bbox [-1990, -1950, 46, 106, 604, 644], 관 구멍 Ø6.5 ×2(Z축, X −1965 Y 68 · X −1979 Y 56), 볼트 구멍 Ø5.5 ×2(X축, Y 100 · Z 612/636), CB5-16 ×2'
        r[I['비고']] = (T + '체인 팔 귀 1의 탭 축이 Y 94 → 100으로 가(t5 기준 구멍–굽힘) 플랜지 Y 46~100 → 46~106, 볼트 구멍 Y 94 → 100. 판 · 관 구멍 그대로. %s → %.1f g / ' % (old, m[B1]['mass'])) + r[I['비고']]
        r[I['질량 g(1개)']] = '%.1f' % m[B1]['mass']; n += 1
csv.writer(open(DST, 'w', encoding='utf-8-sig', newline='')).writerows(rows)
print('rows', len(rows) - 1, 'changed', n, DST)
