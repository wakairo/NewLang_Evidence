"""PR 2622 の約束の記録と、広い探し方で作った要約（PR 2623 の told_wide）の組合せ。python3 widepromise.py worktree newlangc…
約束に頼る関数の中に、広い探し方でだけ通るくり返し（PIE）を足す。頼る関数を呼ぶ所の行数を文面から数え、記録と比べる。PIE の有無で行の数が同じか、版どうしで記録が1字も違わないかも見る"""
import sys,re,subprocess,tempfile
T=sys.argv[1]; ns={}
exec(open(T+'/tests/p2557/unchecked.py').read().split('# The number of `unchecked`')[0].replace('newlangc, cc, sanitizer, *others = sys.argv[1:]','newlangc=cc=sanitizer="none"; others=[]'),ns)
program,lent,P,R,STABLE,COUNT=[ns[x] for x in 'program lent P R STABLE COUNT'.split()]
NEXT='fn next(n: usize, from: usize) -> usize { loop (i = from) { if (i < n && i % usize(3) != usize(0)) { continue(i + usize(1)); } else { break i; } } }\n'
PIE='let pieces = loop (at = usize(0), k = usize(0)) { let t = next(m, at); if (t < m) { continue(t + usize(1), k + usize(1)); } else { break k; } }; '
# リンクも ptr も受け取らない関数だけが、要約で呼ばれる。頼る関数 work は、中でノードを作り、終わっているかもしれない p を引き受ける
def forms(X,Y):
    t=program(NEXT,P+lent(R+'read(r@k)'),ended=True).replace('fn work(n: usize) -> unit {','fn work(n: usize, m: usize) -> unit { '+X)
    t=t[:t.index('fn main()')]; M='fn main() -> unit { %s unit }\n'
    mid='fn mid(n: usize, m: usize) -> usize { '+Y+'work(n, m); m }\n'
    yield '1段',t+M%'work(usize(1), usize(7));',1
    yield '2回',t+M%'work(usize(1), usize(7)); work(usize(0), usize(7));',2
    yield '2段',t+mid+M%'let j = mid(usize(1), usize(7));',2
    yield '2段 枝',t+mid.replace('work(n, m); m','if (n < usize(5)) { work(n, m); } else { unit }; m')+M%'let j = mid(usize(1), usize(7)); work(usize(1), usize(7));',3
    yield '3段',t+mid+'fn top(n: usize, m: usize) -> usize { '+Y+'let u = mid(n, m); mid(n, m) }\n'+M%'let j = top(usize(1), usize(7));',4
    yield 'くり返しの中',t+'fn mid(n: usize, m: usize) -> usize { '+Y+'loop (z = usize(0)) { if (z < usize(3)) { work(n, m); continue(z + usize(1)); } else { break z; } } }\n'+M%'let j = mid(usize(1), usize(7));',2
    yield '頼らない関数もある',t+'fn free1(n: usize, m: usize) -> usize { '+Y+'n }\n'+M%'let j = free1(usize(1), usize(7)); work(usize(1), usize(7));',1
    yield '使わない関数',t+mid+M%'work(usize(1), usize(7));',1   # C に無い関数の呼出しは出ない
def run(k,t):
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as h:
        h.write(t); h.flush(); q=subprocess.run([k,h.name],capture_output=True,text=True); a=subprocess.run([k,'--audit-summaries',h.name],capture_output=True,text=True)
    w=re.search(r'"told_wide":(\d+)',a.stdout); return q.returncode,sorted(re.findall(r'/\* unchecked .*?\*/',q.stdout)),(q.stderr.split('error')[-1][:120] if q.returncode else ''),int(w[1]) if w else 0
bad=0; n=0; wide=0
for X in ('',PIE):
    for Y in ('',PIE):
        for name,t,calls in forms(X,Y):
            A=[run(k,t) for k in sys.argv[2:]]; rec=A[0][1]; n+=1; wide+=A[0][3]>0
            rel=sum('relies' in x for x in rec); v=sum('vouches' in x for x in rec)
            e=[]
            if any(a[0] for a in A): e.append('断る '+A[0][2])
            elif any(a[1]!=rec for a in A): e.append('版で記録が違う')
            elif v!=1 or rel!=calls: e.append(f'記録 {v},{rel}、文面では 1,{calls}')
            if e: bad+=1; print(name,bool(X),bool(Y),*e)
print(n,'本 合わない',bad,'広い要約で呼んだ物',wide)
