#!/usr/bin/env python3
"""Which grounds for the safety of each function go on after a change. Everything comes from `--audit-summaries` of PR 2668 and
the patch of #2596 issuecomment-8271220097; only the texts of the two programs are compared beside it.
usage: grounds.py NEWLANGC BEFORE.nl AFTER.nl

goes on     the same text was decided by the summaries of the same callees, and each of these summaries tells the same or more
by bodies   the same text, and the check opened bodies: any change below it takes the ground away, and the compiler has found a new one
changed     a callee tells less or something else; the compiler has found the ground again with what it tells now
written     the text is new or changed: its ground is new
gone        the program is refused
It says nothing of asserts, of what C has to keep, of an `unchecked`, or of whether the answer is right."""
import json,re,subprocess,sys
def audit(cc,path):
    q=subprocess.run([cc,"--audit-summaries",path],capture_output=True,text=True); src=open(path).read()
    L=[json.loads(l) for l in q.stdout.split("\n") if l.startswith("{")]; F={r["function"]:r for r in L if "function" in r and "collected" in r}
    D={r["definition"]:r for r in L if "definition" in r}; C={}
    for r in L:
        if "call" in r and r["from"]: C.setdefault(r["from"],set()).add(r["call"])
    T={}; rest=[]; p=0
    for m in re.finditer(r'^(?:export\(c\) )?fn (\w+)\(',src,re.M):      # a body ends where its braces close
        i=src.index("{",m.end()); d=1
        while d: i+=1; d+={"{":1,"}":-1}.get(src[i],0)
        rest.append(src[p:m.start()]); p=i+1; T[m[1]]=" ".join(src[m.start():p].split())
    for n,t in T.items(): C.setdefault(n,set()).update(x for x in re.findall(r"(\w+)\(",t[t.index("{"):]) if x in T)     # also a call that no check reached
    return dict(ok=q.returncode==0,code=(re.findall(r'\[([A-Z][\w-]+)\]',q.stderr) or [str(q.returncode)])[0],F=F,D=D,C=C,T=T,decl=" ".join("".join(rest+[src[p:]]).split()))
def less(a,b):
    """What the summary b does not tell of what a told. Empty: whoever went by a can go by b."""
    out=[]
    for k in("unused","premises","holds","effects_known","returns"):
        if a[k]!=b[k]: out.append(f"{k}: {json.dumps(a[k])} -> {json.dumps(b[k])}")
    out+=[f"also writes {json.dumps(e)}" for e in b["effects"] if e not in a["effects"]]
    at=lambda s:{r["place"]:{k:v for k,v in r.items() if k!="place"} for r in s["relations"]}
    x,y=at(a),at(b)
    for p,r in x.items():
        n=y.get(p,{})
        for k,v in r.items():
            if k in("one_of","length_one_of"): good=k in n and all(o in v for o in n[k])
            elif k in("at_most","at_least"): good=set(v)<=set(n.get(k,()))
            elif k=="from": good="from" in n and n["from"]>=v
            elif k=="to": good="to" in n and n["to"]<=v
            else: good=n.get(k)==v
            if not good: out.append(f"{p} {k}: {json.dumps(v)} -> {json.dumps(n.get(k))}")
    return out
def sig(w,n): return w["T"][n].split("{")[0]
def grounds(a,b):
    out={}; below=lambda w,n,s: s if n in s else [s.add(n)]+[below(w,c,s) for c in w["C"].get(n,())] and s
    for n in b["T"]:
        cs=sorted(b["C"].get(n,())); told=[f"{c}: {x}" for c in cs if c in a["F"] and c in b["F"] for x in less(a["F"][c],b["F"][c])+([] if sig(a,c)==sig(b,c) else ["its parameters changed, and a summary goes by their names"])]
        d=b["D"].get(n,{}); how=f"now by {d.get('decided','?')}"+(f", opened for {d['opened']} at {d.get('asked')}" if d.get("opened") else "")
        if not a["ok"]: out[n]=("not known","the old version is refused"); continue
        if a["decl"]!=b["decl"]: same=False; why="a type or declaration changed"
        else: same=a["T"].get(n)==b["T"][n]; why="new" if n not in a["T"] else "its text changed"
        if not b["ok"]: out[n]=("gone","refused: "+b["code"]+("; "+"; ".join(told) if told else "")); continue
        if not same: out[n]=("written",why+"; "+how+("; "+"; ".join(told) if told else "")); continue
        o=a["D"].get(n,{}); new=sorted(x for x in below(b,n,set()) if a["T"].get(x)!=b["T"].get(x))
        if not new: out[n]=("goes on","nothing below it changed")
        elif o.get("decided")!="summaries" or o.get("opened") or d.get("decided")!="summaries" or d.get("opened"): out[n]=("by bodies","changed below: "+", ".join(new)+"; "+how)
        elif told: out[n]=("changed","; ".join(told))
        elif a["C"].get(n)!=b["C"].get(n): out[n]=("not known","the calls are not the same")
        else: out[n]=("goes on","changed below, and tells the same or more: "+", ".join(new))
    return out
if __name__=="__main__":
    a,b=(audit(sys.argv[1],p) for p in sys.argv[2:4])
    for n,(s,d) in grounds(a,b).items(): print(f"{s:9} {n}: {d}")
