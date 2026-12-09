"""PNEU-01 (2026-12-09 round, design3) stage generator.

Base 3D_Modeling/FSAP_v2.34.1.sc -> v2.35.0. Writes stage JSON files to
tools/out/mech_PNEU-01/model3/stage_*.json (command arrays for SolidCraft batch).
Coordinates REST, mm. Tube routes are vertex polylines with a bend radius per
interior vertex; arcs are exact tangent arcs (start, through, end).
"""
import json, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'tools', 'out', 'mech_PNEU-01', 'model3')
STD = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/purchased-step/_standard/SHCS_M5x16.step'
KQ = 'C:/Users/hyeun/OneDrive/Documents/workspace/FSAP/purchased-step/KQ2L06-01AS/KQ2L06-01AS.stp'

V = lambda *a: list(a)
def sub(a, b): return [a[i]-b[i] for i in range(3)]
def add(a, b): return [a[i]+b[i] for i in range(3)]
def mul(a, s): return [x*s for x in a]
def norm(a): return math.sqrt(sum(x*x for x in a))
def unit(a):
    n = norm(a); return [x/n for x in a]
def dot(a, b): return sum(a[i]*b[i] for i in range(3))

ROUTES = {
 # name: (unit, OD, [(pt, R_at_pt or None)])
 'TU0604_M08P_U6P_V7A': ('U8_PNEU', 6, [
    ((1112.75,63,331.4),None),((1112.75,63,296.4),20),((1112.75,23,296.4),20),((1112.75,23,421),15),
    ((1000,23,421),30),((1000,110,421),30),((913.66,110,421),20),((901.66,95,421),20),((872.06,95,421),20),
    ((872.06,95,465.7),None)]),
 'TU0604_M08P_U6P_A_FIX': ('U8_PNEU', 6, [
    ((927.94,95,465.7),None),((927.94,95,371),20),((898.34,95,371),20),((886.34,110,371),20),((-60,110,371),20),
    ((-60,-201.5,371),20),((-140,-201.5,371),40),((-140,-201.5,215),39.85),((-100.15,-201.5,215),None)]),  # end set back 0.15 (pipe end-face sliver vs U6P_A)
 'TU0604_M08P_U6P_B_FIX': ('U8_PNEU', 6, [
    ((1112.75,63,370.6),None),((1112.75,63,391),15),((1112.75,95,391),15),((1020.51,95,391),20),((1012.76,95,361),20),
    ((985.67,95,361),20),((973.67,110,361),20),((-70,110,361),20),((-70,-186,361),20),((-140,-186,361),40),
    ((-140,-186,215),40),((-100,-186,215),None)]),
 'TU0604_M08P_REG3_SUP': ('U8_PNEU', 6, [
    ((870.9,108,317),None),((870.9,108,349),24),((870.9,60,349),24),((870.9,60,244),30),((1070.75,60,244),20),
    ((1070.75,95,244),15),((1070.75,95,285),None)]),
 'TU0604_M08P_RX08_A_U4': ('U4_WHEEL_N', 6, [
    ((-225,81,230.5),None),((-225,81,312),15),((-204.555,81,312),15),((-196.165,88,312),15),((-169,88,312),15),
    ((-169,88,340),None)]),
 'TU0604_M08P_RX08_B_U4': ('U4_WHEEL_N', 6, [
    ((-192,81,230.5),None),((-192,81,302),15),((-169,61,302),15),((-169,61,340),None)]),
 'TU0604_M08P_U4_A2_U4': ('U4_WHEEL_N', 6, [
    ((-225.5,17.02,211.5),None),((-179.51,17.02,211.5),15),((-179.51,17.02,283),15),((-179.51,66.82,283),15),
    ((-159.51,79,283),15),((-159.51,79,340),None)]),
 'TU0604_M08P_U4_B_U4': ('U4_WHEEL_N', 6, [
    ((-254.5,-26.48,211.5),None),((-296,-26.48,211.5),15),((-296,50,211.5),15),((-296,50,271),15),
    ((-283.80,70,271),15),((-159.51,70,271),15),((-159.51,70,340),None)]),
 'TU0805_M08P_P': ('U8_PNEU', 8, [
    ((1019.85,107.5,351),None),((980,107.5,351),39.85),((980,107.5,298.15),None)]),  # ends set back 0.15 (end-face sliver vs KQ2H/KQ2T)
}
EXISTING = {'TU0604_M08P_RX08_A_U4', 'TU0604_M08P_RX08_B_U4', 'TU0604_M08P_U4_A2_U4',
            'TU0604_M08P_U4_B_U4', 'TU0805_M08P_P'}


