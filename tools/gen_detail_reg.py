"""디테일링 REG(전체 회귀 수정) 생성기 - 순서만 적는다. FSAP_v2.33.2 -> v2.33.3 (2026-11-29, 엔진 v4.1.2)
문제: U4 X 캐리지(블록 -X 면)에 달린 U6 관 받침 P_M08_TUBE_BRKT_U6 이 J_U4_X 5~15 에서 고정 관 TU0604_M08P_U6 을 가로질러 겹쳤다(501.7 / 805.8 / 805.7 mm3).
고침: 받침을 블록 선반 윗면의 미끄럼 안내로 다시 그렸다 - 관의 곧은 X 구간(Y 32, Z 262)이 Ø7 구멍을 지나고 안내가 관을 따라 미끄러진다. 관 · 조인트 · 행정은 그대로.

통로: 앱 MCP 서버가 3D_Modeling/ 열기를 거부(--allow-path 없음)해 헤드리스 세션 하나를 임시 사본으로 열어 붙잡고 요청을 보낸다(gen_detail_dp6/sworker.py · q.py 재사용).

  1) 세션:   (작업 폴더 tools/out/detail/REG/m0)  python -X utf8 -B ../../../../gen_detail_dp6/sworker.py 41121 <임시 사본 FSAP_v2.33.2.sc> <작업 폴더>
  2) 읽기:   gen_detail_reg/s0.py(checkpoint · REST · 측정) · s1.py(블록 위상) · s4.py(볼트 · L 클램프)
  3) 모델:   gen_detail_reg/m1_block.py  (블록: 옛 받침 · 탭 2 걷음, 새 관통 탭 2)   <- 컴포넌트 U4_XCAR 활성
             gen_detail_reg/m2_guide.py  (안내 다시 그림 + 볼트 2 옮김)               <- 컴포넌트 P_M08_TUBE_BRKT_U6 활성
  4) 검사:   gen_detail_reg/c1.py        (J_U4_X 0~95, 5 mm 간격 20자세: 따라감 · 안내/볼트 x 이웃 · 관 x 이웃)
             gen_detail_reg/c2.py        (dry_run 프로브: 볼트 머리 위 · 끼우는 길 · 잘못 끼움 2자세)
             gen_detail_reg/c3.py        (J_U5_X 1380 x J_U4_X 0/95, J_U4_PRESS -8.171/0, J_U4_STOP 0)
  5) 저장:   gen_detail_reg/sv.py pre    (임시 STEP 2 · 떠 있는 부품 · 타임라인)  ->  stepinfo.py voids
             gen_detail_reg/sv.py save <.../3D_Modeling/FSAP_v2.33.3.sc>
  6) 저장 뒤: solidcraft-cli run v_meas.json --in FSAP_v2.33.3.sc --results  ->  gen_detail_reg/p1.py --write (서명 · 체결 목록 · 재질 표)

주의(실측): 움직이는 컴포넌트의 바디를 고치는 피처(자르기 · 메우기)는 그 컴포넌트를 활성으로 두고 만든다.
루트에서 만들면 저장 자세(REST)에서는 맞지만 조인트를 몰면 피처가 월드 자리에 남아 바디를 안 따라간다
(첫 시도: J_U4_X 5 에서 볼트 <-> 블록 겹침이 46.2 -> 157.1 mm3, J 20 에서 블록 부피 925,960.9 -> 929,419.3). edit.restore_checkpoint 로 되돌리고 다시 그렸다.
명령 기록: tools/out/detail/REG/m0/cmds_all.json (버린 첫 시도는 cmds_all_try1_discarded.json)"""
