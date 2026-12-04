"""수정 1회차 볼트 검사(안내서 '볼트 검사'): 좌면 고리 8점(광선) + 머리 위 접근 프로브(머리 지름 x max(30, 길이 + 5), 재고 지움)
검사 몸통은 gen_detail_dp5/probe.py 의 것을 그대로 쓴다(검도와 같은 도구, E-22). 볼트 표만 이 회차 것.
usage: python -X utf8 -B c2_probe.py  -> probe.json"""
import json, math, re, os, f1
from f1 import fx, ex, C
ALL = json.load(open('names_now.json', encoding='utf-8'))
# (이름, 좌면 중심, 넣는 방향(머리 -> 끝), 머리 지름, 머리 높이, 볼트 길이, 좌면 부품)
B = [('CB5-16_M03_ARM_3:1', [-1940, 88, 425], [0, 0, -1], 8.5, 5, 16, 'P_M03_CHAIN_ARM'),
     ('CB5-16_M03_ARM_4:1', [-1920, 88, 425], [0, 0, -1], 8.5, 5, 16, 'P_M03_CHAIN_ARM'),
     ('CB5-16_M03_ARM_5:1', [-1940, 215, 850], [0, 0, -1], 8.5, 5, 16, 'P_M03_CHAIN_ARM'),
     ('CB5-16_M03_ARM_6:1', [-1940, 258, 850], [0, 0, -1], 8.5, 5, 16, 'P_M03_CHAIN_ARM'),
     ('CB5-16_M08_PX:6', [-1956, 100, 612], [1, 0, 0], 8.5, 5, 16, 'P_M08_TUBE_BRKT_ARM_1'),
     ('CB5-16_M08_PX:7', [-1956, 100, 636], [1, 0, 0], 8.5, 5, 16, 'P_M08_TUBE_BRKT_ARM_1'),
     ('CB5-16_M08_PX:8', [-1956, 146, 818], [1, 0, 0], 8.5, 5, 16, 'P_M08_TUBE_BRKT_ARM_2'),
     ('CB5-16_M08_PX:9', [-1956, 174, 818], [1, 0, 0], 8.5, 5, 16, 'P_M08_TUBE_BRKT_ARM_2'),
     ('CB6-20_M03_LIFT_TOP:1', [-1959, 72, 156], [0, 0, 1], 10, 6, 20, 'P_M03_LIFT_TOP'),
     ('CB6-20_M03_LIFT_TOP:2', [-1881, 72, 156], [0, 0, 1], 10, 6, 20, 'P_M03_LIFT_TOP'),
     ('CB6-20_M03_LIFT_TOP:3', [-1959, 46, 156], [0, 0, 1], 10, 6, 20, 'P_M03_LIFT_TOP'),
     ('CB6-20_M03_LIFT_TOP:4', [-1881, 46, 156], [0, 0, 1], 10, 6, 20, 'P_M03_LIFT_TOP')]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gen_detail_dp5', 'probe.py'), encoding='utf-8').read()
body = src[src.index('def perp(d):'):]
body = body.replace("('CB5-20', 'CB5-12', 'CB6-20', 'CB6-16', 'CB5-16')", "('CB5-20', 'CB5-12', 'CB6-20', 'CB6-16', 'CB5-16')").replace("'DP5_' + ", "'DP5F1_' + ")
exec(compile(body, 'probe_body', 'exec'))