def route_pieces(pts):
    """Return list of pieces ('L', a, b) / ('A', start, through, end, R, ang) and stats."""
    P = [list(map(float, p)) for p, _ in pts]
    R = [r for _, r in pts]
    n = len(P)
    tan_in, tan_out, arcs = [None]*n, [None]*n, [None]*n
    for i in range(1, n-1):
        a = unit(sub(P[i-1], P[i])); b = unit(sub(P[i+1], P[i]))
        th = math.acos(max(-1, min(1, dot(a, b))))  # interior angle
        turn = math.pi - th
        t = R[i]*math.tan(turn/2)
        s = add(P[i], mul(a, t)); e = add(P[i], mul(b, t))
        bis = unit(add(a, b))
        c = add(P[i], mul(bis, R[i]/math.sin(th/2)))
        tan_in[i], tan_out[i] = s, e
        arcs[i] = [s, e, c, R[i], math.degrees(turn)]
    # straights; merge near-zero / slightly negative ones
    straights = []
    for i in range(n-1):
        a = tan_out[i] if i > 0 else P[0]
        b = tan_in[i+1] if i+1 < n-1 else P[-1]
        d = norm(sub(P[i+1], P[i]))
        ta = norm(sub(a, P[i])); tb = norm(sub(b, P[i+1]))
        L = d - ta - tb
        if L < -0.05:
            raise SystemExit('negative straight %.3f at segment %d' % (L, i))
        if L < 0.05:  # join arcs at the midpoint
            m = mul(add(a, b), 0.5)
            if i > 0: arcs[i][1] = m
            if i+1 < n-1: arcs[i+1][0] = m
            straights.append(0.0)
        else:
            straights.append(L)
    pieces = []
    length = 0.0
    for i in range(n-1):
        a = arcs[i][1] if i > 0 else P[0]
        b = arcs[i+1][0] if i+1 < n-1 else P[-1]
        if straights[i] > 0:
            pieces.append(('L', a, b)); length += straights[i]
        if i+1 < n-1:
            s, e, c, r, ang = arcs[i+1]
            m = mul(add(sub(s, c), sub(e, c)), 0.5)
            th = add(c, mul(unit(m), r))
            pieces.append(('A', s, th, e, r, ang)); length += r*math.radians(ang)
    return pieces, length, straights, [a[3] for a in arcs if a]


def r4(p): return [round(x, 4) for x in p]


def tube_cmds(name, unit_, od, pts):
    pieces, length, straights, radii = route_pieces(pts)
    sk = 'SK_%s_R3' % name
    cmds = [
        {'command': 'sketch.create', 'params': {'plane': 'XY', 'name': sk}},
        {'command': 'sketch.options', 'params': {'sketch_3d': True}},
    ]
    for p in pieces:
        if p[0] == 'L':
            cmds.append({'command': 'sketch.line3d', 'params': {'points': [r4(p[1]), r4(p[2])]}})
        else:
            cmds.append({'command': 'sketch.arc3d', 'params': {'start': r4(p[1]), 'through': r4(p[2]), 'end': r4(p[3])}})
    cmds.append({'command': 'sketch.finish', 'params': {}})
    wires = ['w%d' % (k+1) for k in range(len(pieces))]
    cmds.append({'command': 'solid.pipe', 'params': {'path_sketch': sk, 'path': wires, 'diameter': float(od),
                 'operation': 'new', 'body_name': name, 'name': 'PIPE_%s_R3' % name}})
    if name not in EXISTING:
        cmds.append({'command': 'component.create', 'params': {'name': name, 'parent': unit_, 'activate': False}})
    cmds.append({'command': 'component.move_bodies', 'params': {'bodies': [name], 'component': name}})
    pn = 'TU0604' if od == 6 else 'TU0805'
    cmds.append({'command': 'component.metadata.set', 'params': {'component': name, 'part_number': pn, 'bom_type': 'purchased',
                 'description': 'SMC %s polyurethane tube OD%d, cut length %.1f (PNEU-01 r3 route, bends R>=%g)' % (pn, od, length, min(radii))}})
    stats = {'length': round(length, 1), 'minR': min(radii), 'pieces': len(pieces),
             'min_straight': round(min(straights), 3), 'vol_expect': round(length*math.pi*(od/2)**2, 1)}
    return cmds, stats


