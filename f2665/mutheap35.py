import subprocess,sys
W='/tmp/c/h2/src/'; S='semantic_check.c'; C='control.c'; H='/home/user/NewLang_Evidence/f2665/'; K='/tmp/c/h2-b/newlangc'
M=[('K1 鍵をいつも当たりにし、外れの印も見ない',S,[('if (known->loops[i].path == check->call_path &&\n            known->loops[i].start == start)\n            return known->loops[i].refused ? 0 : known->loops[i].slots;','return known->loops[i].slots;'),('(known->loops[i].path != check->call_path ||\n                                known->loops[i].start != start)','false')]),
('K2 長さの範囲を continue で見ない',C,[(': package_includes(at, a->length_value, b->length_value,\n                                 depth + 1)',': true')]),
('K3 前からの長さが同じかを見ない',C,[('? same_outer_length(at, a->length_value, b->length_value)','? true')]),
('K4 隣の欄が違っても同じ値とみる',S,[('if (i >= y.field_count || x.fields[i] != y.fields[i])\n            return false;','if (i >= y.field_count) return false;')]),
('K5 印が外れても、やり直さない',S,[('if (expected && loop.replaced_owners & ~loop.handed_owners)\n        goto unexpected;','')]),
('K6 持ち主の積の欄を continue で確かめない',None,[])]
if len(sys.argv)>1: M=[m for m in M if m[0][:2] in sys.argv[1:]]
r=lambda c:subprocess.run(c,capture_output=True,text=True,cwd=H)
def T(x): L=(x.stdout+x.stderr).strip().split('\n'); return L
for n,f,ab in M:
    if not f: continue
    s=t=open(W+f).read()
    for a,b in ab: assert t.count(a)==1,(n,t.count(a)); t=t.replace(a,b)
    try:
        open(W+f,'w').write(t); q=subprocess.run(['ninja','-C','/tmp/c/h2-b','newlangc'],capture_output=True,text=True)
        if q.returncode: print(n,'組めない',q.stdout[-500:]); continue
        print('##',n)
        for p in('lenshift35','carry35','delay35','outer35'): print('  ',p,[l[:130] for l in T(r(['python3',p+'.py',K])) if '{' in l][:1])
        print('   heaploop',[l[:200] for l in T(r(['python3','heaploop35.py','5000','600',K,'/tmp/c/h1-needed/newlangc']))[-3:]])
        print('   twoheap',T(r(['python3','twoheap35.py',K]))[-1][:150]); print('   fields',sum('!!' in l for l in T(r(['python3','fields35.py',K]))))
        for p in('p2688','p2689'): x=r(['python3','/tmp/c/h1/tests/%s/run.py'%p,K,'gcc-14','none','0','1']); print('   P',p,x.returncode,T(x)[0][:150])
        print('   corp',r(['python3','/tmp/p41/cmp.py','/tmp/c/h1-needed/newlangc',K]).stdout[:600],flush=True)
    finally: open(W+f,'w').write(s)
