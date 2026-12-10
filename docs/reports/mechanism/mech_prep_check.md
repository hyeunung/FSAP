# 준비 점검 2026-12-11 (읽기만, CAD 열지 않음)
요약: ready=true. 기계 정의 tools/machine.json 있음(유닛 27, 연구 15, 상태 61, 작업 대상 단계 5, path_parts 6). 저장본 3D_Modeling/FSAP_v2.35.2.sc(29.99 MB)가 config.json doc와 machine.json doc에 일치. 작업 대상 모형 WP_L·S·G·V·W·P 있음, 떨어지는 조각 없음(machine.json workpiece_stages.fragments). gmsh: 이 파이썬에서 import 안 됨(ModuleNotFoundError). feaPy 환경(~/.mechdesign/stepvenv)은 측정·대조 전용.
- 동작 연구: REST(대기, 상태 0단계) + CYCLE_* 등 15개. 사이클 단계는 상태 61개에 대응.
- 파일을 열어 joint.list의 floating 여부는 확인하지 않음(이 점검은 설정 쪽만, 준비 점검은 열기 없음).
- 보류(C-55): RX-16·RX-13-C1, 실치수 대기 D-10.
