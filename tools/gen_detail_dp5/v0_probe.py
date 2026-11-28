"""DP-5 검도: 볼트 검사(M-01 좌면 고리 · 접근 프로브, 바뀐 볼트 전부) · 판금 M-04 · 원통면(탭 · 좌면) · 임시 STEP · 끼우는 길 · 잘못 끼움.
세션 41086, 저장 안 함. 프로브 · 사본은 edit.checkpoint 뒤에 만들고 restore 로 되돌린다.
usage: python -X utf8 -B v0_probe.py <ckpt|bolt|sheet|topo|exp|path|mis|restore ...>"""
import sys, os, json, math, re
import fx, m04
fx.PORT = 41086
fx.WD = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/tools/out/detail/DP-5/v0'
os.chdir(fx.WD)
from fx import ex, tool, C, clr, run
T = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/tools'
ALL = json.load(open('names_now.json', encoding='utf-8'))
S = json.load(open(T + '/out/signatures.json', encoding='utf-8'))['parts']
strip = lambda s: s.split('/', 1)[1]
SB = {strip(k): p['bbox'] for k, p in S.items()}
what = sys.argv[1:]
OUT = {}
TMP = ('PRB_', 'PP_', 'MIS_')


def near_names(boxes, m):
    out = []
    for n in ALL:
        b = SB.get(n)
        if not b or n.startswith('REF') or n.startswith(TMP): continue
        if any(all(b[2 * i] - m <= bx[2 * i + 1] and bx[2 * i] - m <= b[2 * i + 1] for i in range(3)) for bx in boxes): out.append(n)
    return out


def sbox(b): return [b[0], b[3], b[1], b[4], b[2], b[5]]


def isflex(a):
    return a.startswith(('TU0', 'CBL', '2400.')) or 'BRISTLE' in a or 'CABLE' in a or 'LEAD' in a or 'BELT' in a or a.startswith('HTB')


BOLT_RE = re.compile(r'^(CB5-20_RX05_TOP|CB5-12_RX05_B3|CB5-12_RX05_B4|CB5-12_RX05_BRKT|CB6-20_M03_CAR|CB5-12_M03_IDL)( \(|$)|^CB6-16_M03_LIFT \(.*:(3|4)\)$|^CB5-16_M08_PX \(U5_CAR.*:(6|7|8|9)\)$')
if 'ckpt' in what:
    print('ckpt', json.dumps(ex('ckpt', 'edit.checkpoint')['data'], ensure_ascii=False)[:200])
    print('act', json.dumps(ex('act', 'component.activate', component='root')['data'], ensure_ascii=False)[:200])
