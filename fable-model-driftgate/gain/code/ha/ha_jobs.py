# Package HA: makes the job files (jobs/<name>.json) for ha_run.py.   usage: ha_jobs.py <which> [args]
import json, sys, os, math
D = os.path.dirname(os.path.abspath(__file__))
JD = os.environ.get('HA_JOBS', os.path.join(D, 'jobs'))
os.makedirs(JD, exist_ok=True)
ATH = 0.0038; A1 = 0.0197
ONSET = 0.1481
PX = {0.85: 0.125885, 0.95: 0.140695, 1.05: 0.155505}           # LG's / IR's depths (x the first code's onset 0.1481)
SLOT = 58.58
S4 = [(+1, +1), (+1, -1), (-1, +1), (-1, -1)]
S4x2 = S4 + S4[1:] + S4[:1]                                     # every set once in an even and once in an odd slot
S16 = S4x2 * 2


def px(xo):
    return PX.get(xo, round(xo * ONSET, 6))


def job(name, C, nslots, levels, links, rows, N=99, rng=1234, **kw):
    npp = {99: 750, 159: 1200}[N]
    d = dict(N=N, npp=npp, C=C, nslots=nslots, levels=levels, links=links, noise_rng=rng, rows=rows)
    d.update(kw)
    json.dump(d, open(f'{JD}/{name}.json', 'w'))
    print(name, len(rows), 'rows x', C, 'cells x', nslots, 'slots')


# ---------------- HA-1: the half adder
# cells: 0 a, 1 b, 2 T (const TRUE), 3 F (const FALSE)                    level 0 (sources, driven in every slot)
#        4 AND = MAJ(a, b, F) = CARRY gate, 5 OR = MAJ(a, b, T), 6 F2 (const FALSE)   level 1
#        7 XOR = MAJ(OR, NOT AND, F2) = SUM gate (NOT = link phase 270 + 180 = 450 deg)  level 2
#        8 C1 (CARRY follower 1, level 2), 9 C2 (CARRY follower 2, level 3), 10 S1 (SUM follower 1, level 3), 11 S2 (SUM follower 2, level 4)
HA_C = 12
HA_LV = [0, 0, 0, 0, 1, 1, 1, 2, 2, 3, 3, 4]
HA_LK = [[0, 4], [1, 4], [3, 4],            # AND
         [0, 5], [1, 5], [2, 5],            # OR
         [5, 7], [4, 7], [6, 7],            # XOR: OR, NOT AND, F2
         [4, 8], [8, 9],                    # CARRY followers
         [7, 10], [10, 11]]                 # SUM followers
FAN = [0, 1, 3, 4, 7, 9]                     # links that are one branch of a fanned-out signal (a, b to two gates; AND to the XOR and to C1)
NOTL = 7                                     # the NOT link (AND -> XOR)


def ha_row(xo, fan_db, noiseA=0.0, tag='', sets=None, p=None, base=10.0, bal=False):
    # bal: every gate-input link (the three inputs of each of the three gates) gets base + fan_db, so that each majority stays balanced
    sets = sets or S16; n = len(sets)
    loss = [base] * len(HA_LK)
    for k in (range(9) if bal else []):
        loss[k] = base + fan_db
    for k in FAN:
        loss[k] = base + fan_db
    deg = [270.0] * len(HA_LK); deg[NOTL] = 450.0
    st = [[[s[0] for s in sets], A1, 0], [[s[1] for s in sets], A1, 1], [[+1] * n, A1, 2], [[-1] * n, A1, 3], [[-1] * n, A1, 6]]
    return dict(name=f'HA x{xo:g} fan+{fan_db:g}dB{" bal" if bal else ""}{tag}', xo=xo, p=p if p is not None else px(xo), fan_db=fan_db, bal=bal, noiseA=noiseA, sets=sets,
                streams=st, loss=loss, deg=deg)


def ha_rows(xo, fan_db, nth=8, n2th=8, **kw):
    rows = [ha_row(xo, fan_db, 0.0, ' no noise', **kw)]
    rows += [ha_row(xo, fan_db, ATH, f' A_th s{s}', **kw) for s in range(nth)]
    rows += [ha_row(xo, fan_db, 2 * ATH, f' 2A_th s{s}', **kw) for s in range(n2th)]
    return rows


