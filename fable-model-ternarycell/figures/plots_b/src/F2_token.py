# F2 - What one token asks.  (a) The language model of the request as a stack of blocks, each block as four matrix steps.  (b) One matrix: a row
# cut into weight groups with one scale each, against blocks of activations.  (c) One multiply-accumulate, and how a ternary cell does it bit by
# bit.  (d) Where the bytes of one token move on a graphics processor and with held weights; what share the KV cache has.
# Data: fc8_data.json, block F2.
import sys, os, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc8_common as C
from fc8_common import COL, FS, LW, text, line, rect

D = C.block('F2')
Wd, Hd = 2400, 2224
C.new_scene(Wd, Hd)
SM = FS['small']
GREY, DARK, INK = COL['one'], COL['mid'], COL['ink']
LINC, FULLC = '#C9CED6', '#5E6672'                    # blocks with linear attention (light), with full attention (dark)
T = D['totals']
num = lambda v: format(int(round(v)), ',')

# ================================================================== (a) the stack
C.panel_letter('a', 60, 36, 'The model: 64 blocks and an output head')
x0, w0, y0, P = 60, 250, 172, 9.6
wp, fm = D['whitepaper'], D['format']
hh = D['cells_per_block']['LM_head_in_blocks'] * P
rect(x0, y0, w0, hh, COL['white'], z=1); line(C.rect_pts(x0 + 2, y0 + 2, w0 - 4, hh - 4), 4, INK, 1.2, closed=True, check=False)
yb = y0 + hh + 12
n_lin = [m['per_token'] for m in D['matrices'] if m['matrix'] == 'GDN attn_qkv'][0]
n_full = [m['per_token'] for m in D['matrices'] if m['matrix'] == 'Attention o'][0]
assert (n_lin, n_full) == (48, 16) and n_lin + n_full == 64
for k in range(64):                                                                   # every fourth block has full attention (Part III, Section 3.1)
    full = k % 4 == 3
    rect(x0, yb + (63 - k) * P, w0, P - 2.0, FULLC if full else LINC, z=1)
yend = yb + 64 * P
xt = x0 + w0 + 34
text('output head', xt, y0 + hh / 2, SM, INK, True, 'LEFT', 'CENTER')
line([(x0 + w0 + 4, y0 + hh / 2), (xt - 8, y0 + hh / 2)], LW['thin'], DARK, z=1)
ya = yb + 58
C.pbar(xt, ya - 18, 40, 36, LINC); text('%d blocks with' % n_lin, xt + 54, ya, SM, INK, False, 'LEFT', 'CENTER')
text('linear attention', xt + 54, ya + 54, SM, INK, False, 'LEFT', 'CENTER')
C.pbar(xt, ya + 108 - 18, 40, 36, FULLC); text('%d blocks with' % n_full, xt + 54, ya + 108, SM, INK, False, 'LEFT', 'CENTER')
text('full attention', xt + 54, ya + 162, SM, INK, False, 'LEFT', 'CENTER')
ys = ya + 256
text('a block with linear attention: four matrix steps', xt, ys, SM, INK, True, 'LEFT', 'CENTER')
cells = {m['matrix']: m['cells_of_one_matrix'] for m in D['matrices']}
STEPS = (('attention in', (cells['GDN attn_qkv'], cells['GDN attn_gate'])), ('attention out', (cells['GDN ssm_out'],)), ('feed-forward in', (cells['FFN gate'], cells['FFN up'])), ('feed-forward out', (cells['FFN down'],)))
assert sum(sum(s[1]) for s in STEPS) == D['cells_per_block']['GDN_block']
SC = 330 / 178257920.0
for i, (w, ms) in enumerate(STEPS):
    y = ys + 60 + i * 58
    x = xt
    for m in ms:
        C.pbar(x, y - 19, m * SC - 3, 38, DARK)
        x += m * SC
    C.note_mark('steps of a block', w, sum(ms) / 1e6, x - 3, y, 'x', dict(name='a', x0=xt - 3, w=330, xr=[0, 178.25792]))
    text('%s, %.0f M' % (w, sum(ms) / 1e6), x + 12, y, SM, INK, False, 'LEFT', 'CENTER')
yt = ys + 60 + 4 * 58 + 4
text('M: million weights', xt, yt, SM, DARK, False, 'LEFT', 'CENTER')
assert T['matrix_steps_one_after_another'] == 4 * 64 + 1
yt = yend + 48
text('%.2f billion parameters in the blocks, %.2f in embedding and' % (wp['language_B'], wp['embedding_head_B']), 60, yt, SM, DARK, False, 'LEFT', 'CENTER')
text('head (whitepaper, p. %d); shapes of the matrices: Part III' % fm['page'], 60, yt + 54, SM, DARK, False, 'LEFT', 'CENTER')

