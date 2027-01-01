# F14 - What a unit needs around its arms, in two forms side by side (diagram, not to scale and not a layout): (a) the electronic read chain as
# the second sitting of the machine arithmetic leaves it, (b) Part IV's pumped pairs in its place; (c) what each part must do, what is published,
# and whether that is enough.  Every number comes from fc8_data.json (there with file and key): the physics check (kinetic check, field
# calculation, published devices), the machine arithmetic, the lane on Part IV's pump.  Nothing here comes from the two codes.
# Both forms are drawn with taps of 4 cells, the unit of F4; the sums under them give taps of 2 cells in brackets.
# "x / y": friction time 0.85 ps / 0.40 ps.
import sys, os, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc8_common as C
from fc8_common import COL, FS, LW, V, text, stext, line, arrow, arrow_path, rect, tint, poly

Wd, Hd = 2400, 3108
C.new_scene(Wd, Hd)
SMALL = FS['small']
BAR = ' / '
PUMP = '#5D4037'
CLK, STR = COL['clock'], COL['strip']


def two(name, fmt='%.0f', k=1.0):
    """'26 / 52': friction time 0.85 ps / 0.40 ps; one number if both are the same"""
    a, b = (fmt % (V(name + '_85') * k)), (fmt % (V(name + '_40') * k))
    return a if a == b else a + BAR + b


def pair2(v, fmt='%.0f'):
    return (fmt % v[0]) + BAR + (fmt % v[1])


def J2(name, unit=' J'):
    """joules per token with the digits that count"""
    f = lambda v: '%.1f' % v if v >= 1 else ('%.2f' % v if v >= 0.1 else ('%.3f' % v if v >= 0.00095 else '%.4f' % v))
    a, b = f(V(name + '_85')), f(V(name + '_40'))
    return (a if a == b else a + BAR + b) + unit


def big(v):
    """1674.2 -> '1,670': three digits that count"""
    n = 10 ** max(0, int(math.floor(math.log10(v))) - 2)
    return format(int(round(v / n) * n), ',')


def boxed(x, y, w, h, words, col, fill=None, r=12, size=SMALL, bold=True, lead=54, lw=LW['line']):
    rect(x, y, w, h, fill or COL['white'], z=0.6, r=r)
    line(C.rect_pts(x, y, w, h, r), lw, col, z=1.0, closed=True, check=False)
    for k, t in enumerate(words):
        text(t, x + w / 2, y + h / 2 + (k - (len(words) - 1) / 2.0) * lead + 1, size, col, bold, 'CENTER', 'CENTER')


def diode(x, y, s, col):
    """a diode symbol that points down, height 2 s"""
    poly([(x - s * 0.8, y - s * 0.7), (x + s * 0.8, y - s * 0.7), (x, y + s * 0.55)], col, 2.0)
    line([(x - s * 0.8, y + s * 0.62), (x + s * 0.8, y + s * 0.62)], 5, col, z=2.0, check=False)
    line([(x, y - s * 1.15), (x, y + s * 1.15)], 4, col, z=1.9, check=False)


def pair_icon(x, y, w=108, h=78, col=COL['ink']):
    """Part IV's pair: two diodes in one box"""
    rect(x - w / 2, y - h / 2, w, h, '#F3ECE4', z=1.5, r=10)
    line(C.rect_pts(x - w / 2, y - h / 2, w, h, 10), LW['line'], PUMP, z=1.7, closed=True, check=False)
    for q in (-0.22, 0.22):
        diode(x + q * w, y, h * 0.27, col)


def label(x, y, kind, ls):
    """a mark and a few words beside a part; the first line bold"""
    if kind:
        C.mark3(x + 16, y, kind, 15)
    for k, t in enumerate(ls):
        text(t, x + 42, y + 54 * k, SMALL, COL['ink'] if k == 0 else COL['mid'], k == 0, 'LEFT', 'CENTER')


