#!/usr/bin/env python3
"""rest.py HIDDEN [NORMAL] [--all] -- the 416 right programs that the version without bodies refused at main 5c39e197 (#2596).
HIDDEN: newlangc that gives no body of another function. NORMAL: the same source without that patch; every program must stay accepted there.
Counts what is still refused, by row of Track M's table. The set is fixed: nothing is added or taken away. `t/` 351 of Track T, `repo/` 65 of the repository.
--unpack DIR writes the programs and stops."""
import sys,tarfile,tempfile,pathlib,subprocess,hashlib,collections
from concurrent.futures import ThreadPoolExecutor
H=pathlib.Path(__file__).parent; A=sys.argv[1:]; al='--all' in A; A=[a for a in A if a!='--all']
L=[l.split('\t') for l in (H/'rest-LIST.tsv').read_text().split('\n')[1:] if l]
def out(d):
    tarfile.open(H/'rest.tar.xz').extractall(d,filter='data')
    for l in L: assert hashlib.sha256((pathlib.Path(d)/l[0]).read_bytes()).hexdigest()==l[6],l[0]
if A[0]=='--unpack': out(A[1]); print(len(L),'programs in',A[1]); sys.exit()
with tempfile.TemporaryDirectory() as d:
    out(d); ck=lambda v,f:subprocess.run([v,'--check',f'{d}/{f}'],capture_output=True,text=True,timeout=120).returncode
    with ThreadPoolExecutor(4) as x:
        R=list(x.map(lambda l:ck(A[0],l[0]),L)); N=list(x.map(lambda l:ck(A[1],l[0]),L)) if A[1:] else None
for p in('t/','repo/'):
    C=collections.Counter(); O=collections.Counter()
    for l,r in zip(L,R):
        if l[0].startswith(p): C[l[1]]+=1; O[l[1]]+=r!=0
    print(p,f'refused {sum(O.values())} of {sum(C.values())}:',', '.join(f'[{k}] {O[k]}/{n}' for k,n in C.most_common()))
if al: print(*(f'{r} {l[1]} {l[0]}' for l,r in zip(L,R) if r),sep='\n')
if N:
    lost=[l[0] for l,r in zip(L,N) if r]; print('LOST in the normal version',len(lost),lost[:5]); sys.exit(bool(lost))
