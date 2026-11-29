"""DP-6 0단계: 문서 확인 · 원복(checkpoint) · 대기 자세 · 컴포넌트 목록 · 조인트 목록
usage(작업 폴더 tools/out/detail/DP-6/m0): python -X utf8 -B ../../../../gen_detail_dp6/s0.py"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fx, q
_o = json.load(open(fx.WD + '/r_doc_open.json', encoding='utf-8')); d = json.loads(_o['result']['content'][0]['text'])
tl = d.get('timeline') or []
fe = tl.get('features') if isinstance(tl, dict) else tl
print('doc', {k: d.get(k) for k in ('name', 'dirty', 'marker', 'path')}, 'features', len(fe), 'errors', sum(1 for f in fe if f.get('error')), 'warnings', sum(1 for f in fe if f.get('warning')),
      'suppressed', [f['name'] for f in fe if f.get('suppressed')], 'bodies', len(d.get('bodies', [])))
r = fx.run('ckpt', [fx.C('edit.checkpoint'), fx.C('motion.play', study='REST', step=0)], verbose=True, rec=False)
print('checkpoint', json.dumps(r[0])[:200], 'rest', json.dumps(r[1])[:200])
Cs = fx.comps('comps0')
json.dump(Cs, open(fx.WD + '/comps0.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('components', len(Cs))
j = fx.ex('joints0', 'joint.list')['data']
print('joint.list keys', list(j.keys()) if isinstance(j, dict) else type(j))
if isinstance(j, dict):
    print('floating', j.get('floating'))
    for x in j.get('joints', []):
        if 'FLAP' in json.dumps(x, ensure_ascii=False) and x.get('type') not in ('rigid', 'rigid_group'):
            print(json.dumps(x, ensure_ascii=False)[:400])
