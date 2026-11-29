"""컴포넌트 목록(comps0.json 또는 인자 파일)에서 이름 조각으로 찾아 id · 부모 · 바디 · occurrence(자리)를 보여 준다.
usage: python -X utf8 -B ci.py <comps.json> <이름 조각> [...]"""
import json, sys
Cs = json.load(open(sys.argv[1], encoding='utf-8')); BYID = {c['id']: c for c in Cs}
for key in sys.argv[2:]:
    for c in Cs:
        if key in c['name']:
            par = BYID.get(c.get('parent'), {}).get('name', c.get('parent'))
            occ = [(o['id'], o['name'], [round(v, 2) for v in (o.get('transform') or [[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]])[3][:3]], 'R' if o.get('transform') and [list(map(lambda v: round(v, 3), r[:3])) for r in o['transform'][:3]] != [[1,0,0],[0,1,0],[0,0,1]] else '') for o in c.get('occurrences', [])]
            print(c['id'], c['name'], '| parent', par, '| bodies', c.get('bodies')[:6], len(c.get('bodies', [])), '| occ', len(occ), occ[:3], occ[-2:] if len(occ) > 3 else '')
