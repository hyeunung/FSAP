"""REG 0단계: 원복 기준점(checkpoint) · 대기 자세 · 대상 바디 측정 · 관 스케치 읽기 (읽기만)"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rg
from rg import C, ex, tool
print('checkpoint', json.dumps(ex('ckpt', 'edit.checkpoint')['data'], ensure_ascii=False)[:200])
r = ex('rest0', 'motion.play', study='REST', step=0)
print('rest', json.dumps(r['data'], ensure_ascii=False)[:300])
m = rg.meas(['P_M08_TUBE_BRKT_U6', 'TU0604_M08P_U6', 'TU0604_M08P_U6_L', 'P_M08_TUBE_CLAMP_L_5', 'P_M08_TUBE_CLAMP_L_6', 'P_RX19_BLOCK_밀링', 'P_M07_BEAM'])
for k, v in m.items(): print(k, v)
json.dump(m, open(rg.WD + '/meas0.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
s = ex('sk_u6', 'sketch.inspect', sketch='SK_TU0604_M08P_U6_RX06B')
print(json.dumps(s['data'], ensure_ascii=False)[:2500])
