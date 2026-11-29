"""DP-6 수정 1회차 도우미: gen_detail_dp6/fx.py 를 그대로 쓰되 세션 포트 41088 · 작업 폴더 tools/out/detail/DP-6/m1 로 돌린다.
usage: 다른 단계 스크립트가 `import f1` 한 뒤 f1.fx 를 쓴다. 한 줄 요청: python -X utf8 -B f1.py <name> '<json req>' [n]"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'gen_detail_dp6'))
import fx, q
fx.PORT = 41088
fx.WD = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/tools/out/detail/DP-6/m1'
os.makedirs(fx.WD, exist_ok=True)
os.chdir(fx.WD)
C = fx.C


def call(name, req, timeout=470):
    req = dict(req)
    req['save'] = '%s/r_%s.json' % (fx.WD, name)
    q.ask(req, timeout, fx.PORT)
    return q.unwrap(req['save'])


def run(tag, cmds, verbose=False, rollback=True, rec=True, die=True, timeout=470):
    u = call(tag, {'commands': cmds, 'rollback': rollback, 'verbose': verbose}, timeout)
    d = u.get('data')
    if u.get('isError') or isinstance(d, str) or not d or not d.get('ok'):
        print('FAIL', tag, (json.dumps(d, ensure_ascii=False) if not isinstance(d, str) else d)[:3000])
        if die:
            sys.exit(2)
        return None
    if rec:
        p = '%s/cmds_all.json' % fx.WD
        old = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else []
        old.append({'tag': tag, 'commands': cmds})
        json.dump(old, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('ok', tag, len(cmds), 'cmds', '%.1f s' % u['s'])
    return d['results']


def props(ids):
    u = call('props', {'commands': [C('occurrence.properties', occurrence=i) for i in ids], 'rollback': False, 'verbose': True})
    return [dict(name=x['name'], bbox=[round(v, 3) for v in x['total']['bbox']['min'] + x['total']['bbox']['max']], bodies=[(b['name'], round(b['volume_mm3'], 3), b.get('material')) for b in x['bodies']]) for x in u['data']['results']]


if __name__ == '__main__':
    name = sys.argv[1]; a = sys.argv[2]
    req = json.load(open(a, encoding='utf-8')) if os.path.exists(a) else json.loads(a)
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 3000
    print(json.dumps(call(name, req), ensure_ascii=False)[:n])
