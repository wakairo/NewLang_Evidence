import subprocess,itertools,collections
D=lambda v,a='allocation',r='raw':f"let OneBacking {{ allocation, raw }} = {v}; deallocate({a}, {r});"
MAIN='''fn main() -> unit { match try_allocate_one<Node>() { None => { unit }, Some(first) => { match try_allocate_one<Node>() {
 None => { %s unit }, Some(second) => { let keep = %s; let picked = choose(keep, first, second); %s unit }, } }, } }'''%(D('first'),'%s','%s')
HEAD="struct Node { next: Option<ptr<Node>>, payload: u8, }\nfn choose(keep: bool, first: OneBacking, second: OneBacking) -> OneBacking {\n%s\n}\n"
def arm(keep,free,ret,fault):
    other=free
    d=D(other)
    if fault=='leak': d=''
    if fault=='wrong': d=D(keep)
    if fault=='twice': d=D(other)+D(other)
    if fault=='mix': d=f"let OneBacking {{ allocation: a, raw: q }} = {keep}; "+D(other)
    return f"{d} "+(f"return {keep};" if ret else keep)
SH={'R0':(1,1),'R1t':(1,0),'R1e':(0,1),'N2':(0,0)}
def fn(sh,fa,fb):
    r=SH[sh]; body=f"if (keep) {{ {arm('first','second',r[0],fa)} }} else {{ {arm('second','first',r[1],fb)} }}"
    return HEAD%(body if r==(1,1) else f"let chosen = {body}; let again = chosen; again")
END=D('picked')
cases=[]
for sh in SH:
  for fa,fb in [('','')]+[(f,'') for f in('leak','wrong','twice')]+[('',f) for f in('leak','wrong','twice')]:
    for cond in('usize(1) < usize(2)','usize(2) < usize(1)'):
      cases.append((sh,fa or '-',fb or '-','ok' if not(fa or fb) else 'bad',fn(sh,fa,fb)+MAIN%(cond,END)))
  for n,e in(('main-leak',''),('main-first',END+D('first')),('main-second',END+D('second')),('main-twice',END+END)):
    cases.append((sh,n,'','bad',fn(sh,'','')+MAIN%('usize(1) < usize(2)',e)))
tot=collections.Counter()
for sh,a,b,want,src in cases:
    open('/tmp/w/c.nl','w').write(src); r=[]
    for v in('m9','m9s'):
        p=subprocess.run([f'/tmp/{v}/newlangc','/tmp/w/c.nl'],capture_output=True,text=True); q=subprocess.run([f'/tmp/{v}/newlangc','--check','/tmp/w/c.nl'],capture_output=True)
        r+=[q.returncode,p.returncode]
    import re
    cd=set(re.findall(r'\[([A-Z][A-Z0-9-]+)\]',p.stderr))
    k=(want,'accepted' if r[2]==0 else 'rejected'); tot[k]+=1
    if (want=='ok')!=(r[2]==0 and r[3]==0) or a=='-' and b=='-': print(sh,a,b,want,r,cd)
print(tot)
