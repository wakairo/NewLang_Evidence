"""measure.py NEWLANGC OUT.tsv: check the 115 inputs and read them against expected.tsv. Exit 1 on a false acceptance or a wrong stop."""
import collections,csv,os,re,subprocess,sys
D=os.path.dirname(os.path.abspath(__file__)); T=collections.Counter(); bad=0; got={}
rows=list(csv.DictReader(open(D+'/expected.tsv'),delimiter='\t'))
STOP={'SPAN-ELEMENT-BOUNDS','SPAN-SUBSPAN-BOUNDS','USIZE-ADDITION-PRECISION'}
with open(sys.argv[2],'w') as o:
    print('name','expected','result','code','line','reading',sep='\t',file=o)
    for r in rows:
        n=r['name']; q=subprocess.run([sys.argv[1],'--check',f'{D}/inputs/{n}.nl'],capture_output=True,text=True,timeout=60)
        m=re.search(r':(\d+):\d+-\d+:\d+: error\(\w+\)\[([^\]]+)\]',q.stderr); ok=got[n]=q.returncode==0
        if n.endswith('_BAD'):
            # a stop shows the check itself only when the safe twin is accepted
            x='FALSE ACCEPTANCE' if ok else 'crash or other' if not m or m[2] not in STOP else 'stopped, twin accepted' if got.get(n[:-4]) else 'stopped, no evidence'
        else: x='accepted' if ok else 'refused' if m else 'crash or other'
        bad+=x in('FALSE ACCEPTANCE','crash or other'); T[r['fact'],r['expected'],x]+=1
        print(n,r['expected'],'accept' if ok else 'refuse',m[2] if m else '',m[1] if m else '',x,sep='\t',file=o)
for k,v in sorted(T.items()): print(*k,v,sep='\t')
print('should pass but refused:',*[r['name'] for r in rows if r['expected']=='通る' and not got[r['name']]])
sys.exit(bad>0)
