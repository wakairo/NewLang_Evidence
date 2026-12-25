"""Pairs for the end-at-release condition: does the difference vanish or stay? usage: table.py [modes] [regex]
Each round joins p0 and p_k both ways if its flag is set, does something of its viewpoint, parts them, and releases p_k."""
import runpy,sys,re,os,subprocess,time
pr=runpy.run_path('/tmp/w/pairs.py',run_name='m');L,nxt,end,J,PART=pr['L'],pr['nxt'],pr['end'],pr['J'],pr['PART']
HA="HeapArray<u8>";OH=f"Option<{HA}>"
LK="link(a, Option<ptr<Node>>::Some(b), stable); link(b, Option<ptr<Node>>::Some(a), stable)"
FN=f"""fn whole(on: bool, a: ptr<Node>, b: ptr<Node>, yes: usize, no: usize, stable: ref<read,LifetimeDomain>) -> usize {{ let r = if (on) {{ {LK}; yes }} else {{ no }}; part(b, stable); r }}
fn drop(o: {OH}) -> unit {{ match o {{ None => {{ unit }}, Some(x) => {{ release_heap(x); unit }}, }} }}
fn make() -> {OH} {{ try_heap_array<u8>(usize(2)) }}
fn maybe(on: bool) -> {OH} {{ if (on) {{ make() }} else {{ {OH}::None }} }}
fn keep(on: bool, o: {OH}) -> {OH} {{ if (on) {{ o }} else {{ drop(o); {OH}::None }} }}
"""
loan=lambda s:f"loan_read(life) {{ |stable| {s} }}"
AR="let arr = Array<u8,6>{u8(1), u8(2), u8(3), u8(4), u8(5), u8(6)};\n"
el=lambda r:f"let z = loan_read(arr) {{ |q| read(element(array_span(q), {r})) }};\n"
R=lambda y,n:(lambda k:f"let r{k} = "+loan(f"whole(f{k}, p0, p{k}, usize({y}), usize({n}), stable)")+";\n"+end(k))
T={ # viewpoint, stays?, right?, extra nodes, round, after
'外のリンク/片付けて消える':('ok',1,lambda k:J(k)+PART(k)+end(k),lambda n:nxt(0)),
'外のリンク/残るが正しい':('ok',2,lambda k:J(k)+f"loan_read(life) {{ |stable| mark(f{k}, OLD, p0, stable) }};\n"+PART(k)+end(k),lambda n:nxt(0)+nxt(0).replace('p0','OLD')),
'外のリンク/残って誤り':('bad',2,lambda k:J(k)+f"loan_read(life) {{ |stable| mark(f{k}, OLD, p{k}, stable) }};\n"+PART(k)+end(k),lambda n:nxt(0)+nxt(0).replace('p0','OLD')),
'外のリンク/最初の回だけ残って誤り':('bad',2,lambda k:J(k)+(f"loan_read(life) {{ |stable| mark(f1, OLD, p1, stable) }};\n" if k==1 else '')+PART(k)+end(k),lambda n:nxt(0)+nxt(0).replace('p0','OLD')),
'外のリンク/最初の回だけ残って誤り（逆）':('bad',2,lambda k:J(k)+(f"if (f1) {{ unit }} else {{ {loan('link(OLD, Option<ptr<Node>>::Some(p1), stable)')} }};\n" if k==1 else '')+PART(k)+end(k),lambda n:nxt(0)+nxt(0).replace('p0','OLD')),
'古い参照/解放の前に使い終わる':('ok',1,lambda k:J(k)+f"{{ let q = pick(f{k}, p{k}, p0); let s = {loan('key(q, stable)')}; unit }};\n"+PART(k)+end(k),lambda n:nxt(0)),
'古い参照/残るが失効しない':('ok',2,lambda k:J(k)+f"let q{k} = pick(f{k}, OLD, p0);\n"+PART(k)+end(k),lambda n:nxt(0)+f"let s = {loan('key(q1, stable)')};\n"),
'古い参照/残って失効':('bad',1,lambda k:J(k)+f"let q{k} = pick(f{k}, p{k}, p0);\n"+PART(k)+end(k),lambda n:nxt(0)+f"let s = {loan('key(q1, stable)')};\n"),
'他の資源/同じ回で片付く':('ok',1,lambda k:J(k)+f"{{ let o = maybe(f{k}); drop(o); unit }};\n"+PART(k)+end(k),lambda n:nxt(0)),
'他の資源/残して後で片付ける':('ok',1,lambda k:J(k)+f"let o{k} = if (f{k}) {{ make() }} else {{ {OH}::None }};\n"+PART(k)+end(k),lambda n:nxt(0)+''.join(f"drop(o{k});\n" for k in range(1,n+1))),
'他の資源/残して漏らす':('bad',1,lambda k:J(k)+f"let o{k} = if (f{k}) {{ make() }} else {{ {OH}::None }};\n"+PART(k)+end(k),lambda n:nxt(0)+''.join(f"drop(o{k});\n" for k in range(2,n+1))),
'他の資源/片付けの条件を取り違える':('bad',1,lambda k:J(k)+f"let o{k} = make(); let g{k} = if (f{k}) {{ drop(o{k}); usize(1) }} else {{ usize(0) }};\n"+PART(k)+end(k),lambda n:nxt(0)+''.join(f"if (g{k} == usize(1)) {{ drop(o{k}) }} else {{ unit }};\n" for k in range(1,n+1))),
'戻り値/どちらも同じ':('ok',1,R(3,3),lambda n:nxt(0)+AR+el('r1')),
'戻り値/違うが正しい':('ok',1,R(3,4),lambda n:nxt(0)+AR+el('r1')),
'戻り値/違って誤り（片方が範囲外）':('bad',1,R(3,9),lambda n:nxt(0)+AR+el('r1')),
'戻り値/違って誤り（逆）':('bad',1,R(9,3),lambda n:nxt(0)+AR+el('r1')),
}
def text(name,n):
    want,extra,step,after=T[name];old=f"p{n+1}"
    t=L['program'](n+extra,pr['SET']+pr['VAL']+pr['JOIN']+FN,'\0','')
    pre,post=t.split('\0')
    for k in range(1,n+1):assert end(k) in post;post=post.replace(end(k),'')
    return pre.replace('let pick = chance();\n','')+(pr['rounds'](n,step)+after(n)).replace('OLD',old)+post
