import glob,sys,spec,os
from concurrent.futures import ThreadPoolExecutor
P='/home/user/w/advisor-probes/compiler-3205cd0/'
fs=sorted(glob.glob(P+'*/*.nl')); out={}
for tag in('base','proto'):
    spec.N=f'/home/user/w/{tag}/build/newlangc'
    with ThreadPoolExecutor(4) as ex: out[tag]=list(ex.map(lambda f:spec.run(open(f).read()),fs))
print(len(fs),'files')
for f,a,b in zip(fs,out['base'],out['proto']):
    if a!=b or any(k in f for k in('join_write_ok','selpos','condins','early','cond_store')): print(f[len(P):],'|',a,'|',b)
