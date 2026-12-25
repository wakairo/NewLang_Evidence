# reduce 5057/6731 by trying to remove lines
import subprocess,sys,re
exec(open('/home/user/w/p2506/emitcmp.py').read().split('for f in')[0])
C='/home/user/w/c11/newlangc'
def bad(ls):
    open('/tmp/r1.nl','w').write('\n'.join(ls).replace('fn main() -> unit { unit }',MAIN))
    return subprocess.run([C,'--check','/tmp/r1.nl'],capture_output=True).returncode==0 and subprocess.run([C,'/tmp/r1.nl'],capture_output=True).returncode==4
for f in sys.argv[1:]:
    ls=open(f).read().split('\n'); assert bad(ls); go=1
    while go:
        go=0
        for i in range(len(ls)):
            if bad(ls[:i]+ls[i+1:]): ls=ls[:i]+ls[i+1:]; go=1; break
    print('\n'.join(ls))
