import csv,sys,subprocess,collections,os
from concurrent.futures import ThreadPoolExecutor
D='/home/user/w/t81/nl/'
exp={r['id']:r['expected'] for r in csv.DictReader(open('/home/user/w/t81/out/int1.tsv'),delimiter='\t')}
for n in sys.argv[1:]:
    f=lambda i:(i,subprocess.run([f'/home/user/w/{n}/newlangc','--check',D+i+'.nl'],capture_output=True).returncode)
    c=collections.Counter()
    for i,r in ThreadPoolExecutor(4).map(f,exp):
        c[(exp[i],r)]+=1
        if exp[i]!='safe' and r==0: print('FALSE ACCEPT',n,i)
    print(n,dict(c),flush=True)