def half(ox, form, y0):
    """one form of the outer components; ox: left edge, y0: upper edge of the diagram"""
    a = form == 'a'
    X = lambda q: ox + q
    cx = [130 + 160 * k for k in range(4)]
    yS, yW, yT, yB = y0, y0 + 178, y0 + 322, y0 + 472                     # source, switches, upper and lower strip
    ch = 772                                                              # the reader's column
    top = CLK if a else PUMP
    boxed(X(50), yS, 640, 82, ['1-THz source, in every unit'] if a else ['pump at %.2f THz, for all pairs' % V('p_pump_THz')[0]], top, fill=None if a else '#F3ECE4')
    arrow((X(ch + 62), yW), (X(cx[3] + 58), yW), LW['line'], COL['ink'], head=22, z=0.9)      # the input bits
    line([(X(cx[0]), yW), (X(cx[3]), yW)], LW['line'], COL['ink'], z=0.5, check=False)
    for k, c in enumerate(cx):
        line([(X(c), yS + 82), (X(c), yW - 34)], LW['thick'], top, z=1.0)
        if a:
            boxed(X(c) - 52, yW - 34, 104, 68, ['+ / \u2212'], CLK, lw=LW['line'])
        else:
            pair_icon(X(c), yW)
        arrow((X(c), yW + (34 if a else 39)), (X(c), yT + 26), LW['thick'], CLK, head=24, z=1.0)
    for y in (yT, yB):                                                    # the strip pair over the four cells of a tap
        rect(X(50), y - 11, 640, 22, STR, z=0.9)
    for c in cx:
        for sg in (-1, 1):
            rect(X(c) + (4 if sg > 0 else -58), yT + 26, 54, yB - yT - 52, COL['gr'], z=0.8)
            line([(X(c) + 31 * sg, yB - 26), (X(c) + 31 * sg, yB + 62)], LW['line'], COL['s'], z=0.7, check=False)
            rect(X(c) + 31 * sg - 17, yB + 56, 34, 34, COL['mem'], z=1.0)
    yR = yB + 176
    for dx, y in ((-7, yT), (7, yB)):                                     # the tap: a lead from each strip to the reader
        line([(X(370 + dx), y), (X(370 + dx), yR - dx), (X(ch - (34 if a else 54)), yR - dx)], LW['line'], STR, z=0.95, check=False)
    line([(X(690), yS + 41), (X(ch), yS + 41), (X(ch), yR - 40)], LW['thick'], top, z=0.8, check=False)       # reference clock, or pump
    yA, yC = yR + 112, yR + 232
    if a:
        C.mixer_mark(X(ch), yR, 34, z=2.0)
        arrow((X(ch), yR + 36), (X(ch), yA - 34), LW['line'], COL['ink'], head=20, z=1.0)
        p = [(X(ch), yA + 38), (X(ch) - 42, yA - 32), (X(ch) + 42, yA - 32)]
        poly(p, '#F4F4F4', 1.0); line(p, LW['line'], COL['ink'], z=1.1, closed=True)
        arrow((X(ch), yA + 40), (X(ch), yC - 36), LW['line'], COL['ink'], head=20, z=1.0)
    else:
        pair_icon(X(ch), yR)
        arrow((X(ch), yR + 42), (X(ch), yC - 36), LW['line'], COL['ink'], head=20, z=1.0)
    boxed(X(ch) - 66, yC - 34, 132, 68, ['bits' if a else 'latch'], COL['ink'], fill='#F4F4F4')
    arrow((X(ch) - 68, yC), (X(620), yC), LW['line'], COL['ink'], head=20, z=1.0)
    boxed(X(420), yC - 38, 198, 76, ['adders'], COL['ink'], fill='#F4F4F4')
    arrow((X(418), yC), (X(300), yC), LW['line'], COL['ink'], head=20, z=1.0)
    boxed(X(50), yC - 62, 248, 124, ['host and', 'memory'], COL['ink'], fill=tint(COL['mem'], 0.75))
    # words
    label(X(50), yB + 130, 'yes', ['latches', 'hold the', 'weights'])
    text('tap', X(394), yB + 130, SMALL, COL['ink'], True, 'LEFT', 'CENTER')
    xl = X(ch + 78)
    label(xl, (yT + yB) / 2 - 27, None, ['one tap:', '4 cells on a', 'strip pair'])
    pre = 'e_' if a else 'p_'
    text(J2(pre + 'add'), X(519), yC + 72, SMALL, COL['mid'], False, 'CENTER', 'CENTER')
    mh = [V(pre + 'mem_85') + V(pre + 'host_85'), V(pre + 'mem_40') + V(pre + 'host_40')]
    assert '%.3f' % mh[0] == '%.3f' % mh[1]
    text('%.3f J' % mh[0], X(174), yC + 96, SMALL, COL['mid'], False, 'CENTER', 'CENTER')
    if a:
        label(xl, yS + 14, 'part', ['arms\u2019 clock', J2('e_clock')])
        label(xl, yW, 'part', ['sign switches', 'set by the', 'input bits'])
        label(xl, yR - 14, 'part', ['two mixers', J2('e_osc')])
        label(xl, yA - 6, 'part', ['amplifiers', J2('e_amp')])
        label(xl, yC - 12, 'yes', ['converter', J2('e_conv')])
    else:
        label(xl, yS + 14, 'no', ['pump', J2('p_pump_mJ', ' mJ')])                             # delivered to the pairs at 2.15 THz
        label(xl, yW, 'no', ['line pairs', J2('p_line') + ';', 'seed: input bits'])
        label(xl, yR - 14, 'no', ['reader pair', J2('p_reader')])
        label(xl, yA - 6, None, ['references', 'not designed'])                                # 1-THz waves of one to three counts: the thresholds of the pair
        arrow_path([(X(ch + 104), yA - 6), (X(ch + 36), yA - 6), (X(ch + 36), yR + 41)], LW['line'], CLK, head=20, z=1.0)
        label(xl, yC - 12, 'no', ['latch', J2('p_latch')])
    return yC


