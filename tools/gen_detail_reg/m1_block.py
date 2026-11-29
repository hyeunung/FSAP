"""REG 모델 1: 블록 P_RX19_BLOCK_밀링(U4_XCAR) - 옛 U6 관 브래킷 받침(X -330~-318, Y +-16, Z 226~236)과 M5 탭 2(Y +-8, Z 236)를 걷고,
선반 윗면에 새 M5 관통 탭 2((-218, 20.5), (-202, 20.5), Z 236~250)를 낸다. 이력 끝에 덧붙인다(앞 피처는 안 고침).
피처는 블록의 컴포넌트 U4_XCAR 를 활성으로 두고 만든다 - 루트에서 만들면 J_U4_X 를 몰 때 피처가 월드 자리에 남아 블록을 안 따라간다(첫 시도 실측).
usage: python -X utf8 -B tools/gen_detail_reg/m1_block.py"""
import json, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rg
from rg import C
B = 'P_RX19_BLOCK_밀링'
V0 = 929925.557
TAPS = [(-218.0, 20.5), (-202.0, 20.5)]
dv_pad = -(12 * 32 * 10) + 2 * math.pi * 2.1 ** 2 * 9.5      # 받침을 빼고(탭 반쪽은 원래 빈 곳) 선반 쪽 탭 반쪽을 메움
dv_tap = -2 * math.pi * 2.1 ** 2 * 14
EXP = V0 + dv_pad + dv_tap
cmds = [
    C('component.activate', component='U4_XCAR'),
    C('solid.cylinder', radius=2.1, height=14, base=[-332, -8, 236], axis='X', operation='join', targets=[B], name='REG_BLK_TAPFILL_1'),
    C('solid.cylinder', radius=2.1, height=14, base=[-332, 8, 236], axis='X', operation='join', targets=[B], name='REG_BLK_TAPFILL_2'),
    C('solid.box', corner=[-333, -16, 226], length=15, width=32, height=10, operation='cut', targets=[B], name='REG_BLK_PAD_CUT'),
    C('solid.box', corner=[-333, -16, 236], length=3, width=32, height=3, operation='cut', targets=[B], name='REG_BLK_FACE_TRIM'),
    C('solid.cylinder', radius=2.1, height=16, base=[TAPS[0][0], TAPS[0][1], 235], axis='Z', operation='cut', targets=[B], name='REG_BLK_TAP_U6G_1'),
    C('solid.cylinder', radius=2.1, height=16, base=[TAPS[1][0], TAPS[1][1], 235], axis='Z', operation='cut', targets=[B], name='REG_BLK_TAP_U6G_2'),
    C('component.activate', component='root'),
]
if __name__ == '__main__':
    r = rg.run('m1_block', cmds)
    for x in r: print(json.dumps(x, ensure_ascii=False)[:200])
    m = rg.meas([B], 'meas_block')
    print(m[B], 'expected', round(EXP, 3), 'diff', round(m[B]['volume'] - EXP, 3))
    json.dump({'block': m[B], 'expected_volume': round(EXP, 3)}, open(rg.WD + '/m1_result.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
