import hashlib, os, sys, difflib
P5 = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'fable-model-dualgate')   # Part V's package (plain form)
S3 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
def h(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:12]
def norm(p):
    return open(p, 'rb').read().replace(b'\r\n', b'\n')
for name, mine, theirs in [('first code', os.path.join(S3, 'gain', 'code', 'ha'), os.path.join(P5, 'ha')),
                           ('first code ref', os.path.join(S3, 'gain', 'code', 'ref'), os.path.join(P5, 'ref')),
                           ('second code', os.path.join(S3, 'phase', 'code'), os.path.join(P5, 'va')),
                           ('second code ref', os.path.join(S3, 'phase', 'code'), os.path.join(P5, 'ref'))]:
    print('=====', name)
    same = diff = eol = 0
    for f in sorted(os.listdir(theirs)):
        a = os.path.join(mine, f); b = os.path.join(theirs, f)
        if not os.path.isfile(b) or not os.path.isfile(a):
            continue
        if h(a) == h(b):
            same += 1
        elif norm(a) == norm(b):
            eol += 1; print('  line ends only:', f)
        else:
            diff += 1
            la = norm(a).decode('utf-8', 'replace').split('\n'); lb = norm(b).decode('utf-8', 'replace').split('\n')
            d = [l for l in difflib.unified_diff(lb, la, 'part5', 'study3', lineterm='', n=0)]
            add = sum(1 for l in d if l.startswith('+') and not l.startswith('+++')); rem = sum(1 for l in d if l.startswith('-') and not l.startswith('---'))
            print(f'  DIFFERENT: {f}  (+{add} / -{rem} lines)')
            if f.endswith('.py'):
                for l in d[:60]:
                    print('      ' + l[:170])
    print(f'  identical {same}, line ends only {eol}, different {diff}')