# ================================================================== (a) and (b), the two forms
xa, xb = 60.0, 1240.0
Y0 = 218.0
C.panel_letter('a', xa, 36, 'The electronic read chain')
text('published parts; machine arithmetic', xa + 108, 116, SMALL, COL['mid'], False, 'LEFT', 'TOP')
C.panel_letter('b', xb, 36, 'Part IV\u2019s pumped pairs in its place')
text('pair: external (Part IV); here: one program, arithmetic', xb + 108, 116, SMALL, COL['mid'], False, 'LEFT', 'TOP')
yC = half(xa, 'a', Y0)
half(xb, 'b', Y0)
ys = yC + 172
for k, t in enumerate(['All parts, trimmed: %s per token; without a trim %s' % (J2('e_all'), J2('e_all_no_trim', '')), '%s %% of it for the wave that the mixers need.' % two('e_osc_share'),
                       '(Taps of 2, trimmed: %s.) A graphics card takes %g J' % (J2('e_all_tap2'), V('card_J'))]):
    text(t, xa, ys + 56 * k, SMALL, COL['ink'], k == 0, 'LEFT', 'CENTER')
# every sum of the pairs with the efficiency of the pump's source that it assumes; in brackets the same for taps of 2 cells
big2 = lambda name: big(V(name + '_85')) + BAR + big(V(name + '_40'))
for k, t in enumerate(['All parts, lossless pump source: %s (taps of 2: %s)' % (J2('p_ideal'), J2('p_ideal_tap2', '')),
                       'Published kind of source (%.5f %%): %s J (%s)' % (V('p_laser_pct'), big2('p_laser'), big2('p_laser_tap2')),
                       'A source of %s %% (%s %%): as much as the card' % (two('p_card_eff', '%.2f'), two('p_card_eff_tap2', '%.3f'))]):
    text(t, xb, ys + 56 * k, SMALL, COL['ink'], k == 0, 'LEFT', 'CENTER')

