"""chk.json 요약: 겹침 쌍(부피)과 가까운 쌍(< 인자 mm)"""
import json, sys
lim = float(sys.argv[2]) if len(sys.argv) > 2 else 0.31
O = json.load(open(sys.argv[1], encoding='utf-8'))
sh = lambda n: n.split(' (')[0] + (':' + n.rsplit(':', 1)[1].rstrip(')') if ':' in n else '')
for k, v in O.items():
    if len(sys.argv) > 3 and sys.argv[3] not in k: continue
    if 'error' in v: print(k, 'ERROR', v['error']); continue
    print('==', k, 'measured', v['measured'], 'trunc', v['truncated'], 'unchecked', len(v['unchecked']))
    for a, b, vol in v['overlaps']: print('   OV %9.3f  %s | %s' % (vol, sh(a), sh(b)))
    for d, a, b in v['near']:
        if 1e-6 < d < lim: print('   near %.3f  %s | %s' % (d, sh(a), sh(b)))
    print('   touching(0):', len([1 for d, a, b in v['near'] if d <= 1e-6]))
