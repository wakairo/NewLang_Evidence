import sys;sys.argv=['x'];sys.path.insert(0,'/tmp/w')
import table,os,subprocess,re
def bad(s):
    open('r.nl','w').write(s);p=subprocess.run(['./nl','r.nl'],capture_output=True,text=True,env=dict(os.environ,NLPROTO='0'))
    if p.returncode:return False
    open('r.c','w').write(p.stdout);q=subprocess.run(['gcc-14','-std=c17','-w','-fsyntax-only','r.c'],capture_output=True,text=True);return "unknown type name" in q.stderr and 'nl_heap_array' in q.stderr
t=table.text('戻り値/どちらも同じ',1);assert bad(t)
L=[x+'\n' for x in t.split('\n')];ch=True
while ch:
    ch=False
    for n in (16,8,4,3,2,1):
        i=0
        while i<len(L):
            c=L[:i]+L[i+n:]
            if bad(''.join(c)):L=c;ch=True
            else:i+=1
print(''.join(L));open('min.nl','w').write(''.join(L))
