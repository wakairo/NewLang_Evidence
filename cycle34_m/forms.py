"""§18.1e の3形（腕の中で作る・変える・組み直す）の正しい例と負例（#2657、第34回、M）。
使い方: forms.py NEWLANGC [--run]   --check とCの生成、--run で ASan/UBSan の実行（確保の失敗を含む）。
K=ptr の持ち主 O。a は 1、b は 2。go(p) が見るのは結果の v。"""
import subprocess,sys,re,tempfile,os
N=sys.argv[1]; RUN='--run' in sys.argv; D=tempfile.mkdtemp(); CC=os.environ.get('CC','gcc-14')
PRE='''struct Node { next: Option<ptr<Node>>, v: u8 }
struct O { at: ptr<Node>, mem: Allocation, life: LifetimeDomain }
sum T { X, Y }
fn mk(g: OneBacking, v: u8) -> O { let OneBacking { allocation: al, raw: rw } = g; let se = into_slot<Node>(rw); let li = lifetime_domain(); let pt = loan_read(li) { |s| initialize(se, Node { next: Option<ptr<Node>>::None, v: v }, s) }; O { at: pt, mem: al, life: li } }
fn fin(o: O) -> u8 { let O { at, mem, life } = o; let v = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); read(r@v) }; let e = loan_exclusive_read(life) { |z| destroy(at, z) }; let r = erase_slot<Node>(e); finalize_domain(life); deallocate(mem, r); v }
'''
OPEN='let O { at, mem, life } = a; '
SET=OPEN+'loan_read(life) { |s| let w = ref_from_ptr(write, at, s); store(w@v, u8(%s)) }; '
PUT='O { at: at, mem: mem, life: life }'
AGAIN=OPEN+'let e = loan_exclusive_read(life) { |z| destroy(at, z) }; let n = loan_read(life) { |s| initialize(e, Node { next: Option<ptr<Node>>::None, v: u8(7) }, s) }; '
NEW='match try_allocate_one<Node>() { None => { let x = fin(a); b }, Some(g) => { let x = fin(a); let y = fin(b); mk(g, u8(9)) }, }'
ELSE='let x = fin(a); b'
# 名前: (腕Aの中身, 腕Bの中身, 合流の後, 前に置く文)
USE='let m = u8(1); fin(k)'
ARMS={'そのまま':'let x = fin(b); a','変える':'let x = fin(b); '+SET%'5'+PUT,'組み直す':'let x = fin(b); '+OPEN+PUT,'作り直す':'let x = fin(b); '+AGAIN+'O { at: n, mem: mem, life: life }','作る':NEW}
def join(j,A,B):
    if j=='if': return f'if (p) {{ {A} }} else {{ {B} }}'
    if j=='match': return f'match (p) {{}}' if 0 else f'match t {{ X => {{ {A} }}, Y => {{ {B} }}, }}'
    if j=='break': return f'loop (i = u8(0)) {{ if (p) {{ break {{ {A} }}; }} else {{ break {{ {B} }}; }} }}'
