"""DP-5 단계 H1: U5_GCOV 솔 홀더 볼트 M4 -> M5 (컴포넌트 · occurrence 는 그대로 두고 실물 STEP 바디만 바꿔 끼움), 너트 M5, 자리 옮김
usage(작업 폴더 m0): python -X utf8 -B ../../../../gen_detail_dp5/h1.py <stage>"""
import json, sys, fx
from fx import ex, C, run, tm
Cs = fx.comps('cl_h1'); BYID = {c['id']: c for c in Cs}; BYNAME = {c['name']: c for c in Cs}
IDENT = [[1.0, 0, 0, 0], [0, 1.0, 0, 0], [0, 0, 1.0, 0], [0, 0, 0, 1.0]]
def chain(cid):
    out = []
    while cid != 0:
        c = BYID[cid]; assert len(c['occurrences']) == 1, c['name']
        o = c['occurrences'][0]; out.append((o['id'], o['name'], o.get('transform'))); cid = c['parent']
    return out[::-1]
def props(ids):
    u = fx.call('props', {'commands': [C('occurrence.properties', occurrence=i) for i in ids], 'rollback': False, 'verbose': True})
    return [dict(name=x['name'], bbox=[round(v, 3) for v in x['total']['bbox']['min'] + x['total']['bbox']['max']], bodies=[(b['name'], round(b['volume_mm3'], 3), b.get('material')) for b in x['bodies']]) for x in u['data']['results']]
def swap_real(compname, newspec, srccomp, srcbody, desc):
    c = BYNAME[compname]; o1 = c['occurrences'][0]; P = BYID[c['parent']]
    before = props([o['id'] for o in c['occurrences']])
    ch = chain(c['parent'])
    r = run('sw_copy', [C('occurrence.copy', component=srccomp, parent=P['name'])], verbose=True)
    tmp = r[0]['occurrence']
    run('sw_move', [C('occurrence.move', occurrence=tmp, space='local', to_matrix=tm(o1.get('transform') or IDENT))], verbose=True)
    pn = props([tmp])[0]['name']
    disp = '%s (%s/%s)' % (srcbody, '/'.join(x[1] for x in ch), pn)
    newname = '%s_%s' % (newspec, compname.split('_', 1)[1])
    r = run('sw_cb', [C('component.copy_bodies', bodies=[disp], component=c['id'], component_path=[x[0] for x in ch] + [o1['id']])], verbose=True)
    nb = r[0]['bodies'][0]
    run('sw_fin', [C('solid.remove', bodies=[c['bodies'][0]]), C('body.rename', body=nb, name=newname), C('component.rename', component=c['id'], name=newname),
                   C('component.metadata.set', component=c['id'], part_number=newspec, description=desc), C('selection.delete', occurrences=[tmp])])
    after = props([o['id'] for o in c['occurrences']])
    print(compname, '->', newname, 'occ', len(after), 'before', before[0]['bbox'], 'after', after[0]['bbox'], after[0]['bodies'])
    return dict(comp=compname, new=newname, spec=newspec, occ=[o['id'] for o in c['occurrences']], before=before, after=after)
st = sys.argv[1]; LOG = []
if st == 'swap':
    LOG.append(swap_real('CB4-12_RX05_B3', 'CB5-12', 'CB5-12_RX05_BRKT', 'CB5-12_RX05_BRKT', 'Misumi CB5-12 STEP (DP-5: brush holder B3 bolt CB4-12 -> CB5-12, holder tap M5 depth 10, U-12)'))
    LOG.append(swap_real('CB4-12_RX05_B4', 'CB5-12', 'CB5-12_RX05_BRKT', 'CB5-12_RX05_BRKT', 'Misumi CB5-12 STEP (DP-5: brush holder B4 bolt CB4-12 -> CB5-12, holder tap M5 depth 10, U-12)'))
    LOG.append(swap_real('CB4-20_RX05_TOP', 'CB5-20', 'CB5-20_DP2', 'CB5-20_DP2', 'Misumi CB5-20 STEP (DP-5: top brush holder bolt CB4-20 -> CB5-20 into clinch nut M5, U-12)'))
if st == 'move':
    mv = []
    top = BYNAME['CB5-20_RX05_TOP']; nut = BYNAME['STEP대기_NFPS-M4-1_RX05']
    for o in top['occurrences']:
        y = (o.get('transform') or IDENT)[3][1]
        mv.append(C('occurrence.move', occurrence=o['id'], space='local', translate=[0, 0.75 if y < 60 else -0.25, 0]))
    for o in nut['occurrences']:
        y = (o.get('transform') or IDENT)[3][1]
        if y > 30: mv.append(C('occurrence.move', occurrence=o['id'], space='local', translate=[0, -1.0, 0]))
    for n in ('CB5-12_RX05_B4', 'CB5-12_RX05_BRKT'):
        for o in BYNAME[n]['occurrences']: mv.append(C('occurrence.move', occurrence=o['id'], space='local', translate=[0, 0, 1.0]))
    print('moves', len(mv))
    run('h1_move', mv)
    run('h1_nut', [C('body.rename', body='STEP대기_NFPS-M4-1_RX05', name='STEP대기_NFPS-M5-1_RX05'), C('component.rename', component=nut['id'], name='STEP대기_NFPS-M5-1_RX05'),
                   C('component.metadata.set', component=nut['id'], part_number='NFPS-M5-1', description='TEMP shape (STEP wait): self-clinching nut M5 SUS304 for t2 sheet, same series as NFPS-M4-1 (D-230): body D8.7 x 2 + shank D6.4 x 2, tap M5 (D4.2). Dimensions provisional (standard self-clinching nut M5: mounting hole 6.4) - confirm Misumi part number and STEP. DP-5: M4 -> M5 (U-12)'),
                   C('timeline.rename', feature='RX05V1_NUT_BODY', name='DP5_NUT_M5_BODY'), C('timeline.rename', feature='RX05V1_NUT_SHANK', name='DP5_NUT_M5_SHANK'), C('timeline.rename', feature='RX05V1_NUT_TAP', name='DP5_NUT_M5_TAP')])
    for n in ('CB5-20_RX05_TOP', 'STEP대기_NFPS-M4-1_RX05', 'CB5-12_RX05_B4', 'CB5-12_RX05_BRKT', 'CB5-12_RX05_B3'):
        c = BYNAME[n]; p = props([o['id'] for o in c['occurrences']])
        LOG.append(dict(comp=n, after=p)); print(n, len(p), p[0]['bbox'], p[-1]['bbox'], p[0]['bodies'])
old = json.load(open(fx.WD + '/log_h1.json', encoding='utf-8')) if __import__('os').path.exists(fx.WD + '/log_h1.json') else []
json.dump(old + LOG, open(fx.WD + '/log_h1.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
