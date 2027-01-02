"""くり返しが新しい持ち主を作る所を、欄ごとに壊す（#2684）。rights35.py などの悪が受理されるかを見る。
usage: mutissue35.py WORKTREE BUILD [番号…]   WORKTREE は readonly-owner.patch を当てた main f0115b33"""
import sys,subprocess,collections
from concurrent.futures import ThreadPoolExecutor
A=sys.argv[1:]; sys.argv=['x']; import rights35,neg34,lift33,loop34,shared34,run
F='/src/semantic_check.c'
M=[('権利 入口で見ない','if (owner_readonly(edge.checked, edge.payload))','if (false)'),
('権利 continue で見ない','owner_readonly(source, edges[i].payload) ? UINT32_C(1) << i : 0;','0;'),
('権利 やり直さない','(loop.replaced_owners != replaced || loop.readonly_owners != readonly ||','((void)readonly, loop.replaced_owners != replaced ||'),
('権利 いつも書ける','.writable = writable};','.writable = true};\n    (void)writable;'),
('世代 前の根を忘れない（入口）','        nl_raw_forget_root(c, edge.owner.root);\n        if (edge.owner.authority)\n            c->domains','        if (edge.owner.authority)\n            c->domains'),
('世代 前の根を忘れない（continue）','            nl_raw_forget_root(world, edges[i].owner.root);\n            if','            if'),
('Domain ほかの根を治めてよい（入口）','if (edge.payload && governs_other_root(edge.checked, &edge.owner)) {','if (false) {'),
('Domain ほかの根を治めてよい（continue）','if (governs_other_root(source, &edges[i].owner)) {','if (false) {'),
('Domain 外のDomainが違ってよい','edges[i].owner.domain != received[i].domain) {','false) {'),
('責務 受け取った持ち主を残してよい','        if (holds[i] && !same[i] &&\n            (world','        if (false && holds[i] && !same[i] &&\n            (world'),
('持ち主でない物を渡してよい 印だけ','if (edges[i].tags & ~loop->replaced_tags[i] ||','if ('),
('中身 continue の中身を戻さない','            source, source->places[edges[i].owner.root - 1].current_value};','            from, from->places[root - 1].current_value};'),
('中身 前の中身を知らないと言わない',None,None)]
T=[('権利の表 '+r[0]+'/'+r[1],r[3]) for r in rights35.L if r[2]=='悪']+[('neg34 '+r[0],r[2]) for r in neg34.L if r[1]=='悪']
S=[('乱数loop',loop34.prog(35100000+i)) for i in range(400)]+[('乱数shared',shared34.prog(35200000+i)) for i in range(400)]
def go(k):
    with ThreadPoolExecutor(4) as ex: return list(ex.map(lambda t:run.run(k,t[1]),T+S))
W,B=A[:2]; f=W+F; s=open(f).read(); base=go(B+'/newlangc'); print('元 悪の受理',sum(r[0]==0 for r in base[:len(T)]),'壊れた',sum('壊れた' in r[3] for r in base),flush=True)
for n in [int(x) for x in A[2:]] or range(1,len(M)):
    nm,x,y=M[n-1]; assert s.count(x)==1,(nm,s.count(x))
    try:
        open(f,'w').write(s.replace(x,y)); q=subprocess.run(['ninja','-C',B,'newlangc'],capture_output=True,text=True)
        if q.returncode: print(n,nm,'組めない',[l for l in q.stdout.split('\n') if 'error' in l][:2],flush=True); continue
        r=go(B+'/newlangc'); hit=[t[0] for t,a in zip(T,r) if a[0]==0]; brk=[t[0] for t,a in zip(T+S,r) if '壊れた' in a[3] or 'INTERNAL' in a[2]]; more=sum(a[0]==0 and b[0]!=0 for a,b in zip(r,base)); less=sum(a[0]!=0 and b[0]==0 for a,b in zip(r,base))
        print(n,nm,'｜悪の受理',len(hit),hit[:2],'｜動かして壊れた',len(brk),brk[:1],'｜受理が増えた',more,'減った',less,flush=True)
    finally: open(f,'w').write(s)
subprocess.run(['ninja','-C',B,'newlangc'],capture_output=True)
