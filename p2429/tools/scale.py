import sys,subprocess,time,os
src=open(os.path.dirname(os.path.abspath(__file__))+'/../baseline/gen.py').read().split('cases = {}')[0].replace('NL, OUT = sys.argv[1:3]','NL,OUT=sys.argv[1],"/tmp/scale"'); exec(src)
ns=[2,4,8,16]+([32] if len(sys.argv)>2 else [])
def t(name,s):
    p=OUT+'/'+name+'.nl'; open(p,'w').write(s); a=time.time()
    try: q=subprocess.run([NL,p],capture_output=True,text=True,timeout=40)
    except subprocess.TimeoutExpired: print(name,'TIMEOUT 40s',flush=True); return
    print(name,q.returncode,round(time.time()-a,3),len(q.stdout),q.stderr.split('error')[-1][:110].strip(),flush=True)
for n in ns:
    t(f'raw-sim-{n}',main(raw(n,list(range(n))[::-1])))
    t(f'raw-seq-{n}',main('; '.join([raw(1,[0])]*n)))
    t(f'node-sim-{n}',S+main(init(n,True,list(range(n))[::-1])))
    t(f'node-simsep-{n}',S+main(init(n,False,list(range(n))[::-1])))
    t(f'node-seq-{n}',S+main('; '.join([init(1,True,[0])]*n)))
