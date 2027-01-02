import sys,random,subprocess,os,glob,collections
sys.argv=['x']; sys.path.insert(0,'/tmp/p'); import overlap_rand as O
C=collections.Counter(); r=random.Random(77); d='/dev/shm/crun'; os.makedirs(d,exist_ok=True)
while C['run']<150:
    g,b,k=O.gen(r)
    if not(k[0] or k[1]): continue
    for f in glob.glob(d+'/*'): os.remove(f) if os.path.isfile(f) else subprocess.run(['rm','-r',f])
    open(d+'/a.nl','w').write(g)
    q=subprocess.run(['/tmp/bn/newlangc','--emit-c-library','lib',d+'/a.nl'],cwd=d,capture_output=True,text=True)
    if q.returncode: C['refused']+=1; continue
    open(d+'/m.c','w').write('#include <stdio.h>\n#include <stdint.h>\nuint8_t go(void);int main(void){printf("%d",go());}')
    cs=[f for f in glob.glob(d+'/**/*.c',recursive=True) if not f.endswith('/m.c')]
    q=subprocess.run(['gcc-14','-w','-O2','-fsanitize=undefined','-o',d+'/x',d+'/m.c',*cs],capture_output=True,text=True)
    if q.returncode: print(q.stderr[:500]); break
    o=subprocess.run([d+'/x'],capture_output=True,text=True).stdout; C['run']+=1; C['answer '+('right' if o=='255' else 'WRONG')]+=1
    if o!='255': print(g,o)
print(C)
