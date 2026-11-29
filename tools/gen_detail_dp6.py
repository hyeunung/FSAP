"""디테일링 DP-6 생성기 — HMI · 라이트 커튼 받침 · 레벨러 · 플랩 (FSAP_v2.32.1 -> v2.33.0 -> v2.33.1, 2026-11-29, 엔진 v4.1.2)

통로: CLI 헤드리스 세션 하나(`solidcraft-cli mcp --headless --allow-any-path --in <v2.32.1 사본>`, tools/gen_detail_dp6/sworker.py, 포트 41087).
      작업 폴더 tools/out/detail/DP-6/m0. 단계 스크립트는 tools/gen_detail_dp6/, 보낸 명령은 m0/cmds_all.json(실행 순서 그대로, tag 별).

실행한 순서(모두 `python -X utf8 -B ../../../../gen_detail_dp6/<파일> <단계>` — 이력 끝에 새 피처, 앞쪽 피처는 고치지 않음):
 0. sworker.py 41087 <사본> <m0>      세션 열기(534 s)
 1. s0.py                              문서 확인 · edit.checkpoint · REST 0 · 컴포넌트/조인트 목록
 2. m1.py coldel                       옛 아래 받이 L 컴포넌트 삭제(뒤 다시 계산 95 s)
 3. m1.py col · col2                   [v2.33.0 에만] 받이 L 장공 한 품번 P_RX12C2_LBRK_COL_SM x2 · 볼트/너트 자리(Y 93 · 67) · 둘째 볼트 2 + 너트 2
 4. m1.py lc                           라이트 커튼 받침 2개 t4 -> t6 R6, 볼트 8개 머리 2 물러남
 5. m1.py hmi · hmi2                   HMI 판 t4 R4(구멍 4), 받침판 +X 30 · M5 탭 2, 플랜지 볼트/너트 4, T형 L 2 + 볼트 4 + 너트 2
 6. m1.py arm                          (되돌림 — 아래 8 에서 이름을 바꾸며 피처가 깨져 지우고 다시 만듦)
 7. m1.py lev                          레벨러 :13~:15 X +120
 8. m3.py hmibolt                      플랜지 볼트 CB5-12 -> CB5-16(컴포넌트 그대로, 실물 STEP 바디만 바꿈)
 9. m2.py gs · gs2                     바깥 귀판 · 사이 블록 · 바깥 고리 · 핀 늘임 · 맞춤 핀 구멍, STEP대기_CB5-45 x2 · STEP대기_MSTH5-45 x2, 옛 귀판 볼트 2 삭제
10. m2.py bump                         완충 패드 t5 -> t8, 받침 턱 밑면 Z -31 -> -28
11. m2.py stop · stop2                 윗 멈춤 블록 다시(M5 탭 · 조임 슬릿 · 가로 볼트 자리), 멈춤 볼트 CB6-20 -> CB5-20, 가로 볼트 CB5-20
12. (인라인) 팔 이름 HFS8-4080-570_M08_HMI -> HFS8-4080-567_M08_HMI(body.rename · component.rename — 이름 참조 다시 계산 385 s),
    timeline.delete DP6_HMI_ARM_END_M3 뒤 같은 피처를 새 이름 바디에 다시(solid.offset_face -3, 끝면 Y -460 -> -457)
13. diff.py new:<tag> · chk.py <tag> all · probe.py <tag>      넘기기 전 확인(정적 4묶음, J_U2_FLAP 0 · -22.5 · -45 · -67.5 · -90, 머리 위 프로브 26)
14. save.py <...>/FSAP_v2.33.0.sc      첫 저장(받이 L 장공 한 품번)
15. m4.py colS                         받이 L 을 둥근 구멍 거울 짝 P_RX12C2_LBRK_COL_U · _L 로 되돌림(장공 위 머리 좌면 40.9 % < 50 %, M-01)
16. save.py <...>/FSAP_v2.33.1.sc      마지막 저장 + 임시 STEP 17개(tools/out/detail/DP-6/stepout/)
17. patch.py v_meas_out.json --write   저장본 CLI 전수 측정과 세션 대조 -> 서명 · 체결 목록 고침(ledger.py sigpatch)
18. hc.py ../handcalc.json             손계산(E-22)

다시 만들 때: 3 을 건너뛰고 15 의 몸 만들기(m4.py lbody)와 col2 의 볼트 옮기기 · 둘째 볼트 사본만 하면 v2.33.1 과 같다. 6 은 건너뛰고 12 에서 한 번만 한다
(팔 이름을 먼저 바꾸고 끝면을 줄인다).

이 실행 앞에 같은 묶음의 첫 시도가 있었다(08:00~08:28, 저장 전에 끊김 — 명령 기록 m0/cmds_all_try1.json). 그 시도가 찾은 고침 3건
(받이 L 받이 다리 Y 55~120 · HMI 판 굽힘 안쪽 R4 와 팔 끝 겹침 193.7 mm3 · 플랜지 CB5-12 물림 5.9)을 단계 스크립트에 넣고 처음부터 다시 돌렸다.
"""
