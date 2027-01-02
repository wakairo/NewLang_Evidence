"""ported.py NEWLANGC DIR: in real programs, what the asserts ask about, and which operations (numbers of NLCheckedKind) keep a function from being read whole."""
import sys,glob,re,subprocess,json,collections
n=collections.Counter(); k=collections.Counter()
for f in glob.glob(sys.argv[2]+'/**/*.nl',recursive=True):
    t=re.sub(r"//[^\n]*","",open(f,errors='replace').read())
    for m in re.finditer(r"\bassert\s*\(",t):
        d,i=1,m.end()
        while d and i<len(t): d+=(t[i] in "({")-(t[i] in ")}"); i+=1
        c=t[m.end():i-1]; before=t[:m.start()].rstrip(); n['asserts']+=1
        l=re.search(r"let (\w+)(?:: \w+)? = ([^;]*);$",before)
        if l and re.search(r"\b%s\b"%l[1],c):
            n['name from the let just before']+=1
            n[' that let computes' if re.search(r"[\w)}] [-+*/%] ",l[2]) else ' that let calls or reads' if '(' in l[2] else ' other']+=1
    r=subprocess.run([sys.argv[1],'--verification-ir',f],capture_output=True,text=True,errors='replace')
    try: L=[json.loads(x) for x in r.stdout.splitlines()]
    except ValueError: continue
    if not L or not L[0]['accepted']: continue
    for g in L[1:-1]:
        if g['foreign']: continue
        s=set()
        def w(ops):
            for o in ops:
                if o['op']=='unsupported': s.add(o['kind'])
                if o['op']=='if': w(o['then']); w(o['else'])
        w(g['body']); n['functions']+=1; n['functions read whole']+=not s
        for x in s: k[x]+=1
print(dict(n)); print(k.most_common(12))