def run(t,m,env={}):
    f='/tmp/w/tb_%d.nl'%os.getpid();open(f,'w').write(t);b=9e9
    for _ in range(env.get('rep',1)):
        t0=time.perf_counter();p=subprocess.run(['/tmp/w/nl',f],capture_output=True,text=True,env=dict(os.environ,**dict(NLPROTO=m,NLSTAT='1',NLWALK='1')|{k:v for k,v in env.items() if k!='rep'}));b=min(b,time.perf_counter()-t0)
    w=re.findall(r'WALK (\d+) .*? trials (\d+)',p.stderr);st=re.findall(r'STAT kept=(\d+) .*trials=(\d+) .*items=(\d+)',p.stderr)
    return p.returncode,(re.findall(r'\[([A-Z][A-Z0-9-]+)\]:',p.stderr) or ['ok'])[0],b*1000,(int(w[-1][0])+1 if w else 1),(int(w[-1][1]) if w else 0),(int(st[-1][2]) if st else None),p
if __name__=='__main__':
    modes=sys.argv[1] if len(sys.argv)>1 else '013';rx=sys.argv[2] if len(sys.argv)>2 else '.'
    for name in T:
        if re.search(rx,name):
            print('##',name,T[name][0])
            for n in(1,2,4,8):print(n,' | '.join('%d %s %.0fms kept %d trials %d'%run(text(name,n),m)[:5] for m in modes),flush=True)