def prog(j,A,B,after,before=''):
    pre=PRE; t='let t = if (p) { T::X } else { T::Y }; ' if j=='match' else ''
    if j in('fn','return'):
        body=join('if',A,B) if j=='fn' else f'if (p) {{ return {{ {A} }}; }} else {{ unit }}; {B}'
        pre+=f'fn ch(a: O, b: O, p: bool) -> O {{ {body} }}\n'; sel='ch(a, b, p)'
    else: sel=join(j,A,B)
    return pre+f'''export(c) fn go(p: bool) -> u8 {{ match try_allocate_one<Node>() {{ None => {{ u8(0) }}, Some(g1) => {{ let a = mk(g1, u8(1)); match try_allocate_one<Node>() {{ None => {{ fin(a) }}, Some(g2) => {{ let b = mk(g2, u8(2)); {before}{t}let k = {sel}; {after} }}, }} }}, }} }}
'''
RD='loan_read(life) { |s| let r = ref_from_ptr(read, at, s); read(r@v) }'
CO='let O { at, mem, life } = k; '; END='let e = loan_exclusive_read(life) { |z| destroy(at, z) }; let r = erase_slot<Node>(e); finalize_domain(life); deallocate(mem, r); '
COPY='let O { at: oa, mem: om, life: ol } = a; let a = O { at: oa, mem: om, life: ol }; '
COPY='let O { at: oa, mem: om, life: ol } = a0; let old = oa; let a = O { at: oa, mem: om, life: ol }; '
J=('if','match','break','fn','return')
GOOD={}; BAD={}
for j in J:
    for n,A in ARMS.items(): GOOD[f'{n}/{j}']=prog(j,A,ELSE,USE)
    GOOD[f'両方変える/{j}']=prog(j,'let x = fin(b); '+SET%'5'+PUT,'let x = fin(a); '+(SET%'6').replace('= a;','= b;')+PUT,CO+f'let v = {RD}; let u = v + u8(249); '+END+'u')
    # 誤り
    BAD[f'片方だけの範囲/{j}']=prog(j,'let x = fin(b); '+SET%'5'+PUT,'let x = fin(a); '+(SET%'200').replace('= a;','= b;')+PUT,CO+f'let v = {RD}; let u = v + u8(100); '+END+'u')
    BAD[f'部品を混ぜる/{j}']=prog(j,'let O { at: pa, mem: ma, life: la } = a; let O { at: pb, mem: mb, life: lb } = b; let x = fin(O { at: pa, mem: mb, life: la }); O { at: pb, mem: ma, life: lb }',ELSE,USE)
    BAD[f'Domainを混ぜる/{j}']=prog(j,'let O { at: pa, mem: ma, life: la } = a; let O { at: pb, mem: mb, life: lb } = b; let x = fin(O { at: pa, mem: ma, life: lb }); O { at: pb, mem: mb, life: la }',ELSE,USE)
    BAD[f'終えた根で組む/{j}']=prog(j,'let x = fin(b); '+AGAIN+PUT,ELSE,USE)
    BAD[f'別の新しいDomainで組む/{j}']=prog(j,'let x = fin(b); '+OPEN+'let l2 = lifetime_domain(); finalize_domain(life); O { at: at, mem: mem, life: l2 }',ELSE,USE)
    BAD[f'作って元を忘れる/{j}']=prog(j,NEW.replace('let y = fin(b); ',''),ELSE,USE)
    BAD[f'選ばない方を忘れる/{j}']=prog(j,OPEN+PUT,ELSE,USE)
    BAD[f'2度終える/{j}']=prog(j,ARMS['変える'],ELSE,'let y = fin(k); fin(k)')
    BAD[f'選ぶ前の物を終える/{j}']=prog(j,ARMS['変える'],ELSE,'let y = fin(k); fin(a)')
    BAD[f'終わった相手へのリンク/{j}']=prog(j,'let O { at: q, mem: qm, life: ql } = b; let y = fin(O { at: q, mem: qm, life: ql }); '+OPEN+'loan_read(life) { |s| let w = ref_from_ptr(write, at, s); store(w@next, Option<ptr<Node>>::Some(q)) }; '+PUT,ELSE,CO+'let v = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); match read(r@next) { None => { u8(0) }, Some(q) => { let z = ref_from_ptr(read, q, s); read(z@v) }, } }; '+END+'v')
def own(j,A,B,before,after): return prog(j,A,B,after,before)
for j in('if','match','break'):
    for n,A in(('組み直す',ARMS['組み直す']),('変える',ARMS['変える']),('作り直す',ARMS['作り直す'])):
        BAD[f'選ぶ前の ptr で読む、{n}/{j}']=prog(j,A,ELSE,CO+'let v = loan_read(life) { |s| let r = ref_from_ptr(read, old, s); read(r@v) }; '+END+'v',COPY).replace('let a = mk(g1','let a0 = mk(g1').replace('{ fin(a) }, Some(g2)','{ fin(a0) }, Some(g2)')
