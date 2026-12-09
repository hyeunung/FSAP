# PNEU-01 모델링 수정 2회차 — T2 안내판을 U4_XCAR에 묶음 (모델링부, 2026-12-10)

(이 파일 이름의 2026-11-10 옛 보고서(v2.8.8 회차)는 git 이력에 남아 있다.)

## 요약 (10줄)

1. 저장: `3D_Modeling/FSAP_v2.35.2.sc`(29,992,633 B, 문서 이름 `FSAP_v2.35.2`, 작업 전 v2.35.1). 먼저 `file.save_as`로 v2.35.2를 만들고 그 파일에서 고친 뒤 같은 경로로 `save`. `tools/config.json` · `tools/machine.json` doc = v2.35.2.
2. 고친 것: `P_RXDC03_T2_GUIDE_판금`(SUS304, 2,728.55 mm³, 21.64 g)을 root에서 `U4_XCAR`(id 97892)로 옮겼다(`component.move_bodies`, 이력 끝 `BodyTransfer678` id 102088). 형상 · 재질 · 자리 · BOM 그대로. 관 경로는 고치지 않았다(지시대로).
3. 확인: J_U4_X 0 · 23.75 · 47.5 · 71.25 · 95에서 판 bbox X가 −310.6~−276.5 → −405.6~−371.5로 조인트 값만큼 움직이고, 그 볼트 `CB5-12_RXDC03_T2_1`(X −300.25 → −395.25)과 늘 같은 거리(판 X 최소 − 볼트 X 최소 = −10.35)다.
4. 겹침: 다섯 자세 모두 판 ↔ U4 관 4줄(RX08_A_U4 · RX08_B_U4 · U4_A2_U4 · U4_B_U4) · 이웃 14바디 **겹침 0**(`inspect.clearance`, pairs_checked + pairs_pruned = 18, truncated false). 검도가 본 84.82 mm³ ×2(71.25 · 95)는 없어졌다.
5. U4_XCAR 바디 7 → 8. 안 묶인 부품 문제(E-11) 해소.
6. 조인트 · 행정 · 연구 · 유닛 변화 없음(changed_joints false). REST(`motion.play REST 0`)로 저장, 조인트 · 스케치 표시 끔.
7. 서명: `ledger.py sigpatch` 바뀜 1(키 `U4_XCAR/P_RXDC03_T2_GUIDE_판금`, 값 그대로), 전체 3,845, doc v2.35.2.
8. 못 한 것: PNEU01-E04(예외 기각, standing)가 요구한 고정 간격 > 300 관 9줄. 판정은 "고정 자리는 기구설계부가 자리표로 내고, 모델링부는 표대로만 그린다. 표에 없는 자리를 스스로 정하지 않는다"인데 이번 지시서에 자리표가 없다. 그래서 그리지 않았다(unfinished).
9. 해석용 임시 STEP 없음(형상 · 하중 경로 바뀐 부품 없음 — 소속만 바뀜).
10. 통로 MCP, 파일 열기 0(앱에 v2.35.1이 dirty false로 이미 열려 있었다), 앱 막힘 · 재시작 0.

## 1. 통로와 순서

- `pending`: nothing is running. `inspect_design`: 열린 문서 `FSAP_v2.35.1`, path `3D_Modeling/FSAP_v2.35.1.sc`, dirty false, marker 5023. 같은 경로 open은 디스크를 다시 읽지 않으므로 열린 문서를 그대로 썼다(디스크 v2.35.1과 같은 저장 직후 상태).
- 앱 버전: MCP 응답에 나오지 않아 적지 못했다(1회차와 같다). 저장본 형식 `solidcraft/81`.
- 순서
  1. `document.metadata.set` description "PNEU-01 mechanism fix2: move T2 guide sheet into U4_XCAR so it follows J_U4_X (KM-560-7 modification assumed)" → `file.save_as` v2.35.2(20.6 s, 29,992,961 B)
  2. config · machine doc 갱신
  3. `edit.checkpoint`(118)
  4. `component.move_bodies` dry-run(207 ms) → 실제(218 ms)
  5. J_U4_X 5점 확인 batch(21단계, 5.5 s) → REST
  6. REST · 조인트/스케치 숨김 → `save {path: v2.35.2}`(12.9 s, 29,992,633 B)
- 저장 확인: 저장본 zip의 `document.json` 끝에 `{"bodies":["P_RXDC03_T2_GUIDE_판금"],"component":97892,"type":"body_transfer","id":102088}`가 들어 있다. 저장 뒤 편집 없음.

## 2. 바꾼 것

| 부품 | 전(v2.35.1) | 후(v2.35.2) |
|---|---|---|
| `P_RXDC03_T2_GUIDE_판금` (SUS304 판금) | root 바디(DP-4 `DP4_T2_SHEET` sheet_convert가 root에 걸림). J_U4_X를 따라가지 않음 | `U4_XCAR:1` 바디. REST bbox X −310.6~−276.5 · Y 66~84 · Z 212~236, 부피 2,728.554 mm³, 질량 21.637 g 그대로 |

- 원인: DP-4가 판을 판금으로 바꿀 때 만든 피처가 root에 있어 바디가 root 소속으로 남았다. 볼트 · 블록은 U4_XCAR 안이라 같이 움직였고 판만 제자리에 남아, 움직인 U4 관과 겹쳤다.
- 지운 부품 · 새 부품 · 볼트 변화 0. BOM 변화 0.

## 3. 확인 (수치, E-16)

