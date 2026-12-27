from defr2 import *
import tempfile,shutil
Q=[y for s in('','T') for y in pickle.load(open(f'cmp{s}.pkl','rb')) if y[1]=='form']; F=sorted({y[2] for y in Q})
def run(f):
    o=[]
    for m in('first','last','def'):
        c=r(f,m)[1]; d=tempfile.mkdtemp(dir='/dev/shm')
        p=subprocess.run(['gcc-14','-std=c17','-O1','-w','-fsanitize=address,undefined','-fno-sanitize-recover=all','-x','c','-','-o',d+'/m'],input=c,capture_output=True)
        try: q=subprocess.run([d+'/m'],capture_output=True,timeout=20); o.append((p.returncode,q.returncode,re.sub(rb'0x\w+|==\d+==|/dev\S+',b'',q.stderr)))
        except Exception as e: o.append((p.returncode,str(e)[:30],b''))
        shutil.rmtree(d)
    return f,o
if __name__=='__main__':
    with Pool(4) as P: R=P.map(run,F,8)
    print(len(F),'same',sum(o[0]==o[1]==o[2] for f,o in R),collections.Counter(o[0][:2] for f,o in R)); print([x for x in R if not x[1][0]==x[1][1]==x[1][2]][:5])
