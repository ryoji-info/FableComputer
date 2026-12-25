# The wrong outputs of the sets of test rows with at most 5 wrong outputs, one by one, from recount_first_details.json, and the lowest right
# outputs of the sets with thermal noise that show no wrong output.  Level: signed distance from the threshold in units of the margin (1 = the level
# without noise at the threshold's nearest slot, 0 = the threshold, below 0 = wrong).
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
M = json.load(open(os.path.join(HERE, 'recount_first.json'), encoding='utf-8'))
X = json.load(open(os.path.join(HERE, 'recount_first_details.json'), encoding='utf-8'))
log = []


def say(s):
    log.append(s)
    print(s)


for m, x in zip(M['sets'], X['sets']):
    for t, d in zip(m['test'], x['test']):
        n = sum(t['wrong'].values())
        assert n == len(d['wrong_list'])
        if 0 < n <= 5:
            say('%s x%g: %d wrong of %d slots' % (x['name'], t['noise_scale'], n, t['slots']))
            for w in d['wrong_list']:
                say('     pair %2d slot %2d inputs (%d,%d) %-5s level %+.4f' % (w['pair'], w['slot'], w['a'], w['b'], w['output'], w['level']))
say('')
say('thermal noise, no wrong output: lowest right level SUM / CARRY / OR')
for m, x in zip(M['sets'], X['sets']):
    for t in m['test']:
        if t['noise_scale'] == 1 and not any(t['wrong'].values()):
            say('     %-28s %.4f / %.4f / %.4f' % ((x['name'],) + tuple(t['lowest_right'][o] for o in ('SUM', 'CARRY', 'OR'))))
say('')
say('slots with any wrong output at thermal noise (a slot can have more than one):')
for m, x in zip(M['sets'], X['sets']):
    for t, d in zip(m['test'], x['test']):
        if t['noise_scale'] == 1 and any(t['wrong'].values()):
            s = {(w['pair'], w['slot']) for w in d['wrong_list']}
            say('     %-28s %d of %d' % (x['name'], len(s), t['slots']))
open(os.path.join(HERE, 'c6_few_wrong.log'), 'w', encoding='utf-8', newline='\n').write('\n'.join(log) + '\n')