### 3-1. J_U4_X 따라가기 + 겹침 (`tools/out/mech_PNEU-01/fix2/sweep_u4x.json` → `sweep_u4x_summary.json`)

| J_U4_X | 판 X 범위 | 볼트 T2_1 X 범위 | 판 ↔ 18바디 겹침 | checked / pruned |
|---|---|---|---|---|
| 0 | −310.6 ~ −276.5 | −300.25 ~ −291.75 | 0 | 9 / 9 |
| 23.75 | −334.35 ~ −300.25 | −324.0 ~ −315.5 | 0 | 9 / 9 |
| 47.5 | −358.1 ~ −324.0 | −347.75 ~ −339.25 | 0 | 9 / 9 |
| 71.25 | −381.85 ~ −347.75 | −371.5 ~ −363.0 | 0 | 9 / 9 |
| 95 | −405.6 ~ −371.5 | −395.25 ~ −386.75 | 0 | 8 / 10 |

- Y 66~84 · Z 212~236은 다섯 자세 모두 그대로.
- against 18바디: U4 관 4줄(RX08_A_U4 · RX08_B_U4 · U4_A2_U4 · U4_B_U4), P_RX19_BLOCK_밀링, STEP대기_PTFE_TUBE_8x7_1·2, STEP대기_MR-J3ENCBL5M-A2-H, STEP대기_MR-PWS1CBL5M-A2-H, P_RXDC03_RISER_BRKT_밀링, CB5-12_RXDC03_T2_1·2, CB5-16_RXDC03_RISER_1·2, CB5-16_RXDCC1_RISER_3, TU0604_M08P_U6, P_RX08_STOP_BLOCK_밀링, STEP대기_NUT-M10_RX19.
- 범위: 판이 J_U4_X 전 행정에서 쓸고 가는 상자 X −407~−275 · Y 64~86 · Z 210~238 안의 바디(REST, `measure within`) 11개가 모두 위 목록에 들어 있다.
- 전 사이클 `motion.interference`는 돌리지 않았다(E-22 지시대로 관련 조인트 5점).

### 3-2. 그 밖

| 항목 | 결과 |
|---|---|
| 안 묶인 부품(E-11) | 이 판 해소(U4_XCAR 바디 8). 다른 root 바디는 이번 범위 밖 |
| 재질 불일치(E-09) | 0 — SUS304, 서명과 같다 |
| 갇힌 빈 공간(M-14) | 해당 없음(형상 그대로) |
| 바꾸지 않은 부품 | `move_bodies` 결과 bodies가 판 하나, features 102088 하나. REST에서 판 bbox · 부피가 시작과 같다 |
| 조인트 자기 점검 | J_U4_X 0~95 전 행정에서 판이 조인트 값만큼 −X로 움직이고, 볼트와의 상대 자리가 일정하다 |
| 볼트 | 바꾸거나 새로 만든 볼트 없음 |
| 스크린샷 | 찍지 않았다(소속만 바뀐 변경이라 외관 변화가 없다) |

## 4. 못 한 것 — 고정 간격 > 300 관 9줄 (PNEU01-E04)

- 대상(저장본 v2.35.1에서 잰 값, `tools/out/mech_PNEU-01/exc/spans_v2351.json`): TU0604_RX02_NOZ 1,328 · RX15_CUT 1,112 · RX15_FEED_B 992 · RX15_TUCK 885 · RX15_FEED_A 884 · M08P_U5_A1 606 · U5_A2 425 · RX08_B 동쪽 고리 420 · U6 370.
- 이유: 판정 ②의 원문은 "고정 자리는 기구설계부가 자리표(관 · 호 길이 자리 · 붙일 바디 · 고정품 종류와 치수 · 볼트)로 내고, 모델링부는 표대로만 그린다. 표에 없는 자리를 스스로 정하지 않는다"이다. standing-decisions.md(PNEU01-E04)에도 같은 판정이 적혀 있다. 이번 지시서(검도 문제 1건)에는 자리표가 없어서 그리지 않았다.
- 다음: 기구설계부가 9줄의 자리표를 내야 한다. 표에는 건너는 조인트 여부(여유 고리 기준), D-10 임시 형상 구간 구분을 넣는다. 그 표로 모델링 회차를 하나 더 돈다. 남은 회차가 없으면 판정 ⑩대로 '설계 미달(수정 상한)'로 다음 구동 라운드 과제(PNEU-01 고정)로 넘긴다. 디테일링으로는 넘기지 않는다.
- 요구서 5절 PNEU-01 행은 '해결'로 적지 않는다(판정 ⑨).

## 5. 기록 재실행 재료 (E-25)

- `tools/out/mech_PNEU-01/edit.json`(5명령: metadata · move_bodies · REST · 숨김 2), `edit_meta.json` {base v2.35.1, result v2.35.2}. 1회차 기록은 `fix1/edit_fix1.json` · `fix1/edit_meta_fix1.json`로 옮겨 두었다. 동시 과제가 아니라 재실행 확인은 돌리지 않았다.

## 워크플로우 메모

- sheet_convert 같은 변환 피처가 root에 있으면, 그것이 만든 바디가 유닛 컴포넌트 밖에 남는다. 그런데 서명(signatures.json)에는 이 판의 component가 `U4_XCAR`로 적혀 있었다(이름 경로로 추정한 값). 그래서 서명만으로는 안 묶인 부품을 못 잡았다. 안 묶인 부품 점검은 `component.properties`의 실제 소속으로 해야 한다.