# ================================================================== (b) one matrix
C.panel_letter('b', 1250, 36, 'One matrix: groups of 128 weights')
f = [m for m in D['matrices'] if m['matrix'] == 'FFN up'][0]
mx, my, mh = 1330, 190, 470
mw = mh * f['inputs'] / f['outputs']
rect(mx, my, mw, mh, LINC, z=1)
yr = my + 150
rect(mx, yr - 3, mw, 6, INK, z=1.4)
text('%s inputs' % num(f['inputs']), mx - 60, my - 34, SM, INK, False, 'LEFT', 'CENTER')
text('%s outputs' % num(f['outputs']), mx - 26, my + mh / 2, SM, INK, False, 'CENTER', 'CENTER', rot=90)
GN = f['inputs'] // int(fm['group'])
sx, sy, gw = 1580, 214, 760.0 / GN
for x_, y_ in ((sx, sy), (sx, sy + 40)):
    line([(mx + mw, yr), (x_ - 4, y_)], LW['thin'], COL['light'], z=0.6, check=False)
for k in range(GN):
    rect(sx + k * gw + 1.5, sy, gw - 3, 40, DARK if k == 6 else LINC, z=1)
text('one row: %d weight groups' % GN, sx, sy - 34, SM, INK, True, 'LEFT', 'CENTER')
q, gy = 17.0, 356
gx = sx
for a, b in (((sx + 6 * gw, sy + 40), (gx, gy - 6)), ((sx + 7 * gw, sy + 40), (gx + 32 * q, gy - 6))):
    line([a, b], LW['thin'], COL['light'], z=0.6, check=False)
rnd = random.Random(8)                                                                # an example; a third of zeros is Part III's assumption
trits = [[(1, -1, 0)[rnd.randrange(3)] for _ in range(32)] for _ in range(4)]
for r in range(4):
    for c in range(32):
        rect(gx + c * q + 1, gy + r * q + 1, q - 2, q - 2, {1: COL['plus'], -1: COL['minus'], 0: COL['light']}[trits[r][c]], z=1)
line(C.rect_pts(gx + 32 * q + 26, gy + 2, 4 * q + 90, 4 * q - 4, 8), 4, INK, 1.2, closed=True, check=False)
text('scale', gx + 32 * q + 26 + (4 * q + 90) / 2, gy + 2 * q + 1, SM, INK, True, 'CENTER', 'CENTER', z=6)
yy = gy + 4 * q + 40
C.trit_chip(gx + 42, yy + 6, 1); C.trit_chip(gx + 142, yy + 6, -1); C.trit_chip(gx + 242, yy + 6, 0)
text('and one %d-bit scale' % fm['scale_bits'], gx + 306, yy + 6, SM, INK, False, 'LEFT', 'CENTER')
yy += 72
for c in range(32):
    rect(gx + c * q + 1, yy, q - 2, 2 * q - 2, C.tint(COL['clock'], 0.35), z=1)
rect(gx + 32 * q + 26, yy, 4 * q + 90, 2 * q + 10, COL['white'], z=1, r=8)
line(C.rect_pts(gx + 32 * q + 26, yy, 4 * q + 90, 2 * q + 10, 8), LW['thin'], COL['clock'], 1.2, closed=True, check=False)
text('scale', gx + 32 * q + 26 + (4 * q + 90) / 2, yy + q + 5, SM, COL['clock'], True, 'CENTER', 'CENTER', z=6)
text('32 activations of 8 bits (assumed)', gx, yy + 2 * q + 34, SM, COL['clock'], False, 'LEFT', 'CENTER')
yy += 2 * q + 34 + 56
yy = my + mh + 58
text('Drawn: one of the two matrices of feed-forward in (Part III).', 1250, yy, SM, INK, False, 'LEFT', 'CENTER')
text('%.2f bits per weight, %.2f GB in all (whitepaper, p. %d).' % (fm['bits_per_weight'], fm['file_GB'], fm['page']), 1250, yy + 56, SM, INK, False, 'LEFT', 'CENTER')
assert round(T['activation_blocks_times_rows'] / 1e6) == 800 and round(T['weight_groups_of_128'] / 1e6) == 200
text('For every token: 800 million sums of 32 products,', 1250, yy + 112, SM, INK, False, 'LEFT', 'CENTER')
text('200 million group scales.', 1250, yy + 168, SM, INK, False, 'LEFT', 'CENTER')

