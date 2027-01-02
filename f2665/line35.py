"""段3の合格の線（#2596）を、道具で当てる。基準が断り、候補が受理した本を、1本ずつ次へ分ける。
usage: line35.py 基準のnewlangc 候補のnewlangc 集合…      （集合は stage35.py と同じ。go(c: bool) を持つ本は main から呼ぶ）
 0 意味・対象外・内部の断りだった（1本でも出たら止める）
 1 書換え（来ない腕を消す：deadarm35.py）をした物を、基準が受理した
 2 全部の入力で動いた：確保の失敗を1つずつ起こし、c を両方試し、ASan・UBSan・要素の範囲の確かめ（自前）の報告が0。
   しかも、全部の関数がCに出て、Cの中の全部の関数呼出しが動いた
 × どれも付かない（本体を開く側へ回す）
最後に、前提を1つずつ破った対の例（premise35 rights neg hand35 の悪）を候補が1本でも受理したら『不合格』と出す。
ASan と UBSan だけでは足りない：短い配列の 250 番目を読むと、見張りの帯を飛び越えて、報告が出ない。"""
import sys,os,re,json,gzip,glob,subprocess,collections,tempfile
from concurrent.futures import ThreadPoolExecutor
A,B=sys.argv[1:3]; SETS=sys.argv[3:]; sys.argv=['x',B]; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import stage35,deadarm35; from refusal35 import kind
CK='''#include <stdio.h>
#include <stdlib.h>
static size_t nl_ck(size_t i, size_t n) { if (i >= n) { fprintf(stderr, "out of range\\n"); exit(77); } return i; }
static int nl_left = -1;
static int nl_no(void) { if (nl_left == 0) return 1; if (nl_left > 0) --nl_left; return 0; }
static void *nl_m(size_t n) { return nl_no() ? 0 : malloc(n); }
static void *nl_c(size_t a, size_t b) { return nl_no() ? 0 : calloc(a, b); }
__attribute__((constructor)) static void nl_i(void) { const char *e = getenv("LEFT"); if (e) nl_left = atoi(e); }
#define malloc nl_m
#define calloc nl_c
'''
def check(k,p): q=subprocess.run([k,'/dev/stdin'],input=p,capture_output=True,text=True); return q.returncode,q.stdout,q.stderr.split('\n')[0]
def callable_main(p):
    a='c: bool' in p and re.search(r'fn go\(([^)]*)\)',p)
    if not a or 'fn main() -> unit { unit }' not in p: return p
    T=[[]]
    for x in a[1].split(', '):
        t=x.split(': ')[1]; V={'bool':['true','false']}.get(t,[f'{t}({v})' for v in (0,1,3,7)]); T=[q+[v] for q in T for v in V]
    return p.replace('fn main() -> unit { unit }','fn main() -> unit { '+' '.join(f'let a{i} = go({", ".join(q)});' for i,q in enumerate(T))+' unit }')
def prune(p):   # go と main から届かない関数は、先に消す（動かせない物は、証拠を作れない）
    L=p.split('\n'); F={m[1]:i for i,l in enumerate(L) for m in [re.match(r'(?:export\(c\) )?fn (\w+)\(',l)] if m and l.rstrip().endswith('}')}
    S=set(); T=[f for f in('go','main') if f in F]
    while T:
        f=T.pop()
        if f not in S: S.add(f); T+=[g for g in F if g!=f and re.search(r'\b'+g+r'\(',L[F[f]].split('{',1)[1])]
    return '\n'.join(l for i,l in enumerate(L) if i not in {F[f] for f in F if f not in S}) if 'go' in F else p
def run(p,c):
    i=[m.end() for m in re.finditer(r'^#include.*\n',c,re.M)][-1]; spans=len(re.findall(r'const nl_span_\d+ = (?!\{)',c))
    c,n=re.subn(r'(\*const nl_span_\d+ = )(\w+)\.data \+ (\w+);',r'\1\2.data + nl_ck(\3, \2.length);',c)
    c,m=re.subn(r'\{ (\w+_2) \? (\w+)\.data \+ (\w+) : NULL,',r'{ \1 ? \2.data + (nl_ck(\3, \2.length), nl_ck(\1 - 1, \2.length - \3), \3) : NULL,',c)
    if n!=spans or m!=len(re.findall(r'_2 \? ',c)): return '要素の範囲を見られない所がある'
    c=c[:i]+CK+c[i:]; fs=set(re.findall(r'\bfn (\w+)\(',p)); out=set(re.findall(r'^static .*\b(nl_fn_\d+)\([^;]*$',c,re.M))
    with tempfile.TemporaryDirectory() as d:
        open(d+'/x.c','w').write(c); g=subprocess.run(['gcc-14','-w','-O0','-g','--coverage','-fsanitize=address,undefined','-fno-sanitize-recover','x.c','-o','x'],capture_output=True,cwd=d)
        if g.returncode: return 'Cが組めない'
        for l in range(-1,12 if 'try_' in p else 0):
            try: q=subprocess.run(['./x'],capture_output=True,cwd=d,timeout=20,env={**os.environ,'LEFT':str(l)}).returncode
            except subprocess.TimeoutExpired: return '終わらない'
            if q: return '範囲の外' if q==77 else 'ASanかUBSanの報告'
        if len(out)<len(fs): return '動いていない関数がある'
        subprocess.run(['gcov-14','--json-format','x.gcda'],cwd=d,capture_output=True); H={}
        for l in json.load(gzip.open(glob.glob(d+'/*.gcov.json.gz')[0]))['files'][0]['lines']: H[l['line_number']]=max(H.get(l['line_number'],0),l['count'])
        if any(re.search(r'\bnl_fn_\d+\(',t) and not t.startswith('static') and not H.get(i) for i,t in enumerate(c.split('\n'),1)): return '動いていない呼出しがある'
    return None
def one(t):
    t=(t[0],prune(t[1]))
    a=check(A,t[1])
    if not a[0]: return None
    p=callable_main(t[1]); b=check(B,p)
    if b[0]: return None
    m=re.search(r'error\((\w+)\)\[([A-Z0-9-]+)',a[2]); k=kind(m[2],m[1]) if m else '内部'; w=f'{k} {m[2] if m else a[2][:40]}'
    if k in('意味','対象外','内部'): return t[0],'0 止める',w,None
    r=deadarm35.rewrite(t[1])
    if r!=t[1] and not check(A,r)[0]: return t[0],'1 書換えが通る',w,None
    y=run(p,b[1]); return t[0],'× 本体を開く側' if y else '2 動かして正しい',w,y
if __name__=='__main__':
    C=collections.Counter(); X={}; n=0
    for s in SETS:
        P=stage35.load(s); n+=len(P)
        with ThreadPoolExecutor(4) as e:
            for x in e.map(one,P):
                if x: C[x[1:]]+=1; X.setdefault(x[1:],[]).append(x[0])
    print(n,'本のうち新しく通った物',sum(C.values()))
    for k,v in sorted(C.items(),key=lambda z:(z[0][0],-z[1])): print('  ',v,*k,X[k][:5])
    bad=[t for w in('premise','rights','neg','py:hand35') for t in stage35.load(w) if '悪' in t[0].split('/')]
    with ThreadPoolExecutor(4) as e: L=[t[0] for t,r in zip(bad,e.map(lambda t:check(B,t[1])[0],bad)) if not r]
    print('前提を破った対の例',len(bad),'本のうち、候補が受理した物',len(L),'→ 不合格' if L else '',L[:6])
