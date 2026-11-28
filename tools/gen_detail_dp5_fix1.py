"""디테일링 DP-5 수정 1회차 생성기 — FSAP_v2.32.0 → v2.32.1 (2026-11-29, 엔진 v4.1.2)

같은 형상을 다시 만드는 순서다(프로젝트 규칙 3). 단계 스크립트는 tools/gen_detail_dp5_fix1/ (도우미 f1.py 가 gen_detail_dp5/fx.py 를 포트 · 폴더만 바꿔 쓴다).
새 occurrence id 는 실행 때 정해지므로 명령 기록(tools/out/detail/DP-5/m1/cmds_all.json)을 그대로 돌리지 않고 이 순서로 돈다.

준비: 헤드리스 세션 하나(앱에 다른 연결의 설계가 열려 있어 앱 MCP open 을 보내지 않음)
    cp 3D_Modeling/FSAP_v2.32.0.sc tools/out/detail/DP-5/m1/base_v2320.sc
    python -X utf8 -B gen_detail_dp5/sworker.py 41086 <base_v2320.sc> <m1>      # 열기 약 360 s

tools/gen_detail_dp5_fix1 에서:
1. a0_pre.py        문서 확인 · edit.checkpoint · motion.play REST 0 · 재 볼 것(대차판 탭 깊이 12, 체인 끝 브래킷 구멍 관통 10)
2. a1_sweep.py      늘어나는 살의 X 행정 쓸림 상자 5개 프로브 x 고정 쪽 바디(재고 지움) -> sweep.json
3. b1_edit.py arm   P_M03_CHAIN_ARM t3 -> t5: solid.remove -> 같은 이름으로 한 덩어리(웨브 Y 78~83 · 발 Z 420~425 · 윗판 Z 845~850 · 귀 1 Y 83~110 · 귀 2 Y 136~184 ·
                    릴리프 5 x 10 x4 + 구석 R1.5 · Ø5.5 x4 · M5 탭 Ø4.2 x4(귀 1 탭 Y 100)) · SUS304
4. b1_edit.py car   P_M03_CAR_PLATE 윗변 M5 탭 밑구멍 깊이 12 -> 16 (2자리)
5. b1_edit.py brkt  P_M08_TUBE_BRKT_ARM_1 다시: 플랜지 Y 46~106, 볼트 구멍 Y 100 · PET-CF
6. b3_bolts.py      CB5-16_M08_PX:6 · :7 +6 Y / purchased-step/CB5-16 을 CB5-16_M03_ARM_3 으로 넣음(발 볼트 1) /
                    CB5-12_M03_4 · _5 · _6 은 바디만 CB5-16 으로 바꿔 끼우고 좌면 +2 Z(이름 CB5-16_M03_ARM_4 · _5 · _6) / CB5-12_M03_3:1 지움 · 리지드 묶음
7. b2_lift.py       CB6-16_M03_LIFT 컴포넌트의 바디를 CB6-20 으로 바꿔 끼움(4 occurrence 그대로) -> CB6-20_M03_LIFT_TOP (결정로그 DP5-EX1)
   + material.assign SCM435 (새 볼트 바디 5)
8. c1_chk.py        12자세 inspect.clearance(바뀐 15 x 주변 237) -> chk.json / c2_probe.py 좌면 고리 8점 · 접근 프로브 12 -> probe.json
9. d0_bom.py 2.32.1 가공 BOM 새 번호(3행) · mach_props.json -> matcheck.py
10. d1_save.py <3D_Modeling/FSAP_v2.32.1.sc>  갇힌 빈 공간 · 문서 설명 · REST 0 · 조인트/스케치 표시 끔 · 전수 측정 · save · 임시 STEP 3
11. 저장 뒤      solidcraft-cli run v_meas.json --in FSAP_v2.32.1.sc --results -> e1_patch.py v_meas_out.json --write (ledger.py sigpatch)
"""
if __name__ == '__main__':
    print(__doc__)