# ================================================================== (c) one multiply-accumulate
YC = yt + 54 + 56
C.panel_letter('c', 60, YC, 'One multiply-accumulate, and how a ternary cell does it')
a_, w_ = 77, -1                                                                       # an example
code = (a_ + 255) // 2
assert 2 * code - 255 == a_
signs = [1 if (code >> (7 - k)) & 1 else -1 for k in range(8)]
assert sum(s * 2 ** (7 - k) for k, s in enumerate(signs)) == a_
y = YC + 190
text('weight', 60 + 62, y - 74, SM, INK, False, 'CENTER', 'CENTER')
C.trit_chip(60 + 62, y, w_, 100, 72)
text('\u00d7', 212, y, FS['title'], INK, True, 'CENTER', 'CENTER')
rect(262, y - 36, 130, 72, C.tint(COL['clock'], 0.35), z=1, r=10)
text('%d' % a_, 327, y + 1, SM, INK, True, 'CENTER', 'CENTER', z=6)
text('activation', 327, y - 74, SM, INK, False, 'CENTER', 'CENTER')
text('=', 440, y, FS['title'], INK, True, 'CENTER', 'CENTER')
text(C.minus('%d' % (w_ * a_)), 480, y, FS['title'], INK, True, 'LEFT', 'CENTER')
text('added over the', 60, y + 92, SM, INK, False, 'LEFT', 'CENTER')
text('%s inputs of a row' % num(f['inputs']), 60, y + 146, SM, INK, False, 'LEFT', 'CENTER')
X8 = [1010 + k * 134 for k in range(8)]
yw, yr2, yp = YC + 146, YC + 262, YC + 356
text('in eight slots:', 660, YC + 146 - 28, SM, INK, True, 'LEFT', 'CENTER')
text('the burst', 660, YC + 146 + 28, SM, COL['clock'], False, 'LEFT', 'CENTER')
text('read of the cell', 660, yr2, SM, INK, False, 'LEFT', 'CENTER')
text('place', 660, yp, SM, INK, False, 'LEFT', 'CENTER')
for k, (xc, s) in enumerate(zip(X8, signs)):
    C.wave(xc - 48, yw + 4, 96, 34, 2.0, s, COL['clock'], width=5, env=lambda u: C.win_env(u, 0, 1, 0.12), axis=True)
    C.sign_mark(xc, yw - 56, s, r=17)
    C.trit_chip(xc, yr2, w_ * s, 84, 58)
    text('\u00d7 %d' % 2 ** (7 - k), xc, yp, SM, INK, False, 'CENTER', 'CENTER')
xe = X8[-1] + 74
text('= %s' % C.minus(w_ * a_), xe, yp, SM, INK, True, 'LEFT', 'CENTER')
assert sum(w_ * s * 2 ** (7 - k) for k, s in enumerate(signs)) == w_ * a_
text('The weight stays on the gates; the sign of the burst is one bit of the activation (%d = 128 \u2212 64 + 32 \u2212 16 \u2212 8 + 4 + 2 \u2212 1).' % a_, 60, yp + 72, SM, DARK, False, 'LEFT', 'CENTER')
assert [s * 2 ** (7 - k) for k, s in enumerate(signs)] == [128, -64, 32, -16, -8, 4, 2, -1]

# ================================================================== (d) where the bytes move
YD = yp + 72 + 50
C.panel_letter('d', 60, YD, 'One token: %.1f billion products, and the bytes that move (32 k of context)' % (T['ternary_macs_per_token'] / 1e9))
q32 = D['traffic'][1]
assert q32['context'] == '32k'
G = 21.0                                                                              # units per GB: the width of every band is to scale
ym = YD + 290
BANDS = (('weights', DARK, None), ('state', DARK, '/'), ('KV', COL['light'], None))


def memory(x, h):
    rect(x, ym - h / 2, 200, h, COL['mem'], z=1, r=14)
    text('memory', x + 100, ym, SM, COL['white'], True, 'CENTER', 'CENTER', z=6)


def bands(xa, xb, parts, label_x):
    tot = sum(q32[p] for p, _, _ in parts) * G + 10 * (len(parts) - 1)
    y = ym - tot / 2
    out = {}
    for p, col, pat in parts:
        h = q32[p] * G
        C.pbar(xa, y, xb - xa - 26, h, col, pat, z=1, edge=DARK, lw=2.0)
        C.poly([(xb - 26, y + h / 2 - max(h / 2, 9) - 5), (xb, y + h / 2), (xb - 26, y + h / 2 + max(h / 2, 9) + 5)], col if col != COL['light'] else GREY, 1.3, 'head')
        C.note_mark('bands', p, q32[p], xa, y + h, 'h', dict(name='d', G=G, y=y))
        out[p] = y + h / 2
        y += h + 10
    return out


