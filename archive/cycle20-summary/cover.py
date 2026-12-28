"""cover.py: verdicts of the fixed set, and how much of it needs no body of a callee (#2596). C is the folder that corpus.py wrote.
  cover.py base COMPILER C OUT.tsv                         verdict, code and seconds of each program
  cover.py run COMPILER C BASE.tsv OUT.tsv [--env "A=1 B=2"] [--closed "A=1 B=none"] [--count REGEX]
--env     how the candidate is run in its normal way (shadow, or summaries with the return to today's check). Reports lost, new, time.
--closed  the same candidate when it may never open a callee's body: a call that its summary does not cover is refused.
--count   lines of the candidate that say that a summary was wrong, such as SUMMARY-WRONG: counted and shown.
THE SHARE is always counted in the same way: of the programs that BASE accepts and in which a function other than main is called (from Pank or, with export(c), from C),
how many --closed accepts. BASE.tsv is fixed (main 64ecc574), so the lower number of the fraction does not move with the candidate.
  --only GROUP,GROUP   --part K/N   part of the set (the numbers of the parts can be added)"""
import sys,subprocess,os,re,time,collections,pathlib,gzip
from concurrent.futures import ThreadPoolExecutor
def ck(c,p,env,count=None):
    b=time.time()
    try: q=subprocess.run([c,'--check',p],capture_output=True,text=True,errors='replace',timeout=300,env=dict(os.environ,**env))
    except subprocess.TimeoutExpired: return 'TIMEOUT',300.,[]
    m=re.search(r'error\(\w+\)\[([A-Z0-9-]+)\]',q.stderr); return ('ok' if not q.returncode else m[1] if m and q.returncode==3 else f'CRASH{q.returncode}'),time.time()-b,[l for l in q.stderr.split('\n') if re.search(count,l)] if count else []
def env(s): return dict(x.split('=',1) for x in s.split())
def main():
    v=sys.argv[1:]; O={}
    for k in('--env','--closed','--count','--only','--part'):
        if k in v: i=v.index(k); O[k]=v[i+1]; del v[i:i+2]
    C=pathlib.Path(v[2]); L=[l.split('\t') for l in open(C/'LIST.tsv').read().splitlines()]
    if '--only' in O: L=[l for l in L if l[0] in O['--only'].split(',')]
    if '--part' in O: k,n=map(int,O['--part'].split('/')); L=L[k-1::n]
    path=lambda l: str(C/l[0]/(l[1]+'.nl'))
    with ThreadPoolExecutor(4) as ex:
        A=list(ex.map(lambda l: ck(v[1],path(l),env(O.get('--env','')),O.get('--count')),L))
        if v[0]=='base': open(v[3],'w').write(''.join(f'{l[0]}\t{l[1]}\t{l[3]}\t{a[0]}\t{a[1]:.2f}\n' for l,a in zip(L,A)))
        else:
            B={(b[0],b[1]):b for b in (l.split('\t') for l in (gzip.open(v[3],'rt') if v[3].endswith('.gz') else open(v[3])).read().splitlines())}; base=[B[l[0],l[1]] for l in L]
            shut=[None]*len(L)
            if '--closed' in O:
                I=[i for i,b in enumerate(base) if b[3]=='ok' and b[2]=='1']
                for i,r in zip(I,ex.map(lambda i: ck(v[1],path(L[i]),env(O['--closed'])),I)): shut[i]=r
    G=collections.OrderedDict()
    for i,l in enumerate(L): G.setdefault(l[0],[]).append(i)
    if v[0]=='base':
        for g,I in G.items(): print(g,len(I),'accepted',sum(A[i][0]=='ok' for i in I),'with calls',sum(A[i][0]=='ok' and L[i][3]=='1' for i in I),f'{sum(A[i][1] for i in I):.0f} s')
        return
    open(v[4],'w').write(''.join(f'{l[0]}\t{l[1]}\t{b[2]}\t{b[3]}\t{a[0]}\t{a[1]:.2f}\t{s[0] if s else "-"}\t{len(a[2])}\n' for l,b,a,s in zip(L,base,A,shut)))
    print('| group | programs | accepted by the base | lost | new | seconds, base and now | called, accepted by the base | without any body | share | wrong summaries |\n|'+' --- |'*10)
    def row(g,I):
        ok=[i for i in I if base[i][3]=='ok']; cal=[i for i in ok if base[i][2]=='1']; sh=sum(bool(shut[i]) and shut[i][0]=='ok' for i in cal)
        print(f'| {g} | {len(I)} | {len(ok)} | {sum(A[i][0]!="ok" for i in ok)} | {sum(A[i][0]=="ok" and base[i][3]!="ok" for i in I)} | {sum(float(base[i][4]) for i in I):.0f}, {sum(A[i][1] for i in I):.0f} | {len(cal)} | '+(f'{sh} | {100*sh/max(1,len(cal)):.1f}%' if '--closed' in O else '- | -')+f' | {sum(len(A[i][2]) for i in I) if "--count" in O else "-"} |')
    for g,I in G.items(): row(g,I)
    row('all',range(len(L)))
    for w,F in(('lost',lambda i: base[i][3]=='ok' and A[i][0]!='ok'),('new',lambda i: base[i][3]!='ok' and A[i][0]=='ok')):
        X=[i for i in range(len(L)) if F(i)]; print(w+':',collections.Counter(A[i][0] if w=='lost' else base[i][3] for i in X).most_common(6),[f'{L[i][0]}/{L[i][1]}' for i in X[:6]])
    if '--closed' in O: print('refused without a body:',collections.Counter(s[0] for s in shut if s and s[0]!='ok').most_common(8))
    for i,a in enumerate(A):
        for l in a[2][:1]: print('WRONG',f'{L[i][0]}/{L[i][1]}',l[:200])
if __name__=='__main__': main()
