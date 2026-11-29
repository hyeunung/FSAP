"""디테일링 REG(전체 회귀 수정) 도우미 - 헤드리스 세션 41121(작업 폴더 tools/out/detail/REG/m0).
gen_detail_dp6/q.py(소켓 요청)와 sworker.py(세션)를 그대로 쓴다. 결과는 r_<tag>.json, 보낸 편집 명령은 cmds_all.json 에 모은다.
usage: 단계 스크립트가 `import rg` 한 뒤 rg.run / rg.ex / rg.tool 을 쓴다. 한 줄 요청: python -X utf8 -B rg.py <name> '<json req>' [n]"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'gen_detail_dp6'))
import q
PORT = 41121
WD = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/tools/out/detail/REG/m0'
os.makedirs(WD, exist_ok=True)
os.chdir(WD)


def C(command, **params):
    return {'command': command, 'params': params}


def call(name, req, timeout=470):
    req = dict(req)
    req['save'] = '%s/r_%s.json' % (WD, name)
    q.ask(req, timeout, PORT)
    return q.unwrap(req['save'])


def tool(name, tool_, timeout=470, **arguments):
    return call(name, {'tool': tool_, 'arguments': arguments}, timeout)


def ex(name, command, timeout=470, **params):
    return call(name, {'tool': 'execute', 'arguments': {'command': command, 'params': params, 'verbose': False}}, timeout)


def run(tag, cmds, verbose=False, rollback=True, rec=True, die=True, timeout=470):
    u = call(tag, {'commands': cmds, 'rollback': rollback, 'verbose': verbose}, timeout)
    d = u.get('data')
    if u.get('isError') or isinstance(d, str) or not d or not d.get('ok'):
        print('FAIL', tag, (json.dumps(d, ensure_ascii=False) if not isinstance(d, str) else d)[:3000])
        if die:
            sys.exit(2)
        return None
    if rec:
        p = '%s/cmds_all.json' % WD
        old = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else []
        old.append({'tag': tag, 'commands': cmds})
        json.dump(old, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('ok', tag, len(cmds), 'cmds', '%.1f s' % u['s'])
    return d['results']


def meas(names, tag='meas'):
    out = {}
    for n in names:
        u = call(tag, {'tool': 'measure', 'arguments': {'body': n}})
        d = u['data']
        if not isinstance(d, dict):
            out[n] = str(d)[:200]
            continue
        b = [x for x in d['bodies'] if x['name'] == n]
        b = b[0] if b else d['bodies'][0]
        out[n] = dict(name=b['name'], volume=round(b['volume_mm3'], 3), bbox=[round(v, 3) for v in b['bbox']['min'] + b['bbox']['max']], material=b.get('material'), mass=round(b.get('mass_g', 0), 3),
                      faces=b.get('faces'), closed=b.get('closed'), com=[round(v, 3) for v in b.get('center_of_mass', [])])
    return out


if __name__ == '__main__':
    name = sys.argv[1]; a = sys.argv[2]
    req = json.load(open(a, encoding='utf-8')) if os.path.exists(a) else json.loads(a)
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 3000
    u = call(name, req)
    print(json.dumps(u, ensure_ascii=False)[:n])