text('on a graphics processor (and with swapped weights)', 60, YD + 118, SM, INK, True, 'LEFT', 'CENTER')
memory(60, 230)
b1 = bands(264, 760, BANDS, 0)
rect(764, ym - 115, 290, 230, COL['pale'], z=1, r=14); line(C.rect_pts(764, ym - 115, 290, 230, 14), LW['thin'], INK, 1.2, closed=True, check=False)
text('graphics', 909, ym - 28, SM, INK, True, 'CENTER', 'CENTER'); text('processor', 909, ym + 28, SM, INK, True, 'CENTER', 'CENTER')
text('weights %.2f GB' % q32['weights'], 500, b1['weights'], SM, COL['white'], True, 'CENTER', 'CENTER', z=6)
text('%.1f GB for every token' % q32['all'], 60, ym + 172, SM, INK, True, 'LEFT', 'CENTER')

text('with weights held in the gates', 1250, YD + 118, SM, INK, True, 'LEFT', 'CENTER')
memory(1250, 230)
b2 = bands(1454, 1640, BANDS[1:], 0)
rect(1644, ym - 115, 180, 230, COL['pale'], z=1, r=14); line(C.rect_pts(1644, ym - 115, 180, 230, 14), LW['thin'], INK, 1.2, closed=True, check=False)
text('host', 1734, ym, SM, INK, True, 'CENTER', 'CENTER')
rect(2110, ym - 115, 230, 230, COL['pale'], z=1, r=14); line(C.rect_pts(2110, ym - 115, 230, 230, 14), LW['thin'], INK, 1.2, closed=True, check=False)
text('units:', 2225, ym - 56, SM, INK, True, 'CENTER', 'CENTER')
text('%.1f billion' % (D['unit']['cells'] / 1e9), 2225, ym, SM, INK, False, 'CENTER', 'CENTER'); text('cells', 2225, ym + 54, SM, INK, False, 'CENTER', 'CENTER')
C.arrow((1828, ym - 24), (2106, ym - 24), LW['thin'], COL['clock'], head=22, z=1.4)
C.arrow((2106, ym + 36), (1828, ym + 36), LW['thin'], INK, head=22, z=1.4)
text('activations', 1966, ym - 108, SM, COL['clock'], False, 'CENTER', 'CENTER')
text('%.1f MB' % D['activations_MB'], 1966, ym - 54, SM, COL['clock'], False, 'CENTER', 'CENTER')
text('sums', 1966, ym + 68, SM, INK, False, 'CENTER', 'CENTER')
text('%.1f GB for every token; %.2f GB stay' % (q32['held'], q32['weights']), 1250, ym + 172, SM, INK, True, 'LEFT', 'CENTER')
yl = ym + 240
x = 60
text('Bands to scale:', x, yl, SM, INK, False, 'LEFT', 'CENTER')
x += C.advance('Bands to scale:', SM) + 30
for (p, col, pat), w in zip(BANDS, ('weights', 'recurrent state %.2f GB' % q32['state'], 'KV cache %.2f GB (16-bit numbers: assumed)' % q32['KV'])):
    C.pbar(x, yl - 18, 50, 36, col, pat, edge=DARK)
    text(w, x + 64, yl, SM, INK, False, 'LEFT', 'CENTER')
    x += 64 + C.advance(w, SM) + 44

# the shares at three lengths of context
ys = yl + 84
text('Share of the bytes', 60, ys, SM, INK, True, 'LEFT', 'CENTER')
text('of one token:', 60, ys + 54, SM, INK, True, 'LEFT', 'CENTER')
LX, LW3 = 560, 520
for i, q in enumerate(D['traffic']):
    x = LX + i * 610
    text('context %s' % q['context'].replace('k', ' k'), x, ys - 6, SM, INK, False, 'LEFT', 'CENTER')
    xx = x
    for p, col, pat in BANDS:
        w = q[p] / q['all'] * LW3
        C.pbar(xx, ys + 30, w, 50, col, pat, z=1, edge=DARK if w > 6 else None, lw=2.0)
        C.note_mark('shares %s' % q['context'], p, q[p] / q['all'], xx + w, ys + 55, 'x', dict(name='share', x0=xx, w=LW3, xr=[0, 1]))
        lab = '%.0f %%' % (100 * q[p] / q['all'])
        if p == 'weights':
            text(lab, xx + w / 2, ys + 56, SM, COL['white'], True, 'CENTER', 'CENTER', z=6)
        elif p == 'KV' and w > 120:
            text(lab, xx + w / 2, ys + 56, SM, INK, True, 'CENTER', 'CENTER', z=6)
        elif p == 'KV':
            text('KV cache %s' % lab, x + LW3, ys - 6, SM, INK, False, 'RIGHT', 'CENTER')
        xx += w
print('FC8 F2: (a) ends %d, (b) ends %d, (c) %d, (d) %d, bottom %d of %d' % (yt + 54, yy + 168, YC, YD, ys + 90, Hd))
C.finish('F2')
