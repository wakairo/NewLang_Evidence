"""候補を集めて並べる。使い方: pool.py 名前=写し=ref ... > pool.tsv（題名は出さない）"""
import hashlib,re,subprocess,sys
REF=re.compile(r"(follow[- ]?up|regress|introduc|broke|caused by|since|fix(?:es|ed)?:|added (?:in|by)|bug (?:in|from)|after)[^\n]{0,60}?[\s\[\(/]([0-9a-f]{7,40})\b",re.I)
MEM=re.compile(r"\bleak|overflow|out[- ]of[- ]bound|\boob\b|use[- ]after[- ]free|\buaf\b|double[- ]free|null[- ](?:pointer|deref|ptr)|deref|uninit|over-?read|overr[ua]n|invalid (?:read|write|free)|buffer over|segfault|crash|memory (?:error|corruption)|dangling|asan|valgrind|msan",re.I)
SEC=re.compile(r"\bcve\b|cve-|vulnerab|security|advisor|hackerone",re.I)
out=[]
for a in sys.argv[1:]:
    n,repo,ref=a.split("="); git=lambda *x:subprocess.run(["git","-C",repo,*x],capture_output=True,text=True,errors="replace").stdout
    foss={}; allc=set(git("rev-list",ref).split()); pre={}
    for h in allc: pre.setdefault(h[:7],[]).append(h)
    for rec in git('log',ref,'--format=%x01%H%x02%B').split('\x01')[1:]:   # SQLiteの文はFossilの番号で書く
        h,b=rec.split('\x02',1); m=re.search(r'FossilOrigin-Name: ([0-9a-f]+)',b)
        if m: foss.setdefault(m[1][:7],[]).append((m[1],h))
    k=[0,0,0]
    for rec in git("log",ref,"--since=2016-01-01","--no-merges","--format=%x01%H%x02%B%x03","--name-only").split("\x01")[1:]:
        h,rest=rec.split("\x02",1); body,files=rest.split("\x03",1); k[0]+=1
        if not MEM.search(body) or SEC.search(body): continue
        if not any(f.endswith((".c",".h",".y")) and not re.search(r"(^|/)tests?/|fuzz|example",f) for f in files.split("\n")): continue
        k[1]+=1; got=[]
        for m in REF.finditer(body):
            got+=[x for x in pre.get(m[2].lower()[:7],[]) if x.startswith(m[2].lower()) and x!=h]+[g for f,g in foss.get(m[2].lower()[:7],[]) if f.startswith(m[2].lower()) and g!=h]
        if not got: continue
        k[2]+=1; out.append((hashlib.sha256(("newlang-2536"+h).encode()).hexdigest(),n,h[:12],",".join(dict.fromkeys(x[:12] for x in got))))
    print(n,"commit",k[0],"メモリの語",k[1],"番号あり",k[2],file=sys.stderr)
for i,o in enumerate(sorted(out),1): print(i,*o[1:],sep="\t")