if 'bolt' in what:
    bolts = [n for n in ALL if BOLT_RE.match(n)]
    m = fx.meas(bolts, 'm_bolt')
    B = []
    for n in bolts:
        v = m[n]
        if isinstance(v, str): print('no meas', n, v); continue
        bb = v['bbox']; ext = [bb[3] - bb[0], bb[4] - bb[1], bb[5] - bb[2]]; ax = max(range(3), key=lambda i: ext[i])
        size = re.match(r'^CB(\d)-(\d+)', n); d_ = int(size.group(1)); L = int(size.group(2)); dk = 8.5 if d_ == 5 else 10.0; k = float(d_)
        c = [(bb[i] + bb[i + 3]) / 2 for i in range(3)]
        head_lo = v['com'][ax] < c[ax]   # 무게중심이 머리 쪽으로 쏠린다
        dr = [0, 0, 0]; dr[ax] = 1 if head_lo else -1
        top = list(c); top[ax] = bb[ax] if head_lo else bb[ax + 3]
        seat = [top[j] + k * dr[j] for j in range(3)]
        B.append(dict(name=n, d=d_, L=L, dk=dk, k=k, dir=dr, top=top, seat=seat, total=round(ext[ax], 3)))
    def perp(d):
        a = [1, 0, 0] if abs(d[0]) < 0.5 else [0, 1, 0]
        u = [d[1] * a[2] - d[2] * a[1], d[2] * a[0] - d[0] * a[2], d[0] * a[1] - d[1] * a[0]]
        v = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]]
        return u, v
    rays = []; idx = []
    for bi, b in enumerate(B):
        u, v = perp(b['dir']); r = b['dk'] / 2 - 0.4
        for i in range(8):
            a = math.radians(45 * i + 22.5)
            o = [b['seat'][j] - 0.3 * b['dir'][j] + r * (math.cos(a) * u[j] + math.sin(a) * v[j]) for j in range(3)]
            rays.append({'origin': o, 'dir': b['dir']}); idx.append(bi)
    dd = ex('seat_rays', 'view.pick', rays=rays, all=True)['data']
    hits = dd.get('hits', dd.get('results', dd)) if isinstance(dd, dict) else dd
    for b in B: b['seat_hits'] = {}
    for bi, ry, h in zip(idx, rays, hits):
        hs = h if isinstance(h, list) else (h.get('hits') if isinstance(h, dict) and 'hits' in h else [h])
        b = B[bi]; own = b['name'].split(' (')[0]
        for x in hs:
            if not x: continue
            nm = (x.get('body') or '').split(' (')[0]
            if nm == own: continue
            dist = sum((x['point'][j] - ry['origin'][j]) * b['dir'][j] for j in range(3))
            if abs(dist - 0.3) < 0.05: b['seat_hits'][nm] = b['seat_hits'].get(nm, 0) + 1
            else: b.setdefault('seat_miss', []).append((nm, round(dist, 3)))
            break
    cm = []; pn = []; boxes = []
    for bi, b in enumerate(B):
        Lp = max(30, b['L'] + 5); base = [b['top'][j] - 0.05 * b['dir'][j] for j in range(3)]
        nm = 'PRB_%d' % bi; pn.append(nm); b['probe'] = nm; b['probe_len'] = Lp
        cm.append(C('solid.cylinder', radius=b['dk'] / 2, height=Lp, base=base, axis=[-x for x in b['dir']], operation='new', name='V0_' + nm, body_name=nm))
        e = [b['top'][j] - Lp * b['dir'][j] for j in range(3)]
        boxes.append([min(b['top'][0], e[0]) - 6, max(b['top'][0], e[0]) + 6, min(b['top'][1], e[1]) - 6, max(b['top'][1], e[1]) + 6, min(b['top'][2], e[2]) - 6, max(b['top'][2], e[2]) + 6])
    run('prb_make', cm, rec=False)
    ag = near_names(boxes, 2)
    d = ex('c_probe', 'inspect.clearance', bodies=pn, against=ag, clearance=3.0)['data']
    ovl = {}; nrl = {}
    for p_ in d.get('overlaps', []):
        a, b_ = (p_['a'], p_['b']) if p_['a'].startswith('PRB_') else (p_['b'], p_['a'])
        ovl.setdefault(a, []).append((b_, round(p_.get('volume_mm3', 0), 3)))
    for p_ in d.get('near', []):
        a, b_ = (p_['a'], p_['b']) if p_['a'].startswith('PRB_') else (p_['b'], p_['a'])
        nrl.setdefault(a, []).append((round(p_['distance_mm'], 3), b_))
    bad = 0
    for b in B:
        b['blocked'] = [x for x in ovl.get(b['probe'], []) if x[0] != b['name']]
        b['nearest'] = sorted(x for x in nrl.get(b['probe'], []) if x[0] > 1e-6 and x[1] != b['name'])[:3]
        ring = max(b['seat_hits'].values()) if b['seat_hits'] else 0
        b['ring'] = ring
        if ring < 8 or b['blocked']: bad += 1; print('!!', b['name'], 'ring', b['seat_hits'], b.get('seat_miss', [])[:3], 'blocked', b['blocked'][:4])
    print('bolts', len(B), 'bad', bad, 'probe measured', d['pairs_checked'] + d['pairs_pruned'] > 0, 'trunc', d['truncated'], 'against', len(ag))
    import collections
    g = collections.defaultdict(list)
    for b in B: g[(b['name'].split(' (')[0], b['ring'], tuple(sorted(b['seat_hits'])), len(b['blocked']))].append(b['nearest'][0] if b['nearest'] else None)
    for k, v in g.items(): print(k, len(v), 'nearest min', min((x for x in v if x), default=None))
    OUT['bolts'] = dict(measured=d['pairs_checked'] + d['pairs_pruned'] > 0, truncated=d['truncated'], against=len(ag), n=len(B), bad=bad, list=B)
if 'sheet' in what:
    sh = {}
    for body, tag in (('P_M03_GCOV_SM', 'gcov'), ('P_M03_GCOV_RBRKT_SM', 'rbrkt')):
        r = m04.run(body, tag)
        mb = ex('mb_' + tag, 'sheet.measure_body', body=body)['data']
        sh[tag] = dict(m04=r, measure_body=mb if isinstance(mb, dict) else str(mb)[:300])
        print(tag, 'measure_body', json.dumps(mb, ensure_ascii=False)[:500])
    for body in ('P_M03_CHAIN_ARM',):
        d = ex('fp_arm', 'sheet.flat_pattern', body=body)
        sh['chain_arm_flat'] = str(d.get('data'))[:200]; print(body, sh['chain_arm_flat'])
    OUT['sheet'] = sh
