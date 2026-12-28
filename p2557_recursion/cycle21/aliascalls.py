"""aliascalls.py WORKTREE COMPILER..: a write ref and a ref that an author vouches for, which can name one place, in calls that go by a summary. Every program but two_unchecked must be refused (PR 2622)."""
import re,sys,tempfile
B=sys.argv[2:]; D=tempfile.mkdtemp()
src=open(sys.argv[1]+'/tests/p2557/unchecked.py').read().split("def run(")[0]
sys.argv=['x','a','b','none']
ns={'__file__':'x'}; exec(src,ns); P=ns['P'];R=ns['R'];lent=ns['lent'];each=ns['each']
def prog(f,use,**k):
    t=ns['program'](f,use,**k)
    return t
CL="fn clear(w: ref<write,Option<u8>>) -> unit { store(w, Option<u8>::None) }\n"
SET="fn set(w: ref<write,u8>) -> unit { store(w, u8(9)) }\n"
W="let w = ref_from_ptr(write, a, s); "
cases={
'value_call':prog(SET,P+lent(R+W+"let i = read(r@k); if (i < u8(2)) { set(w@k); u8(1) - read(r@k) } else { u8(0) }")),
'value_two':prog("fn of(x: ref<read,u8>) -> u8 { read(x) }\n"+SET,P+lent(R+W+"let i = of(r@k); if (i < u8(2)) { set(w@k); u8(1) - of(r@k) } else { u8(0) }")),
'inner':prog("fn put(w: ref<write,u8>, r: ref<read,u8>) -> u8 { let i = read(r); if (i < u8(2)) { store(w, u8(9)); u8(1) - read(r) } else { u8(0) } }\nfn mid(w: ref<write,u8>, r: ref<read,u8>) -> u8 { put(w, r) }\nfn low(w: ref<write,u8>, p: ptr<L>, s: ref<read,LifetimeDomain>) -> u8 { "+R+"mid(w, r@k) }\n",P+lent(W+"low(w@k, p, s)")),
'whole':prog("fn both(w: ref<write,u8>, r: ref<read,L>) -> u8 { let i = read(r@k); if (i < u8(2)) { store(w, u8(9)); u8(1) - read(r@k) } else { u8(0) } }\n",P+lent(R+W+"both(w@k, r)")),
'two_unchecked':prog("fn same(q: ref<read,u8>, r: ref<read,u8>) -> u8 { let i = read(r); let j = read(q); j }\n",P+lent(R+"let r2 = unchecked ref_from_ptr(read, p, s); same(r@k, r2@k)")),
}
if __name__=='__main__':
    import subprocess
    for n,t in cases.items():
        f=f'{D}/{n}.nl'; open(f,'w').write(t)
        for b in B:
            q=subprocess.run([b,f],capture_output=True,text=True); print(n,b,q.returncode,(re.findall(r'\[[A-Z0-9-]+\][^\n]{0,70}',q.stderr) or [''])[0])
