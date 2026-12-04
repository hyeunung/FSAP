"""저장본 document.json에서 이름 조각이 들어간 피처를 찾아 짧게 보여 준다(큰 파일에서 timeline.dependents를 부르지 않기 위해).
usage: python -X utf8 -B doc.py <document.json> <이름 조각> [...]"""
import json, sys
d = json.load(open(sys.argv[1], encoding='utf-8'))
F = d['features']
def brief(f):
    t = f.get('type'); g = {}
    for k, v in f.items():
        if k in ('least_face_piece_order', 'suppressed', 'id', 'param_names', 'type', 'touching', 'convention'): continue
        g[k] = v
    if t == 'sketch':
        sk = f['sketch']; pts = sk.get('points', {})
        P = pts if isinstance(pts, list) else list(pts.values()) if isinstance(pts, dict) else []
        pl = f.get('plane', {})
        g = {'name': f['name'], 'plane': pl.get('plane', pl) if 'anchor' not in pl else 'anchored', 'pts': [p.get('pos') for p in P if p.get('id') != 'origin'][:40],
             'circles': [(c.get('center'), c.get('radius', c.get('r'))) for c in sk.get('curves', []) if c.get('type') == 'circle'][:20], 'ncurves': len(sk.get('curves', []))}
    return t, json.dumps(g, ensure_ascii=False)
for key in sys.argv[2:]:
    print('==', key)
    for i, f in enumerate(F):
        if f.get('type') == 'body_transfer': continue
        s = json.dumps(f, ensure_ascii=False)
        if key in s:
            t, b = brief(f)
            print(i, t, b[:520])