if 'topo' in what:
    tp = {}
    for n in ('P_M03_CHAIN_ARM', 'P_M03_CAR_PLATE', 'P_M03_IDLER_SHAFT', 'P_M03_IDLER_SPACER', 'P_M08_TUBE_BRKT_ARM_1', 'P_M08_TUBE_BRKT_ARM_2', 'P_M08_TUBE_CLAMP_CAR', 'P_M03_GCOV_SM', 'P_M03_GCOV_RBRKT_SM', 'P_M03_LIFT_TOP',
              'STEP대기_BRSEAL_B25_1_HOLDER', 'STEP대기_BRSEAL_B40_1_HOLDER', 'STEP대기_BRSEAL_B25_3_HOLDER', 'STEP대기_NFPS-M5-1_RX05'):
        d = tool('tc_' + n[-8:], 'body_topology', body=n, faces='cylinders')['data']
        if not isinstance(d, dict): print(n, 'ERR', str(d)[:200]); continue
        cy = []
        for f in d.get('faces', []):
            c = f.get('cylinder') or f
            if 'radius' not in c: continue
            cy.append(dict(r=round(c['radius'], 3), o=[round(x, 3) for x in c.get('origin', [])], ax=[round(x, 3) for x in c.get('axis', [])], area=round(f.get('area', f.get('area_mm2', 0)), 2), bbox=f.get('bbox')))
        tp[n] = cy
        import collections
        print(n, len(cy), dict(collections.Counter(c['r'] for c in cy)))
    mm = fx.meas(list(tp.keys()), 'm_topo')
    OUT['topo'] = tp; OUT['meas'] = mm
    for k, v in mm.items(): print(k, v if isinstance(v, str) else (v['bbox'], v['volume'], v['material'], v['mass'], v['closed']))
if 'exp' in what:
    os.makedirs('stepout', exist_ok=True)
    ev = {}
    for fn, body in (('GCOV_SM', 'P_M03_GCOV_SM'), ('GCOV_RBRKT_SM', 'P_M03_GCOV_RBRKT_SM'), ('CAR_PLATE', 'P_M03_CAR_PLATE'), ('CHAIN_ARM', 'P_M03_CHAIN_ARM'), ('IDLER_SHAFT', 'P_M03_IDLER_SHAFT'), ('IDLER_SPACER', 'P_M03_IDLER_SPACER'),
                     ('TUBE_BRKT_ARM_1', 'P_M08_TUBE_BRKT_ARM_1'), ('TUBE_BRKT_ARM_2', 'P_M08_TUBE_BRKT_ARM_2'), ('TUBE_CLAMP_CAR', 'P_M08_TUBE_CLAMP_CAR')):
        r = tool('exp_' + fn, 'export', path=fx.WD + '/stepout/%s.step' % fn, bodies=[body])
        ev[fn] = str(r.get('data'))[:160]; print(fn, ev[fn])
    OUT['export'] = ev
OWN = {'P_M03_GCOV_SM': r'^(CB5-12_RX05_B3|CB5-20_RX05_TOP|STEP대기_NFPS-M5-1_RX05|STEP대기_BRSEAL_B(25_1|25_1B|25_2|25_2B|40_1)_)',
       'P_M03_GCOV_RBRKT_SM': r'^(CB5-12_RX05_B4|CB5-12_RX05_BRKT|STEP대기_BRSEAL_B25_3_)',
       'P_M03_CHAIN_ARM': r'^(CB5-16_M08_PX \(U5_CAR|CB5-12_M03_[34]|P_M08_TUBE_BRKT_ARM_|TU0604_M08P_U5C)',
       'P_M08_TUBE_BRKT_ARM_1': r'^(CB5-16_M08_PX \(U5_CAR.*:(6|7)\))', 'P_M08_TUBE_BRKT_ARM_2': r'^(CB5-16_M08_PX \(U5_CAR.*:(8|9)\))',
       'P_M03_IDLER_SHAFT': r'^(CB5-12_M03_IDL|P_M03_IDLER_WASHER_O)', 'P_M03_IDLER_SPACER': r'^$'}