# 外側のDomain
EXT='''struct Node { next: Option<ptr<Node>>, v: u8 }
struct E { at: ptr<Node>, mem: Allocation }
export(c) fn go(p: bool) -> u8 { match try_allocate_one<Node>() { None => { u8(0) }, Some(g1) => { match try_allocate_one<Node>() { None => { let OneBacking { allocation, raw } = g1; deallocate(allocation, raw); u8(0) }, Some(g2) => {
  let d1 = lifetime_domain(); let d2 = lifetime_domain();
  let OneBacking { allocation: m1, raw: r1 } = g1; let s1 = into_slot<Node>(r1); let p1 = loan_read(d1) { |s| initialize(s1, Node { next: Option<ptr<Node>>::None, v: u8(1) }, s) };
  let OneBacking { allocation: m2, raw: r2 } = g2; let s2 = into_slot<Node>(r2); let p2 = loan_read(%s) { |s| initialize(s2, Node { next: Option<ptr<Node>>::None, v: u8(2) }, s) };
  let a = E { at: p1, mem: m1 }; let b = E { at: p2, mem: m2 };
  let k = if (p) { let E { at, mem } = b; let e = loan_exclusive_read(%s) { |z| destroy(at, z) }; deallocate(mem, erase_slot<Node>(e)); let E { at: qa, mem: qm } = a; E { at: qa, mem: qm } } else { let E { at, mem } = a; let e = loan_exclusive_read(d1) { |z| destroy(at, z) }; deallocate(mem, erase_slot<Node>(e)); b };
  let E { at, mem } = k; %s
}, } }, } }
'''
fx='let e = loan_exclusive_read(d1) { |z| destroy(at, z) }; deallocate(mem, erase_slot<Node>(e)); finalize_domain(d1); finalize_domain(d2); u8(1)'
GOOD['外のDomainを共有/if']=EXT%('d1','d1',fx)
BAD['外のDomainが腕で違う/if']=EXT%('d2','d2',fx)
BAD['根が残るDomainを先に終える/if']=EXT%('d1','d1','finalize_domain(d1); finalize_domain(d2); let e = loan_exclusive_read(d1) { |z| destroy(at, z) }; deallocate(mem, erase_slot<Node>(e)); u8(1)')
H='#include <stdio.h>\n#include <stdlib.h>\n#include <stdint.h>\n#include <stdbool.h>\n'
def ask(n,s,run):
    f=D+'/x.nl'; open(f,'w').write(s); o=[]
    for a in(['--check'],['--emit-c-library',D+'/x']):
        r=subprocess.run([N,*a,f],capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',r.stderr+r.stdout); o.append('通る' if not r.returncode else m[1] if m else str(r.returncode))
    if run and o[1]=='通る':
        hdr=[x for x in os.listdir(D) if x.endswith('.h')][0]; c=[x for x in os.listdir(D) if x.endswith('.c') and x!='m.c'][0]
        src=open(D+'/'+c).read(); al=sorted(set(re.findall(r'\b(aligned_alloc|malloc|calloc)\b',src)))
        open(D+'/m.c','w').write(H+'static int left;\nstatic void*F1(size_t a,size_t n){return left--==0?0:aligned_alloc(a,n);}\nstatic void*F2(size_t n){return left--==0?0:malloc(n);}\nstatic void*F3(size_t a,size_t n){return left--==0?0:calloc(a,n);}\n#define aligned_alloc F1\n#define malloc F2\n#define calloc F3\n'+f'#include "{c}"\nint main(void){{for(int f=-1;f<4;f++)for(int p=0;p<2;p++){{left=f<0?99:f;printf("%d ",(int)go(p));}}}}\n')
        g=subprocess.run([CC,'-std=c17','-g0','-fsanitize=address,undefined','-fno-sanitize-recover=all',D+'/m.c','-o',D+'/m'],capture_output=True,text=True)
        if g.returncode: o.append('BUILD '+g.stderr[:300])
        else: r=subprocess.run([D+'/m'],capture_output=True,text=True); o.append(r.stdout.strip() if not r.returncode else 'WRONG '+r.stderr[:200])
    return o
bad=0
for t,S in(('正しい例',GOOD),('負例',BAD)):
    print('##',t)
    for n,s in S.items():
        o=ask(n,s,RUN); flag='' if t=='正しい例' or o[0]!='通る' and o[1]!='通る' else '  ★誤受理'; bad+=bool(flag); print('-',n,'：',' / '.join(o)+flag)
print('誤受理',bad)
