import json,re,collections,os
F=json.load(open('/tmp/F.json'))
J={t['name']:t for t in json.load(open('/tmp/ct.json'))['tests']}
S={n for n in re.findall(r'^\s+\d+ - (\S+) \(',open('/home/user/w/bs_ctest.log').read(),re.M)}
R='/home/user/w/t16_d/src/'
lack_o={'tests/fixtures/live_tail_custody.nl','tests/integration/spec_snapshots/live_tail_custody.nl','tests/p965/sources/continuation.nl','tests/p2199/fixtures/LT-same-true.nl','tests/p2199/fixtures/LT-same-false.nl'}
dep=[x.split('\t') for x in open('/home/user/w/i16/dependents.tsv').read().splitlines()[1:]]
lack_in=[d for d in dep if d[0]!='原本' and '不足' in d[2]]
K=collections.defaultdict(list)
for n in F:
    c=J[n].get('command',[])
    nl=[x.replace(R,'') for x in c if x.endswith('.nl')]
    py=[x.replace(R,'') for x in c if x.endswith('.py')]
    exe=os.path.basename(c[0]) if c else '?'
    st='include' if n not in S else 'dep'
    K[(st,py[0] if py else exe)].append((n,nl))
if __name__=='__main__':
    print(len(lack_in));print('\n'.join('  '.join(d[1:4]) for d in lack_in)[:2500])
    for (s,p),v in sorted(K.items()):
        if s=='dep':print(p,len(v),' '.join(n for n,_ in v)[:300],'| nl',sorted({x for _,l in v for x in l})[:4])
