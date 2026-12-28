import sys,subprocess,re,os,collections,concurrent.futures as cf,tempfile
d=sys.argv[1];src=open('/tmp/runcd.py').read();exec('def run'+src.split('def run')[1].split('def one')[0])
T=[];lib=0
for l in open(d+'/cd'):
    p=l.rstrip('\n').split('\t')
    if len(p)<2: continue
    k,f=p[:2];a=open(f'{d}/{k}.n.c').read()
    if 'int main(void)' in a: T.append((k,f))
    else: lib+=1
def one(t): return t[1],run(f'{d}/{t[0]}.n.c'),run(f'{d}/{t[0]}.o.c')
C=collections.Counter()
with cf.ThreadPoolExecutor(3) as e:
    for f,a,b in e.map(one,T):
        C[a==b,str(a[0])]+=1
        if a!=b: print(f,a,b)
print(len(T),'lib',lib,C)
