import subprocess,re,os
L=[l for l in open('r.c').read().replace('nl_','').split('\n') if '(void)' not in l and '_Static_assert' not in l]
def sh(*a): return subprocess.run(a,capture_output=True,text=True,timeout=20)
def ok(ls):
    open('c.c','w').write('\n'.join(ls))
    if sh('gcc','-O2','-Wall','-Werror=uninitialized','-Werror=maybe-uninitialized','c.c','-o','c2').returncode: return False
    if sh('clang','-fsyntax-only','-Werror=conditional-uninitialized','-Werror=uninitialized','-Werror=return-type','c.c').returncode: return False
    if sh('gcc','-O0','-fsanitize=address,undefined','-fno-sanitize-recover=all','c.c','-o','c0').returncode: return False
    try: a=sh('./c0'); b=sh('./c2')
    except Exception: return False
    return a.returncode==0 and a.stdout!=b.stdout and 'ys2=0' in a.stdout
print(ok(L))
n=8
while n:
    i=0
    while i<len(L):
        t=L[:i]+L[i+n:]
        if ok(t): L=t
        else: i+=n
    n//=2
open('m4.c','w').write('\n'.join(L))