# ================================================================== (c) the parts, one by one
yc = ys + 196
C.panel_letter('c', 60, yc, 'What each part must do, and what is published')
c1, c2, c3, c4 = 62, 452, 1062, 1722
yh = yc + 112
for x, t in ((c1, 'Part'), (c2, 'Needed'), (c3, 'In form (a)'), (c4, 'In form (b)')):
    text(t, x, yh, SMALL, COL['mid'], True, 'LEFT', 'CENTER')
xk = 1310                                                              # the marks explained, in the line of the heading
for kind, w, dx in (('yes', 'exists', 0), ('part', 'in part', 250), ('no', 'not found', 520)):
    C.mark3(xk + 270 + dx - 30, yc + 32, kind, 15); text(w, xk + 270 + dx, yc + 32, SMALL, COL['ink'], False, 'LEFT', 'CENTER')
line([(60, yh + 32), (2340, yh + 32)], LW['thin'], COL['ink'], z=1.0)
S, PE, MX, CV = V('pub_source'), V('pub_efficiency'), V('pub_mixer'), V('pub_converter')      # the converter whose energy the sums use
CF = V('pub_converter_fast')                                               # a faster one is published, so the mark of the converter's row is 'yes'
assert V('sign_GBd_85') > CV[0] > V('sign_GBd_40') and CF[0] > V('sign_GBd_85') and min(CV[1], CF[1], CF[2]) > V('conv_bits_4')      # reads per second with a trim, one new sign for each: too many for CV at 0.85 ps, not at 0.40 ps; enough bits in both
assert V('p_votes_85') == V('p_votes_40') == 1                             # the pair looks once at each threshold, as the words say
TABLE = [
    (['Burst on each', 'clock line'], ['%s mV on each gate half,' % two('wave_need'), '%s mW for 16 cells' % pair2(V('line_mW'), '%.2f')],
     ('part', ['%g mW at 1 THz; %g %% of the supply' % (S[0], PE[0]), 'at best (%g THz)' % PE[1]]), ('no', ['%s pairs for a line, %s %%' % (two('p_line_pairs'), two('p_line_eff', '%.1f')), 'of their supply, in the model'])),
    (['Its sign, set', 'by the data'], ['new for every read: %s GBd' % two('sign_GBd'), 'in (a), %s GBd in (b)' % two('p_sign_GBd')],
     ('part', ['%g Gbit/s at %g THz; tens of' % (V('pub_sign_860')[1], V('pub_sign_860')[0]), 'Gbit/s in waveguide at %g THz' % V('pub_sign_1020')]), ('part', ['a seed of %s mA, about %g \u00b5W,' % (two('p_seed_uA', '%.2f', 1e-3), V('p_seed')[1]), 'sets the phase; published: as in (a)'])),
    (['Reader of a', 'tap'], ['up to %d valid counts from 4 cells,' % V('conv_counts_4'), 'less than one wrong read per token'],
     ('part', ['mixers at %g THz, in waveguide:' % MX[0], '%s slots per read' % two('e_slots')]), ('no', ['one pair, set for the arms, takes', 'four thresholds in turn: %s slots' % two('p_slots')])),
    (['What feeds', 'the readers'], ['a wave in step with the clock,', 'in every unit'],
     ('no', ['%s mW at 1 THz while a unit' % two('unit_osc_W', '%.0f', 1e3), 'reads: %.0f sources of %g mW' % (V('osc_sources'), S[0])]), ('no', ['%s mW at %.2f THz for a unit;' % (two('p_unit_mW'), V('p_pump_THz')[0]), 'a chip gives %g \u00b5W near 2 THz' % V('p_pub_source')[0]])),
    (['From the read', 'to bits'], ['a number, or four signs,', 'for every read'],
     ('yes', ['converter, %g bits at %g GS/s [28];' % (CV[1], CV[0]), '0.85 ps with a trim: only a faster part']), ('no', ['two diodes in series latch each', 'sign; none found for 1 THz'])),      # [28]: number in the paper's list of references
    (['Adding the', 'counts'], ['%g of %g full adders of Part III' % tuple(V('adders_direct')), 'for 32 products'],
     ('yes', ['logic'],), ('yes', ['the same logic; taps of 2 save', 'no adder: all %g stay' % V('p_adders')[1]])),
    (['To the next', 'tier'], ['sums, a scale and a curve,', 'then a new sign'],
     ('yes', ['data lines, connections %.2f \u00b5m' % V('unit_pitch'), 'apart (published: %g and %g)' % tuple(V('pub_pitch'))]), ('yes', ['the same lines; in the model a', 'pair hands on one sign, no sum'])),
    (['Heat of a', 'tier'], ['one cooled side takes %.1f to %.1f' % (V('heat_bonded'), V('heat_mono')), 'W/cm\u00b2 from each of %d tiers' % V('tiers')],
     ('part', ['%s W/cm\u00b2 at %s tokens per' % (two('heat_tier_a'), format(int(round(V('rate_held'))), ',')), 'second: limited to %.0f\u2013%.0f / %.0f\u2013%.0f' % (V('heat_rate_in_85_lo'), V('heat_rate_in_85_hi'), V('heat_rate_in_40_lo'), V('heat_rate_in_40_hi'))]),
     ('part', ['%s W/cm\u00b2 at that rate,' % two('heat_tier_b', '%.2f'), 'without the source of the pump'])),
    (['Holding a', 'weight'], ['two levels, right within', '%g to %g mV, for every arm' % tuple(V('hold_mV'))],
     ('yes', ['in both forms a latch of six transistors (%g \u00b5m\u00b2) between two rails' % V('latch_um2')]), None),
    (['Trim of the', 'longer arm'], ['a level of its own in every', 'cell, about %g bits' % V('trim_need')[2]],
     ('part', ['no holder found on such a gate; with taps of 4 cells the unit can do', 'without it, for %s J per token in (a)' % two('e_all_no_trim', '%.1f')]), None),
    (['New weights,', 'if swapped'], ['%g mV on %d gates of a unit' % (V('Si_step'), int(V('unit_cells')[3]))],
     ('yes', ['ordinary logic does it in %g to %g ps, enough for reads of many slots;' % tuple(V('slow_edge')), 'nothing published does it between two slots (%.1f ps)' % V('edge_ps')]), None),
]
y, RH = yh + 32, 118.0
for name, need, fa, fb in TABLE:
    ym = y + RH / 2
    for ls, x, b in ((name, c1, True), (need, c2, False)):
        for k, t in enumerate(ls):
            text(t, x, ym + (k - (len(ls) - 1) / 2.0) * 54, SMALL, COL['ink'], b, 'LEFT', 'CENTER')
    for f_, x in ((fa, c3), (fb, c4)):
        if f_:
            C.mark3(x + 16, ym, f_[0], 17)
            for k, t in enumerate(f_[1]):
                text(t, x + 50, ym + (k - (len(f_[1]) - 1) / 2.0) * 54, SMALL, COL['ink'], False, 'LEFT', 'CENTER')
    y += RH
    line([(60, y), (2340, y)], 2.0, COL['light'], z=1.0)
C.multiline(['Diagrams, not to scale and not a layout. J: per token, 32 k of context, weights held and trimmed, less than one wrong read per token;',
             '1-THz power at %g %% of the supply; the pump\u2019s mJ as delivered at %.2f THz. From a kinetic check, a field calculation, Part IV\u2019s circuit' % (PE[0], V('p_pump_THz')[0]),
             'model and arithmetic on published devices: nothing here comes from the two codes. Ideal in (b): step-down, references, clocked supply.'], 60, y + 20, SMALL, COL['mid'], False, 'LEFT', 1.12)
C.finish('F14')
