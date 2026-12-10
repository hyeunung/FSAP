# PNEU-01 모델링 수정 1회차 — 문서 설명(description) 메타데이터 넣고 다른 이름 저장 (모델링부, 2026-12-11)

(이 파일 이름의 2026-12-10 옛 보고서(v2.35.1 회차)는 git 이력에 남아 있다.)

## 요약 (10줄)

1. 저장: `3D_Modeling/FSAP_v2.36.1.sc`(30,033,711 B, 문서 이름 `FSAP_v2.36.1`). 작업 전 문서 v2.36.0(30,033,672 B)은 덮어쓰지 않았다(E-05, WF-179).
2. 고친 것: 지난 검증 문제 하나 — "문서 description 메타데이터(저장 후 편집 금지로 미설정)". r4가 저장 뒤 편집하지 않으려고 넣지 못한 설명을 `document.metadata.set`으로 넣고 바로 `file.save_as`로 새 번호 저장.
3. 설명 값: `PNEU-01 mechanism fix1: v2.36.0 r4 tube clamps (15 PET-CF parts, 20 SHCS, 9 T-nuts) + description set; KM-560-7 split assumed` (헤드 분리 개조 가정 표시 포함, D-10 ⑧ 미확인). 저장본 zip의 `document.json`에서 metadata.description과 name `FSAP_v2.36.1`을 다시 읽어 확인했다.
4. 형상 · 부품 · 볼트 · 조인트 · 행정 · 연구 변화 0. 관 경로 그대로. r4(v2.36.0)의 결과(자유 구간 직선 기준 300 초과 0줄, 굽힘 R ≥ 15, 끊긴 관 0, 과제 범위 겹침은 나사 물림뿐)를 그대로 이어받는다 — 다시 재지 않았다(프로젝트 규칙 21: 형상 변경 0인 회차는 회귀 없음).
5. 열린 문서 상태: MCP 헤드리스 세션에 v2.36.0이 r4 저장 직후 그대로 열려 있었다(dirty false, redo 0). 같은 경로 open은 디스크를 다시 읽지 않으므로 열린 문서를 그대로 썼다(파일 열기 0). 저장 자세는 r4가 저장한 REST 그대로(자세 변경 없음), 조인트 · 스케치 표시 숨김 그대로.
6. `tools/config.json` · `tools/machine.json` doc → v2.36.1. 서명: `ledger.py sigpatch`(바뀜 0, 없어짐 0, 전체 3,889, doc v2.36.1 · doc_hash 갱신).
7. 다시 실행 기록: `tools/out/mech_PNEU-01/edit.json`(2단계), `edit_meta.json`(base v2.36.0 → result v2.36.1). r4 기록은 `fix1/edit_r4.json` · `fix1/edit_meta_r4.json`으로 보존.
8. 해석용 임시 STEP 없음(형상 변화 0). r4 임시 STEP은 `tools/out/mech_PNEU-01/stepout/v2360/` 그대로.
9. 못 한 것: 없음. 앱 버전은 MCP 응답에 나오지 않아 적지 못했다(r4와 같음).
10. 통로 MCP(헤드리스 — 앱 27878은 떠 있으나 MCP가 시작 때 앱이 없어 헤드리스 세션, r4와 같음. 사용자 화면에는 보이지 않는다). CAD 호출 4, 앱 막힘 · 재시작 0.

## 1. 순서

| # | 호출 | 결과 |
|---|---|---|
| 1 | `pending` | nothing is running |
| 2 | `inspect_design`(measure false) | name `FSAP_v2.36.0`, path v2.36.0, dirty false, redo 0, marker 5163 |
| 3 | batch: `document.metadata.set {key: description}` → `file.save_as {path: FSAP_v2.36.1.sc}` | 39.7 ms + 7,050 ms, bytes 30,033,711, name FSAP_v2.36.1 |
| 4 | 저장본 zip 읽기(파이썬) | metadata.description · name 확인 |

저장 뒤 편집 없음(rule 2 '원복 주의').

## 2. 바꾼 것

| 항목 | 전(v2.36.0) | 후(v2.36.1) |
|---|---|---|
| 문서 이름 | FSAP_v2.36.0 | FSAP_v2.36.1 |
| description | `PNEU-01 mechanism fix2: move T2 guide sheet ...`(v2.35.2 때 값이 남아 있었다) | `PNEU-01 mechanism fix1: v2.36.0 r4 tube clamps ... KM-560-7 split assumed` |
| 형상 · 재질 · 조인트 | — | 변화 0 |

만든 부품 0, 지운 부품 0, 볼트 변화 0.

## 3. 완료 판정 (r4 값 이어받음)

| 판정 | 값 | 근거 |
|---|---|---|
| 자유 구간 300 초과 관 | 0줄(직선 기준, 방법 A · B LIM 0.05) | mech_PNEU-01_model.md 요약 4 |
| 굽힘 R ≥ 15 | 지킴 | 같은 보고서 요약 5 |
| 끊긴 관 | 0 | 같은 보고서 요약 5 |
| 과제 범위 간섭 | 나사 물림뿐(REST 48바디 ↔ 이웃 235, 축 31자세) | 같은 보고서 요약 6 · 7 |

이번 회차 형상 변경 0이라 다시 재지 않았다(프로젝트 규칙 21 "형상 변경이 0인 라운드(문서만 고침, 같은 과제 재실행)는 회귀를 돌지 않는다").

## 워크플로우 메모

- 저장 뒤 편집 금지 규칙 때문에 description을 저장 전에 넣지 못하면 수정 회차 하나가 통째로 든다. 모델링부 순서에서 `document.metadata.set`을 `file.save_as` 직전 단계(같은 batch)로 고정하면 이 회차가 생기지 않는다.
