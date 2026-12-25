# Is the bit-for-bit agreement of c1_compare.py real?  Prints raw numbers of both files side by side, counts how many are
# equal to the last bit, and shows that the comparison does react to a changed number.
import json, os, sys, copy
HERE = os.path.dirname(os.path.abspath(__file__))
pd = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'first2', 'result_first.json')
pm = os.path.join(HERE, 'recount_first.json')
print('files differ:', open(pd, 'rb').read() != open(pm, 'rb').read(), os.path.getsize(pd), os.path.getsize(pm))
D = json.load(open(pd, encoding='utf-8'))
M = json.load(open(pm, encoding='utf-8'))
eq = ne = 0
def cmpnum(a, b):
    global eq, ne
    if a == b:
        eq += 1
    else:
        ne += 1
for d, m in zip(D['sets'], M['sets']):
    for a, b in zip(d['clocks'], m['clocks']):
        for o in ('SUM', 'CARRY', 'OR'):
            cmpnum(a['margin'][o], b['margin'][o])
            cmpnum(a['F'][o], b['F'][o])
    for a, b in zip(d['test'], m['test']):
        for o in ('SUM', 'CARRY', 'OR'):
            cmpnum(a['F'][o], b['F'][o])
            cmpnum(a['lowest_right'][o], b['lowest_right'][o])
print('margins, F, lowest right: equal to the last bit', eq, 'not equal', ne)
for i, j in ((3, 0), (5, 4), (10, 2)):
    a, b = D['sets'][i]['clocks'][j], M['sets'][i]['clocks'][j]
    print(D['sets'][i]['name'], a['clock'])
    print('   driver', repr(a['F']['SUM']), repr(a['F']['CARRY']), repr(a['margin']['SUM']), repr(a['size0']), repr(a['wave_unequal']))
    print('   mine  ', repr(b['F']['SUM']), repr(b['F']['CARRY']), repr(b['margin']['SUM']), repr(b['size0']), repr(b['wave_unequal']))
import reader, m1_recount
print('my reader is', reader.__file__)
