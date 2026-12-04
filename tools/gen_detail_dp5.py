"""디테일링 DP-5(U5 덮개 · 대차 · 아이들러) 생성기 — FSAP_v2.31.3 → v2.32.0 (2026-11-29, 엔진 v4.1.2)

같은 형상을 다시 만드는 순서다(프로젝트 규칙 3). 단계 스크립트는 tools/gen_detail_dp5/ 에 있다.
새 occurrence id는 실행 때 정해지므로 명령 기록(tools/out/detail/DP-5/m0/cmds_all.json)을 그대로 돌리지 않고 이 순서로 돈다.

준비: 헤드리스 세션 하나(앱에 다른 연결의 설계가 열려 있어 앱 MCP open 을 보내지 않음)
    cp 3D_Modeling/FSAP_v2.31.3.sc tools/out/detail/DP-5/m0/base_v2313.sc
    python -X utf8 -B gen_detail_dp5/sworker.py 41085 <base_v2313.sc> <m0>      # 열기 약 357 s, 로컬 TCP(q.py · fx.py)
    edit.checkpoint · motion.play REST 0

작업 폴더 tools/out/detail/DP-5/m0 에서:
1. g1.py roll     timeline.roll_to {feature: RX05_B4_TAP_P}  (덮개 · 받침 · 홀더 피처 바로 뒤로 마커를 내림)
2. g1.py cover    덮개 timeline.edit 8: 창(WIN) · 립(LIP) · 앞벽(FRONT) · 밑 날개(BOT) · 윗 구멍(TOP_H, 줄 간격) · 앞 구멍(FRONT_H) · 판금 인식(굽힘 자리)
3. g2.py win      창 폭 39.25 (Y 49.25~88.5)
4. g2.py rbrkt    받침 t3 R3 → t2 R2: 스케치 면 Z 248 · 규칙 A5052_t2_R2 · 세운 판 높이 13 · 윗 날개 가장자리 Y 116 · 윗 구멍 Ø5.5
5. g2.py holders  홀더 구멍: 윗 홀더 Ø5.3(줄 Y 38.25 · 95.75), B3 · B4 홀더 M5 밑구멍 Ø4.2
6. timeline.roll_to_end (약 90 s) → 클린칭 너트 피처 3개 timeline.edit(M5: 몸 Ø8.7 · 생크 Ø6.4 · 탭 Ø4.2, 자리 Y 38.25)
7. h1.py swap     CB4-12_RX05_B3 · _B4 → CB5-12, CB4-20_RX05_TOP → CB5-20 (컴포넌트 · occurrence 는 그대로, 실물 STEP 바디만 바꿔 끼움)
8. h1.py move     윗 볼트 · 너트 줄 자리, B4 볼트 · 받침 볼트 +1 Z, 너트 이름 STEP대기_NFPS-M5-1_RX05
9. i1.py car      대차판 좌면 Ø11 깊이 1.5 ×4 (이력 끝 cut), CB6-20_M03_CAR 4개 -1.5 Y
10. i1.py lift    CB6-16_M03_LIFT occurrence 2개 더함((-1959 · -1881, 46, local Z 126), U5_LIFT 와 리지드) · CB6-20_M03_LIFT:1 · :2 지움
11. i1.py arm     체인 팔 탭 귀 2 + 릴리프 4 + M5 관통 탭 4 (이력 끝)
12. i1.py brkt    관 브래킷 팔 2개 다시(solid.remove → 새 바디, PET-CF), 관 고정품 재질 PET-CF, CB5-16_M08_PX:6 · :7 +2 Y
13. i1.py idler   옛 축 · 안 와셔 solid.remove, SFB5-12_M03_IDL occurrence 지움, 새 축(Ø10 + 턱 Ø13 + 앞 탭) · 사이 고리
14. t1.py         관 TU0604_M08P_U5C_1 · _2 다시(solid.remove → 3D 스케치 → solid.pipe): 브래킷 팔 2 구멍 Z 828 · 808, Y 176~197.5 R30 S 굽힘
15. 검사          m04.py(전개 M-04 표) · chk.py(9자세 틈 · 겹침) · probe.py(좌면 고리 8점 · 접근 프로브) · stepinfo voids · handcalc.json
16. mkbom.py 2.32.0  가공 BOM 새 번호 · mach_props.json
17. save.py <3D_Modeling/FSAP_v2.32.0.sc>  문서 설명 · REST 0 · 조인트/스케치 표시 끔 · 전수 측정 · save · 임시 STEP 8
18. 저장 뒤      solidcraft-cli run v_meas.json --in FSAP_v2.32.0.sc --results → patch.py --write (ledger.py sigpatch: 서명 · 체결 목록)
"""
if __name__ == '__main__':
    print(__doc__)