if 'path' in what:
    plan = {'GCOV': ('P_M03_GCOV_SM', [0, -1, 0], 180.0, 6), 'RBRKT': ('P_M03_GCOV_RBRKT_SM', [0, 0, -1], 30.0, 4), 'RBRKTy': ('P_M03_GCOV_RBRKT_SM', [0, -1, 0], 61.0, 5),
            'ARM1': ('P_M08_TUBE_BRKT_ARM_1', [-1, 0, 0], 40.0, 4), 'ARM2': ('P_M08_TUBE_BRKT_ARM_2', [-1, 0, 0], 40.0, 4),
            'SHAFT': ('P_M03_IDLER_SHAFT', [0, 1, 0], 37.5, 5), 'SHAFTf': ('P_M03_IDLER_SHAFT', [0, -1, 0], 37.5, 5), 'SHAFT2': ('P_M03_IDLER_SHAFT', [0, 1, 0], 4.0, 4), 'GCOVz': ('P_M03_GCOV_SM', [0, 0, 1], 244.0, 8), 'GCOVy5': ('P_M03_GCOV_SM', [0, -1, 0], 6.0, 3), 'SPACER': ('P_M03_IDLER_SPACER', [0, 0, 1], 24.0, 4), 'SPACERx': ('P_M03_IDLER_SPACER', [1, 0, 0], 24.0, 4)}
    res = {}
    for tag, (body, d, L, n) in plan.items():
        cm = []; names = []
        for i in range(1, n + 1):
            s = L * i / n; nm = 'PP_%s_%d' % (tag, i)
            cm.append(C('solid.move', bodies=[body], translate=[d[0] * s, d[1] * s, d[2] * s], copy=True, name=nm, body_names=[nm])); names.append(nm)
        r = run('pp_%s' % tag, cm, rec=False, die=False)
        if r is None: res[tag] = 'build fail'; continue
        m = fx.meas(names, 'm_pp')
        names = [k for k, v in m.items() if not isinstance(v, str)]
        boxes = [sbox(m[k]['bbox']) for k in names]
        own = re.compile(OWN[body])
        AG = [a for a in near_names(boxes, 2) if a != body and not own.match(a)]
        hard = [a for a in AG if not isflex(a)]; flex = [a for a in AG if isflex(a)]
        print(tag, 'copies', len(names), 'hard', len(hard), 'flex', len(flex))
        res[tag] = dict(body=body, dir=d, length=L, steps=n, hard=clr('pp_h_%s' % tag, names, hard, 0.3, 6) if hard else None, flex=clr('pp_f_%s' % tag, names, flex, 0.3, 4) if flex else None, hard_n=len(hard), flex_names=flex)
    OUT['path'] = res
if 'mis' in what:
    def rot180(d, p):
        n = math.sqrt(sum(x * x for x in d)); d = [x / n for x in d]
        R = [[2 * d[i] * d[j] - (1 if i == j else 0) for j in range(3)] for i in range(3)]
        t = [p[i] - sum(R[i][j] * p[j] for j in range(3)) for i in range(3)]
        return R[0] + [t[0]] + R[1] + [t[1]] + R[2] + [t[2]]
    cen = json.load(open('mis_centers.json', encoding='utf-8'))   # {tag: [body, axis, point]}
    res = {}
    for tag, (body, axis, pt) in cen.items():
        nm = 'MIS_' + tag
        r = run('mis_%s' % tag, [C('solid.move', bodies=[body], matrix=rot180(axis, pt), copy=True, name=nm, body_names=[nm])], rec=False, die=False)
        if r is None: res[tag] = 'build fail'; continue
        m = fx.meas([nm], 'm_mis')
        if isinstance(m.get(nm), str): res[tag] = 'no body'; continue
        bb = m[nm]['bbox']; own = re.compile(OWN[body])
        AG = [a for a in near_names([sbox(bb)], 1) if a != body and not own.match(a)]
        hard = [a for a in AG if not isflex(a)]
        print(tag, 'bbox', bb)
        res[tag] = dict(body=body, axis=axis, point=pt, bbox=bb, hard=clr('mis_h_%s' % tag, [nm], hard, 0.2, 6) if hard else None, hard_n=len(hard))
    OUT['mis'] = res
if 'restore' in what:
    print('restore', json.dumps(ex('rst', 'edit.restore_checkpoint')['data'], ensure_ascii=False)[:300])
    print('rest', json.dumps(ex('rest', 'motion.play', study='REST', step=0)['data'], ensure_ascii=False)[:200])
    i = tool('insp_end', 'inspect_design', measure=False, sketches=False, timeline='summary', bodies='names', joints=False)['data']
    fe = i['timeline']['features'] if isinstance(i['timeline'], dict) else i['timeline']
    bn = [b if isinstance(b, str) else b.get('name') for b in i.get('bodies', [])]
    OUT['end'] = dict(features=len(fe), bodies=len(bn), left=[b for b in bn if b.startswith(TMP)], errors=sum(1 for f in fe if f.get('error')), warnings=sum(1 for f in fe if f.get('warning')), dirty=i.get('dirty'))
    print('end', OUT['end'])
old = json.load(open('v0p.json', encoding='utf-8')) if os.path.exists('v0p.json') else {}
old.update(OUT)
json.dump(old, open('v0p.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
