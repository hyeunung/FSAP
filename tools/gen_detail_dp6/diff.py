"""세션 전수 측정(r_<tag>.json) <-> 서명 표: 바뀐 · 새 · 없어진 바디 이름을 낸다(changed_now.json).
usage(작업 폴더 m0): python -X utf8 -B ../../../../gen_detail_dp6/diff.py <tag: 새로 재려면 'new:<tag>'>"""
import json, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fx, q
tag = sys.argv[1]
if tag.startswith('new:'):
    tag = tag[4:]; t = time.time(); fx.tool(tag, 'measure'); print('measure all %.1f s' % (time.time() - t))
M = {b['name']: b for b in q.unwrap(fx.WD + '/r_%s.json' % tag)['data']['bodies']}
S = json.load(open('C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/tools/out/signatures.json', encoding='utf-8'))['parts']
SN = {v['name']: v for v in S.values()}
bb6 = lambda b: [round(b['bbox']['min'][0], 3), round(b['bbox']['max'][0], 3), round(b['bbox']['min'][1], 3), round(b['bbox']['max'][1], 3), round(b['bbox']['min'][2], 3), round(b['bbox']['max'][2], 3)]
new = sorted(set(M) - set(SN)); gone = sorted(set(SN) - set(M)); chg = []
for n, b in M.items():
    v = SN.get(n)
    if not v: continue
    db = max(abs(a - c) for a, c in zip(v['bbox'], bb6(b))); dv = abs((v.get('volume') or 0) - b['volume_mm3'])
    if db > 0.05 or dv > max(1e-4 * abs(v.get('volume') or 0), 0.01) or v.get('material') != b.get('material'):
        if n.startswith('TU0') and dv <= 0.01: continue
        chg.append(n)
out = dict(new={n: dict(bbox=bb6(M[n]), volume=round(M[n]['volume_mm3'], 3), material=M[n].get('material'), closed=M[n].get('closed')) for n in new}, gone=gone,
           changed={n: dict(old=SN[n]['bbox'], bbox=bb6(M[n]), old_volume=SN[n]['volume'], volume=round(M[n]['volume_mm3'], 3), material=M[n].get('material'), closed=M[n].get('closed')) for n in sorted(chg)})
json.dump(out, open(fx.WD + '/changed_now.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('bodies', len(M), 'sig', len(SN), 'new', len(new), 'gone', len(gone), 'changed', len(chg), 'open', [n for n, b in M.items() if not b.get('closed')][:5])
for n in new: print(' +', n[:78], out['new'][n]['bbox'], out['new'][n]['volume'], out['new'][n]['material'])
for n in gone: print(' -', n[:78])
for n in sorted(chg): print(' ~', n[:70], out['changed'][n]['old'], '->', out['changed'][n]['bbox'], out['changed'][n]['old_volume'], '->', out['changed'][n]['volume'])
