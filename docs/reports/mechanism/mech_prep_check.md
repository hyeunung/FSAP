# 준비 점검 2026-12-09 (RX-20, 개조 가정 진행)
- 준비됨(ready=true). 기계 정의 tools/machine.json: 유닛 27 · 조인트 247 · 동작 연구 15(REST 포함) · 상태 61 · path_parts 6. 작업 대상 모형 큰 매트·작은 매트 등 WP 유닛 있음.
- 주의: machine.json의 doc는 FSAP_v2.31.3.sc, config.json doc는 FSAP_v2.33.3.sc(37 MB, 존재). 모델링부가 machine.json doc를 v2.33.3 기준으로 맞출 것.
- gmsh: 이 컴퓨터 파이썬 import gmsh 불가(ModuleNotFoundError). feaPy venv(~/.mechdesign/stepvenv)는 있음. 구상 지시는 gmsh 없음 기준.
- CAD는 열지 않음(설정 쪽만 점검, 저장 없음).
- 개조 가정(D-10 ⑧ 미확인) 표시는 모델링부가 보고서·모델 이름에 남긴다.

## 재점검 2026-12-09 (한도 해제 뒤 재실행)
- ready=true 유지. config.json doc v2.33.3(37 MB) 존재, machine.json 조인트 247·유닛 27·연구 15·상태 61. 상태 3개(SETUP_D1_195·FLOAT_10_2·정비 북 교체)는 연구 없이 조인트 값만 쓰는 상태라 정상.
- machine.json doc 필드는 아직 v2.31.3 — 모델링부가 맞출 것. gmsh: import 불가(feaPy venv만). CAD 열지 않음.