def main():
    os.makedirs(OUT, exist_ok=True)
    stats = {}
    # stage B: tubes (remove old bodies of rerouted tubes first)
    st = [{'command': 'solid.remove', 'params': {'bodies': sorted(EXISTING), 'name': 'PNEU01R3_REMOVE_OLD_TUBES'}}]
    for name, (unit_, od, pts) in ROUTES.items():
        c, s = tube_cmds(name, unit_, od, pts)
        st += c; stats[name] = s
    json.dump(st, open(os.path.join(OUT, 'stage_b_tubes.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)

    # stage C: blocks
    c = []
    F = {'P_M08_TUBE_CLAMP_F_1': (938, [391, 381, 361, 421]),
         'P_M08_TUBE_CLAMP_F_2': (638, [391, 381, 361, 371]),
         'P_M08_TUBE_CLAMP_F_3': (338, [391, 381, 361, 371]),
         'P_M08_TUBE_CLAMP_F_4': (38, [391, 381, 361, 371]),
         'P_M08_TUBE_CLAMP_F_6': (788, [391, 381, 361, 371])}
    for b, (x0, zs) in F.items():
        k = b[-3:]
        c.append({'command': 'solid.box', 'params': {'corner': [x0, 102, 351], 'length': 24, 'width': 18, 'height': 69,
                  'operation': 'join', 'targets': [b], 'name': 'PNEU01R3_%s_EXT' % k}})
        for z in zs:
            c.append({'command': 'solid.cylinder', 'params': {'base': [x0-0.5, 110, z], 'axis': [1, 0, 0], 'radius': 3.25,
                      'height': 25, 'operation': 'cut', 'targets': [b], 'name': 'PNEU01R3_%s_TH%d' % (k, z)}})
        xc = x0 + 12
        c.append({'command': 'solid.cylinder', 'params': {'base': [xc, 101.5, 406], 'axis': [0, 1, 0], 'radius': 4.75,
                  'height': 10.5, 'operation': 'cut', 'targets': [b], 'name': 'PNEU01R3_%s_CB' % k}})
        c.append({'command': 'solid.cylinder', 'params': {'base': [xc, 111.5, 406], 'axis': [0, 1, 0], 'radius': 2.75,
                  'height': 9, 'operation': 'cut', 'targets': [b], 'name': 'PNEU01R3_%s_BH' % k}})
        c.append({'command': 'solid.cylinder', 'params': {'base': [xc, 119.9, 406], 'axis': [0, 1, 0], 'radius': 2.1,
                  'height': 8.2, 'operation': 'cut', 'targets': ['P_M07_BEAM'], 'name': 'PNEU01R3_BEAM_TAP_%s' % k}})
    # comb: plate +10 in X, new Z hole
    c.append({'command': 'solid.box', 'params': {'corner': [1112, -15, 396], 'length': 10, 'width': 127, 'height': 8,
              'operation': 'join', 'targets': ['P_M08_RISER_COMB_1'], 'name': 'PNEU01R3_COMB1_EXT'}})
    c.append({'command': 'solid.cylinder', 'params': {'base': [1112.75, 23, 394.5], 'axis': [0, 0, 1], 'radius': 3.25,
              'height': 11, 'operation': 'cut', 'targets': ['P_M08_RISER_COMB_1'], 'name': 'PNEU01R3_COMB1_TH'}})
    # SO_1 new X hole
    c.append({'command': 'solid.cylinder', 'params': {'base': [980.5, 60, 244], 'axis': [1, 0, 0], 'radius': 3.25,
              'height': 17, 'operation': 'cut', 'targets': ['P_M08_TUBE_CLAMP_SO_1'], 'name': 'PNEU01R3_SO1_TH'}})
    # AP block
    ap = 'P_M08_TUBE_CLAMP_AP'
    c.append({'command': 'solid.box', 'params': {'corner': [-78, -82, 306], 'length': 26, 'width': 18, 'height': 75,
              'operation': 'new', 'body_name': ap, 'name': 'PNEU01R3_AP_BOX'}})
    for x, z in ((-60, 371), (-70, 361)):
        c.append({'command': 'solid.cylinder', 'params': {'base': [x, -82.5, z], 'axis': [0, 1, 0], 'radius': 3.25,
                  'height': 19, 'operation': 'cut', 'targets': [ap], 'name': 'PNEU01R3_AP_TH%d' % z}})
    for z in (316, 330):
        c.append({'command': 'solid.cylinder', 'params': {'base': [-65, -63.5, z], 'axis': [0, -1, 0], 'radius': 4.75,
                  'height': 11, 'operation': 'cut', 'targets': [ap], 'name': 'PNEU01R3_AP_CB%d' % z}})
        c.append({'command': 'solid.cylinder', 'params': {'base': [-65, -74, z], 'axis': [0, -1, 0], 'radius': 2.75,
                  'height': 8.5, 'operation': 'cut', 'targets': [ap], 'name': 'PNEU01R3_AP_BH%d' % z}})
        c.append({'command': 'solid.cylinder', 'params': {'base': [-65, -81.9, z], 'axis': [0, -1, 0], 'radius': 2.1,
                  'height': 8.2, 'operation': 'cut', 'targets': ['P_RX20_APRON_SHT'], 'name': 'PNEU01R3_APRON_TAP%d' % z}})
    c += [
        {'command': 'material.assign', 'params': {'bodies': [ap], 'material': 'PET-CF'}},
        {'command': 'component.create', 'params': {'name': ap, 'parent': 'U8_PNEU', 'activate': False}},
        {'command': 'component.move_bodies', 'params': {'bodies': [ap], 'component': ap}},
        {'command': 'component.metadata.set', 'params': {'component': ap, 'part_number': ap, 'bom_type': 'normal',
         'description': 'Tube clamp block behind head apron, PET-CF 3D print, 2 tube holes (A_FIX/B_FIX), 2x M5x16 counterbored into apron tap'}},
    ]
    # reducer placeholder
    rd = 'STEP대기_KQ2R06-08A_3'
    c += [
        {'command': 'solid.cylinder', 'params': {'base': [870.9, 108, 298], 'axis': [0, 0, 1], 'radius': 6.4, 'height': 19,
         'operation': 'new', 'body_name': rd, 'name': 'PNEU01R3_KQ2R_3'}},
        {'command': 'component.create', 'params': {'name': rd, 'parent': 'U8_PNEU', 'activate': False}},
        {'command': 'component.move_bodies', 'params': {'bodies': [rd], 'component': rd}},
        {'command': 'component.metadata.set', 'params': {'component': rd, 'part_number': 'KQ2R06-08A', 'bom_type': 'purchased',
         'description': 'SMC KQ2R06-08A plug-in reducer OD6 tube - OD8 stem on tee 2 top port (STEP pending, E-10 placeholder D 12.8 x 19, same as _2)'}},
    ]
    json.dump(c, open(os.path.join(OUT, 'stage_c_blocks.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)

    # stage D: purchased / standard parts (inserted into active U8_PNEU)
    d = [{'command': 'component.activate', 'params': {'component': 'U8_PNEU'}},
         {'command': 'file.insert_step', 'params': {'path': KQ, 'name': 'KQ2L06-01AS_M08R_IN_3',
          'matrix': [[0, -1, 0, 886.26], [0, 0, 1, 95.0], [-1, 0, 0, 481.2]]}},
         {'command': 'component.activate', 'params': {'component': 'U8_PNEU'}},
         {'command': 'file.insert_step', 'params': {'path': STD, 'name': '육각홀 M5x16',
          'matrix': [[0, 0, 1, 950], [1, 0, 0, 112], [0, 1, 0, 406]]}}]
    for xc in (650, 350, 50, 800):
        d += [{'command': 'component.activate', 'params': {'component': 'U8_PNEU'}},
              {'command': 'occurrence.copy', 'params': {'component': '육각홀 M5x16', 'translate': [xc-950, 0, 0]}}]
    json.dump(d, open(os.path.join(OUT, 'stage_d_parts.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    # stage B2: end set-back fix for A_FIX and P (after first clearance check)
    b2 = [{'command': 'solid.remove', 'params': {'bodies': ['TU0604_M08P_U6P_A_FIX', 'TU0805_M08P_P'], 'name': 'PNEU01R3_REMOVE_ENDFIX'}}]
    for name in ('TU0604_M08P_U6P_A_FIX', 'TU0805_M08P_P'):
        unit_, od, pts = ROUTES[name]
        cc, s2 = tube_cmds(name, unit_, od, pts)
        cc = [x for x in cc if x['command'] != 'component.create']
        for x in cc:
            if x['command'] == 'sketch.create': x['params']['name'] += 'B'
            if x['command'] == 'solid.pipe':
                x['params']['path_sketch'] += 'B'; x['params']['name'] += 'B'
        b2 += cc; stats[name] = s2
    json.dump(b2, open(os.path.join(OUT, 'stage_b2_endfix.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    json.dump(stats, open(os.path.join(OUT, 'route_stats.json'), 'w'), indent=1)
    for k, v in stats.items(): print(k, v)

if __name__ == '__main__':
    main()