# ---------------- HA-2(a): programmable gate. cells: 0 a, 1 b, 2 P (program line, level 0), 3 G (gate, level 1), 4, 5 followers (levels 2, 3)
PG_C, PG_LV, PG_LK = 6, [0, 0, 0, 1, 2, 3], [[0, 3], [1, 3], [2, 3], [3, 4], [4, 5]]


def pg_row(xo, mode, noiseA=0.0, tag=''):
    # mode 'alt': program switches every slot; inputs (j // 2) % 4 so that every set meets both programs.  'blk4': program in blocks of 4 slots.
    n = 16
    if mode == 'alt':
        prog = [+1 if j % 2 == 0 else -1 for j in range(n)]; sets = [S4[(j // 2) % 4] for j in range(n)]
    else:
        prog = [+1 if (j // 4) % 2 == 0 else -1 for j in range(n)]; sets = [S4[j % 4] for j in range(n)]
    st = [[[s[0] for s in sets], A1, 0], [[s[1] for s in sets], A1, 1], [prog, A1, 2]]
    return dict(name=f'PG x{xo:g} {mode}{tag}', xo=xo, p=px(xo), mode=mode, prog=prog, sets=[list(s) for s in sets], noiseA=noiseA,
                streams=st, loss=[10.0] * 5)


# ---------------- HA-2(b): accumulator a <- SUM(a, b) with a latch.
# cells: 0 L (latch, CONTINUOUS pump at its own depth), 1 b, 2 T, 3 F (level 0), 4 AND, 5 OR, 6 F2 (level 1), 7 XOR (level 2), 8 C1 (level 2), 9 S1 (level 3)
# Every cell but L is shifted by one slot (T0 = SLOT): slot 0 of the circuit starts at T0; L is written once at t in [0, 0.8 SLOT] by its own clamp input (a0)
# and from then on only by the link XOR -> L.  L is read one carrier period ending at T0 + j SLOT + SLOT/3 (when slot j's level-1 gates open) = a_j.
AC_C = 10
AC_LK = [[0, 4], [1, 4], [3, 4], [0, 5], [1, 5], [2, 5], [5, 7], [4, 7], [6, 7], [4, 8], [7, 0], [7, 9]]
AC_LV = [0, 0, 0, 0, 1, 1, 1, 2, 2, 3]


def ac_row(xo, pL, a0, bseq, lossL, lossW, noiseA=0.0, tag='', fan_db=3.0, degW=270.0):
    n = len(bseq)
    T0 = SLOT
    kL = T0 + SLOT / 3.0 - 0.8 * SLOT + 8.0                 # read time of L in slot j = kL + j SLOT + 0.8 SLOT - 8 = T0 + j SLOT + SLOT/3
    shift = [kL] + [T0] * (AC_C - 1)
    loss = [lossL + fan_db, 10.0 + fan_db, 10.0, lossL + fan_db, 10.0 + fan_db, 10.0, 10.0, 10.0 + fan_db, 10.0, 10.0 + fan_db, lossW, 10.0]
    deg = [270.0] * len(AC_LK); deg[7] = 450.0; deg[10] = degW
    st = [[[a0], A1, 0, 0.0, -kL], [list(bseq), A1, 1], [[+1] * n, A1, 2], [[-1] * n, A1, 3], [[-1] * n, A1, 6]]
    pc = [pL] + [px(xo)] * (AC_C - 1)
    return dict(name=f'ACC x{xo:g} L{pL:g} a0{a0:+d} lossL{lossL:g} lossW{lossW:g}{tag}', xo=xo, p=px(xo), pL=pL, pcell=pc, a0=a0, bseq=list(bseq),
                noiseA=noiseA, streams=st, loss=loss, deg=deg, shift=shift, lossL=lossL, lossW=lossW)


BSEQ = [-1, -1, -1, +1, -1, +1, +1, -1, -1, -1, -1, -1, +1, -1, +1, +1]   # b: hold, hold, hold, toggle, hold, toggle, toggle, hold x5 (hold of 5 slots), ...


if __name__ == '__main__':
    w = sys.argv[1]
    if w == 'reg':          # LG's own regression job, unchanged, for the engine-copy check (HA-4)
        import shutil; shutil.copy(os.path.join(D, '..', 'lg', 'jobs', 'reg.json'), f'{JD}/reg.json'); print('reg copied')
    if w == 'ha1':          # ha_jobs.py ha1 <xo> <fan_db> [N] [nth] [n2th]
        xo = float(sys.argv[2]); fan = float(sys.argv[3]); N = int(sys.argv[4]) if len(sys.argv) > 4 else 99
        nth = int(sys.argv[5]) if len(sys.argv) > 5 else 8; n2 = int(sys.argv[6]) if len(sys.argv) > 6 else 8
        bal = len(sys.argv) > 7 and sys.argv[7] == 'bal'
        job(f'ha1_x{xo:g}_f{fan:g}' + ('b' if bal else '') + ('' if N == 99 else f'_MC{N}') + ('' if (nth, n2) == (8, 8) else f'_n{nth}_{n2}'), HA_C, 16, HA_LV, HA_LK,
            ha_rows(xo, fan, nth, n2, bal=bal), N=N, rng=9000 + int(100 * xo) + int(fan) + (50 if bal else 0))
    if w == 'pg':           # ha_jobs.py pg <xo>
        xo = float(sys.argv[2]); rows = []
        for mode in ('alt', 'blk4'):
            rows.append(pg_row(xo, mode, 0.0, ' no noise'))
            rows += [pg_row(xo, mode, ATH, f' A_th s{s}') for s in range(8)]
        job(f'pg_x{xo:g}', PG_C, 16, PG_LV, PG_LK, rows, rng=7000 + int(100 * xo))
    if w == 'acc0':         # accumulator scan, no noise: latch depth x write loss x a0. Base loss L -> gates from the latch's stored continuous level (CC, MC99):
        # ZL 0.1948 at 0.156, 0.3062 at 0.1783 against L1 0.3557 of a source '1' at 0.95 x: lossL = 10 + 20 log10(ZL / L1)
        xo = 0.95; rows = []
        for pL, lL in ((0.155505, 4.8), (0.17772, 8.7)):
            for lW in (6.0, 10.0, 14.0):
                for a0 in (+1, -1):
                    rows.append(ac_row(xo, pL, a0, BSEQ, lL, lW, 0.0, ' no noise'))
        job('acc0_x0.95', AC_C, len(BSEQ), AC_LV, AC_LK, rows, cw=[0], rng=6000)
    if w == 'acc1':         # ha_jobs.py acc1 <pL> <lossL> <lossW> : the chosen accumulator with noise
        xo = 0.95; pL, lL, lW = float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]); rows = []
        HOLD = [-1] * len(BSEQ)
        rows.append(ac_row(xo, pL, +1, BSEQ, lL, lW, 0.0, ' no noise'))
        for nA, tg in ((ATH, 'A_th'), (2 * ATH, '2A_th')):
            for s in range(8):
                rows.append(ac_row(xo, pL, +1 if s % 2 == 0 else -1, BSEQ, lL, lW, nA, f' {tg} toggle s{s}'))
            for s in range(4):
                rows.append(ac_row(xo, pL, +1 if s % 2 == 0 else -1, HOLD, lL, lW, nA, f' {tg} hold s{s}'))
        job(f'acc1_L{pL:g}_W{lW:g}', AC_C, len(BSEQ), AC_LV, AC_LK, rows, cw=[0], rng=6100)
    if w == 'r11':          # R11 (GPU) job files into study/ha/r11_jobs (HA_JOBS is ignored here). Headline variant f0 (all links 10 dB).
        JD = os.path.join(D, 'r11_jobs'); os.makedirs(JD, exist_ok=True)
        import shutil
        for j in ('reg', 'ha1_x0.95_f0'):         # check jobs: the same job files as the stored cloud results res/reg.json, res/ha1_x0.95_f0.json
            shutil.copy(os.path.join(D, 'jobs', j + '.json'), os.path.join(JD, j + '.json'))

        def jw(name, C, nslots, levels, links, rows, N=99, rng=1234, **kw):
            npp = {99: 750, 159: 1200}[N]
            d = dict(N=N, npp=npp, C=C, nslots=nslots, levels=levels, links=links, noise_rng=rng, rows=rows); d.update(kw)
            json.dump(d, open(os.path.join(JD, name + '.json'), 'w')); print('r11', name, len(rows), 'rows x', C, 'cells x', nslots, 'slots')
        for xo in (0.85, 0.95, 1.05):         # R11-1: 64 seeds per noise level
            jw(f'r11_ha1_x{xo:g}_f0_s64', HA_C, 16, HA_LV, HA_LK, ha_rows(xo, 0.0, 64, 64), rng=11000 + int(100 * xo))
        jw('r11_ha1_x0.95_f3b_s64', HA_C, 16, HA_LV, HA_LK, ha_rows(0.95, 3.0, 64, 64, bal=True), rng=11500)
        LONG = (S4x2 * 16)                    # R11-2: 128 slots, every set 32 times, in even and odd slots
        jw('r11_ha1long_x0.95_f0', HA_C, len(LONG), HA_LV, HA_LK,
           [ha_row(0.95, 0.0, 0.0, ' no noise', sets=LONG)] + [ha_row(0.95, 0.0, ATH, f' A_th s{s}', sets=LONG) for s in range(16)]
           + [ha_row(0.95, 0.0, 2 * ATH, f' 2A_th s{s}', sets=LONG) for s in range(16)], rng=12000)
        for k in range(13):                   # R11-3: depth scan 0.80 to 1.10 x onset in steps of 0.025, thermal noise, 16 seeds
            xo = round(0.80 + 0.025 * k, 3)
            jw(f'r11_scan_x{xo:.3f}_f0', HA_C, 16, HA_LV, HA_LK, ha_rows(xo, 0.0, 16, 0), rng=13000 + k)
        jw('r11_ha1_x0.95_f0_MC159_s16', HA_C, 16, HA_LV, HA_LK, ha_rows(0.95, 0.0, 16, 16), N=159, rng=14000)   # R11-4
        rows = []                             # R11-5: programmable gate, 32 seeds per mode and noise level
        for mode in ('alt', 'blk4'):
            rows.append(pg_row(0.95, mode, 0.0, ' no noise'))
            rows += [pg_row(0.95, mode, ATH, f' A_th s{s}') for s in range(32)] + [pg_row(0.95, mode, 2 * ATH, f' 2A_th s{s}') for s in range(32)]
        jw('r11_pg_x0.95_s32', PG_C, 16, PG_LV, PG_LK, rows, rng=15000)
    if w == 'ha3':          # ha_jobs.py ha3 <xo of own onset> <fan_db> [bal] : the half adder on the single-layer cell sinf_2_2 (T1 removed), own onset (on159)
        cal = json.load(open(os.path.join(D, 'res', 'ha3_cal.json')))
        on = cal['sinf_2_2']['onset']; xo = float(sys.argv[2]); fan = float(sys.argv[3]); bal = len(sys.argv) > 4 and sys.argv[4] == 'bal'
        AX = 76.89370390398587 + (cal['sinf_2_2']['axes']['0.12']['axis_deg'] - cal['s2_2_2']['axes']['0.1337']['axis_deg'])
        rows = ha_rows(xo, fan, 8, 8, p=round(xo * on, 6), bal=bal)
        for r in rows:
            r['name'] = 'SINGLE LAYER (T1 removed) ' + r['name']
        job(f'ha3_sinf_x{xo:g}_f{fan:g}' + ('b' if bal else ''), HA_C, 16, HA_LV, HA_LK, rows, rng=9500 + int(100 * xo), cell='sinf_2_2',
            cal=dict(axis=AX, P0=cal['P0_sinf'], onset=on, note='axis = stored 2/2/2 axis 76.894 + (sinf - s2_2_2) of the ax99 fit; P0 = 4.68986 x passive ratio'))
    if w == 'acc5':         # HOLD TIME of the chosen accumulator (acc3 / RUNLOG 02:12): b = FALSE for 96 slots, 1 noise-free + 4 thermal + 4 twice-thermal rows
        pL, lL, lW = 0.155505, round(10 + 20 * math.log10(0.30 / 0.357), 1), 10.0; rows = []
        for nA, ns, tg in ((0.0, 2, 'no noise'), (ATH, 4, 'A_th'), (2 * ATH, 4, '2A_th')):
            for s_ in range(ns):
                r = ac_row(0.95, pL, +1 if s_ % 2 == 0 else -1, [-1] * 96, lL, lW, nA, f' {tg} hold96 s{s_}', fan_db=0.0); r['every'] = 1; r['ratio'] = 1.0
                rows.append(r)
        job('acc5_x0.95_hold96', AC_C, 96, AC_LV, AC_LK, rows, cw=[0], rng=6500)
    if w == 'acc6':         # second scan around the chosen accumulator (no noise): latch 1.05 x, always-on, L -> gate loss x write loss, a0 = +-1
        pL = 0.155505; rows = []
        tog = [-1, -1, +1, -1, +1, +1, -1, -1, -1, +1, -1, +1, -1, -1, +1, +1, -1, +1, -1, -1, -1, -1, +1, -1]
        for lL in (7.5, 8.5, 9.5):
            for lW in (4.0, 6.0, 8.0):
                for a0 in (+1, -1):
                    r = ac_row(0.95, pL, a0, tog, lL, lW, 0.0, ' always-on scan2 no noise', fan_db=0.0); r['every'] = 1; r['ratio'] = round(lL / 100, 3)
                    rows.append(r)
        job('acc6_x0.95', AC_C, 24, AC_LV, AC_LK, rows, cw=[0], rng=6600)
    if w == 'acc8':         # the LATCH ALONE: as acc5 but with NO write link (XOR -> L removed, loss None): does the continuously pumped cell keep its bit by itself?
        pL, lL = 0.155505, round(10 + 20 * math.log10(0.30 / 0.357), 1); rows = []
        for nA, ns, tg in ((0.0, 2, 'no noise'), (ATH, 4, 'A_th'), (2 * ATH, 4, '2A_th')):
            for s_ in range(ns):
                r = ac_row(0.95, pL, +1 if s_ % 2 == 0 else -1, [-1] * 96, lL, 10.0, nA, f' {tg} latch alone hold96 s{s_}', fan_db=0.0)
                r['loss'][10] = None; r['every'] = 1; r['ratio'] = 1.0; r['lossW'] = -1.0; r['name'] = r['name'].replace('lossW10', 'no write link')
                rows.append(r)
        job('acc8_x0.95_latch96', AC_C, 96, AC_LV, AC_LK, rows, cw=[0], rng=6800)
    if w == 'r11x':         # more R11 job files (after the cloud runs chose them): HA-3 single layer with 64 seeds, HA-2(b) accumulator with 32 + 16 seeds
        JD = os.path.join(D, 'r11_jobs')

        def jw(name, C, nslots, levels, links, rows, N=99, rng=1234, **kw):
            d = dict(N=N, npp={99: 750, 159: 1200}[N], C=C, nslots=nslots, levels=levels, links=links, noise_rng=rng, rows=rows); d.update(kw)
            json.dump(d, open(os.path.join(JD, name + '.json'), 'w')); print('r11', name, len(rows), 'rows x', C, 'cells x', nslots, 'slots')
        cal = json.load(open(os.path.join(D, 'res', 'ha3_cal.json'))); on = cal['sinf_2_2']['onset']
        AX = 76.89370390398587 + (cal['sinf_2_2']['axes']['0.12']['axis_deg'] - cal['s2_2_2']['axes']['0.1337']['axis_deg'])
        for k, xo in enumerate((0.85, 0.90, 0.95)):
            rows = ha_rows(xo, 0.0, 64, 64, p=round(xo * on, 6))
            for r in rows:
                r['name'] = 'SINGLE LAYER (T1 removed) ' + r['name']
            jw(f'r11_dual_sinf_x{xo:.2f}_f0_s64', HA_C, 16, HA_LV, HA_LK, rows, rng=16000 + k, cell='sinf_2_2',
               cal=dict(axis=AX, P0=cal['P0_sinf'], onset=on, note='as ha3 jobs'))
        pL, lL, lW = 0.155505, round(10 + 20 * math.log10(0.30 / 0.357), 1), 4.0       # the accumulator setting of acc7_L8.5_W4 (RUNLOG 03:09; chosen after acc6)
        tog = [-1, -1, +1, -1, +1, +1, -1, -1, -1, +1, -1, +1, -1, -1, +1, +1, -1, +1, -1, -1, -1, -1, +1, -1]; hold = [-1] * 24

        def mk(a0, bs, nA, tg):
            r = ac_row(0.95, pL, a0, bs, lL, lW, nA, tg, fan_db=0.0); r['every'] = 1; r['ratio'] = 1.0
            return r
        rows = [mk(+1, tog, 0.0, ' no noise toggle')]
        for nA, tg in ((ATH, 'A_th'), (2 * ATH, '2A_th')):
            rows += [mk(+1 if s % 2 == 0 else -1, tog, nA, f' {tg} toggle s{s}') for s in range(32)]
            rows += [mk(+1 if s % 2 == 0 else -1, hold, nA, f' {tg} hold s{s}') for s in range(16)]
        jw('r11_acc_x0.95_s32', AC_C, 24, AC_LV, AC_LK, rows, cw=[0], rng=17000)
    if w == 'ha1x':         # ha_jobs.py ha1x <xo> <fan_db> <nseeds> [bal] : MORE noise seeds (independent noise phases: other rng), name ha1x_...
        xo = float(sys.argv[2]); fan = float(sys.argv[3]); ns = int(sys.argv[4]); bal = len(sys.argv) > 5 and sys.argv[5] == 'bal'
        job(f'ha1x_x{xo:g}_f{fan:g}' + ('b' if bal else '') + f'_s{ns}', HA_C, 16, HA_LV, HA_LK, ha_rows(xo, fan, ns, ns, bal=bal),
            rng=21000 + int(100 * xo) + int(fan) + (50 if bal else 0))
    if w == 'pg2':          # programmable gate with twice thermal noise, 8 seeds per mode
        xo = float(sys.argv[2]); rows = []
        for mode in ('alt', 'blk4'):
            rows.append(pg_row(xo, mode, 0.0, ' no noise'))
            rows += [pg_row(xo, mode, 2 * ATH, f' 2A_th s{s}') for s in range(8)]
        job(f'pg2_x{xo:g}', PG_C, 16, PG_LV, PG_LK, rows, rng=7500 + int(100 * xo))
    if w == 'acc2':         # accumulator with an S-gate WRITE ENABLE, one update every 2 slots (scan, no noise)
        # even slot j = 2k: b_k drives the update a_{k+1} = a_k XOR b_k; odd slots: b = TRUE (every disabled slot asks for a toggle: worst case).
        # write enable: the latch's pump is lowered to ratio x its depth for 0.5 SLOT from T0 + 0.9 SLOT in every even slot (the late part of the
        # even slot's XOR window, which ends at T0 + 1.467 SLOT); outside it the latch is pumped at its hold depth.
        xo = 0.95; rows = []
        BE = [-1, -1, +1, -1, +1, +1, -1, -1, -1, +1, -1, +1]
        bseq = [x for be in BE for x in (be, +1)]
        for pL, lL in ((0.155505, 4.8), (0.17772, 8.7)):
            for ratio in (round(0.140695 / pL, 4), 0.0):
                for lW in (6.0, 10.0):
                    for a0 in (+1, -1):
                        r = ac_row(xo, pL, a0, bseq, lL, lW, 0.0, f' enable ratio {ratio:g} no noise')
                        r['penv'] = [dict(cell=0, every=2, t0=SLOT + 0.9 * SLOT, len=0.5 * SLOT, ratio=ratio, edge=4.0)]
                        r['every'] = 2; r['ratio'] = ratio
                        rows.append(r)
        job('acc2_x0.95', AC_C, len(bseq), AC_LV, AC_LK, rows, cw=[0], rng=6200)
    if w == 'acc3':         # BALANCED accumulator (all gate inputs 10 dB as f0; latch -> gate loss from the latch's mean |Z| measured in acc0/acc2:
        # loss = 10 + 20 log10(ZL / 0.357)). Rows with the S-gate write enable (one update every 2 slots, odd slots b = TRUE) and rows without it (every slot).
        xo = 0.95; rows = []
        BE = [-1, -1, +1, -1, +1, +1, -1, -1, -1, +1, -1, +1]
        b2 = [x for be in BE for x in (be, +1)]
        b1 = [-1, -1, +1, -1, +1, +1, -1, -1, -1, +1, -1, +1, -1, -1, +1, +1, -1, +1, -1, -1, -1, -1, +1, -1]
        for pL, ratio, zl in ((0.155505, 0.0, 0.287), (0.155505, 0.9048, 0.17), (0.17772, 0.0, 0.335), (0.17772, 0.7917, 0.29)):
            lL = round(10 + 20 * math.log10(zl / 0.357), 1)
            for lW in (6.0, 10.0):
                for a0 in (+1, -1):
                    r = ac_row(xo, pL, a0, b2, lL, lW, 0.0, f' bal enable ratio {ratio:g} no noise', fan_db=0.0)
                    r['penv'] = [dict(cell=0, every=2, t0=SLOT + 0.9 * SLOT, len=0.5 * SLOT, ratio=ratio, edge=4.0)]
                    r['every'] = 2; r['ratio'] = ratio
                    rows.append(r)
        for pL, zl in ((0.155505, 0.30), (0.17772, 0.38)):
            lL = round(10 + 20 * math.log10(zl / 0.357), 1)
            for a0 in (+1, -1):
                r = ac_row(xo, pL, a0, b1, lL, 10.0, 0.0, ' bal always-on no noise', fan_db=0.0); r['every'] = 1; r['ratio'] = 1.0
                rows.append(r)
        job('acc3_x0.95', AC_C, 24, AC_LV, AC_LK, rows, cw=[0], rng=6300)
    if w == 'acc4':         # ha_jobs.py acc4 <pL> <ratio> <lossL> <lossW> <every> : the setting chosen from acc3 by the RUNLOG rule, with noise (24 slots)
        xo = 0.95; pL, ratio, lL, lW, ev = float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6]); rows = []
        BE = [-1, -1, +1, -1, +1, +1, -1, -1, -1, +1, -1, +1]
        if ev == 2:
            tog = [x for be in BE for x in (be, +1)]; hold = [x for be in BE for x in (-1, +1)]
        else:
            tog = [-1, -1, +1, -1, +1, +1, -1, -1, -1, +1, -1, +1, -1, -1, +1, +1, -1, +1, -1, -1, -1, -1, +1, -1]; hold = [-1] * 24

        def mk(a0, bs, nA, tg):
            r = ac_row(xo, pL, a0, bs, lL, lW, nA, tg, fan_db=0.0); r['every'] = ev; r['ratio'] = ratio if ev == 2 else 1.0
            if ev == 2:
                r['penv'] = [dict(cell=0, every=2, t0=SLOT + 0.9 * SLOT, len=0.5 * SLOT, ratio=ratio, edge=4.0)]
            return r
        rows.append(mk(+1, tog, 0.0, ' no noise toggle'))
        for nA, tg in ((ATH, 'A_th'), (2 * ATH, '2A_th')):
            for s in range(8):
                rows.append(mk(+1 if s % 2 == 0 else -1, tog, nA, f' {tg} toggle s{s}'))
            for s in range(4):
                rows.append(mk(+1 if s % 2 == 0 else -1, hold, nA, f' {tg} hold s{s}'))
        tag = sys.argv[7] if len(sys.argv) > 7 else ''          # acc7 runs: ha_jobs.py acc4 ... <tag> -> job acc7_<tag>, other noise phases
        job(f'acc7_{tag}' if tag else 'acc4_x0.95', AC_C, 24, AC_LV, AC_LK, rows, cw=[0], rng=6400 + (700 + int(10 * lL) + int(lW) if tag else 0) + (int(sys.argv[8]) if len(sys.argv) > 8 else 0))
