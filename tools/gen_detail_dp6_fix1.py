"""디테일링 DP-6 수정 1회차 생성기 — HMI 판 t5 · 팔 562 + 마감캡 · 팔 뿌리 한 장 L · 완충 패드 네모 · 맞춤 핀 재질 (FSAP_v2.33.1 -> v2.33.2, 2026-11-29, 엔진 v4.1.2)

통로: CLI 헤드리스 세션 하나(`solidcraft-cli mcp --headless --allow-any-path --in <v2.33.1 사본>`, tools/gen_detail_dp6/sworker.py, 포트 41088).
      작업 폴더 tools/out/detail/DP-6/m1. 단계 스크립트는 tools/gen_detail_dp6_fix1/, 보낸 명령은 m1/cmds_all.json(실행 순서 그대로, tag 별).
      도우미 f1.py 가 gen_detail_dp6/fx.py · q.py 를 포트 · 작업 폴더만 바꿔 다시 쓴다.

실행한 순서(모두 `python -X utf8 -B tools/gen_detail_dp6_fix1/<파일> <단계>` — 이력 끝의 DP6 피처만 지우고 다시 그림, 앞쪽 피처는 고치지 않음):
 0. gen_detail_dp6/sworker.py 41088 <사본> <m1>   세션 열기(544.8 s)
 1. m.py s0        문서 확인 · edit.checkpoint · REST 0 · 컴포넌트/조인트 목록
 2. m.py ren       팔 끝 피처 DP6_HMI_ARM_END_M3 지움 -> 팔 이름 HFS8-4080-567_M08_HMI -> HFS8-4080-562_M08_HMI (이름 참조 다시 계산 383 s — 이름을 먼저 바꾼다)
 3. m.py arm       팔 -Y 끝면 -8 (Y -460 -> -452, 길이 562) = 판 굽힘 안쪽 R5 끝(Y -455) + 3.0 (PM 판정 DP6-EX1 ④)
 4. m.py plate     HMI 판 옛 피처 7개 지움 -> t5 R5(새 판금 규칙 SUS304_t5), 플랜지 70, 구멍 Y -429 · -409 x Z 420 · 460
                   (새 판금 규칙을 만드는 단계가 이력 전체를 다시 계산해 697 s 걸렸다 — 다음에는 규칙 만들기를 따로 먼저 보낸다)
 5. m.py fbolt     플랜지 볼트 4 · T너트 4 자리(-446 -> -429, -416 -> -409, 머리 1 물러남)
 6. m.py root      T형 L 2개(P_M07_LBRKT_PX_PZ :10 · :11) 뺌, 받침판 탭 2 지우고 다시, 높이 80 한 장 L P_M08_HMI_LBRK_RT_SM
 7. m.py root2     받침판 쪽 볼트 2 옮김, 팔 쪽 둘째 줄(Y 84) 볼트 2 + T너트 2
 8. m.py cap       팔 -Y 끝 HFC8-4080-B 1개(판 Y -455 ~ -452, 받이 형재 -Y 끝 캡 HFC8-4080-B_M04_S:10 과 같은 자세)
 9. m.py pad       완충 패드 Ø10 t8 -> 10 x 16 t8 네모(옛 바디 solid.remove 뒤 같은 이름으로)
10. m.py pin SUJ2  맞춤 핀 Ø5 x2 재질 S45C -> SUJ2(새 재질, 밀도 7.83)
11. chk1.py new:meas1 all · probe1.py probe/flat/void   넘기기 전 확인 -> 짧은 다리 구멍 Z 410 · 470 이 판 끝에서 7.25(< 1.5t = 9)
12. m.py root3     짧은 다리 구멍 · 받침판 탭 · 볼트 Z 410 · 470 -> 412 · 468
13. chk1.py new:meas2 static · probe1.py probe meas2 · flat · void + stepinfo.py voids    다시 확인(정적 2묶음, J_U2_FLAP -22.5 · -45 · -67.5 · -90 은 11 에서, 프로브 10)
14. hc1.py m1/changed_now.json ../handcalc_fix1.json SUJ2 505   손계산(E-22 — 해석부 케이스 식 그대로)
15. save1.py <...>/FSAP_v2.33.2.sc   저장(한 번) + 임시 STEP 5개(tools/out/detail/DP-6/stepout/)
16. solidcraft-cli run v_meas.json --in FSAP_v2.33.2.sc --results > m1/v_meas_out.json   저장 확인(전수 측정)
17. patch1.py v_meas_out.json --write   세션 마지막 측정과 대조 -> 서명 · 체결 목록 고침(ledger.py sigpatch)
"""
