# what each refused program needs: guards added by hand
import subprocess,re
N='/tmp/w/new/';V='/tmp/w/var/'
def t(n,f,*r):
    s=open(N+f+'.nl').read()
    for a,b in r:
        assert a in s,(n,a); s=s.replace(a,b)
    open(V+n+'.nl','w').write(s); q=subprocess.run(['/tmp/b-7301264/newlangc','--check',V+n+'.nl'],capture_output=True,text=True,timeout=60); print(n,'OK' if q.returncode==0 else q.stderr.split('\n')[0][:170])
t('bsearch_g','bsearch',('if (lo < hi) {','if (lo < hi && hi <= len(a)) {'))
t('csv_g','csv',('if (i >= len(s)) {','if (i >= len(s) || fields > i + usize(1)) {'))
t('merge_g','merge',('if (i == len(a) && j == len(b)) {','if (i > len(a) || j > len(b) || i == len(a) && j == len(b)) {'))
t('merge_ge','merge',('if (i == len(a) && j == len(b))','if (i >= len(a) && j >= len(b))'),('if (i == len(a)) { false } else { if (j == len(b)) {','if (i >= len(a)) { false } else { if (j >= len(b)) {'))
t('matmul_u','matmul',('s + x * y','s'),)
