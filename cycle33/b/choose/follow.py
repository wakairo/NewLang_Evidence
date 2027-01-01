#!/usr/bin/env python3
"""Which grounds of a chosen owner go on after a change, and which are gone. Reads only records that a compiler writes.
usage: follow.py BEFORE.jsonl AFTER.jsonl FUNCTION VALUE

One JSON object in each line. Each outcome has "unknown": null, or why it is not complete; then none of it counts.
  {"outcome": "join"|"return", "in": F, "at": "L:C", "value": V, "from": {VARIANT: [NAME|"new"]}, "whole": bool, "domain": "own"|NAME,
   "rest": {NAME: "once"}, "unchanged": [NAME], "facts": {PLACE: [LOW, HIGH]}, "effects": {"all": bool, "writes": [PLACE]}}
  {"call": G, "in": F, "at": "L:C", "value": V, "actuals": {PARAMETER: NAME}, "given": {PARAMETER: {PLACE: [LOW, HIGH]}}}
  {"refused": CODE}
"unchanged" names what came in and was not written, so that the facts of the caller still hold of it.
A field that is missing is never taken as shown. Nothing here tells which owner the program should choose."""
import json,sys
GONE,OPEN="gone","not known"
def read(path):
    R=[json.loads(l) for l in open(path) if l.strip()]; return R
def refused(R): return next((r["refused"] for r in R if "refused" in r),None)
def one(R,**k):
    f=[r for r in R if all(r.get(a)==b for a,b in k.items())]
    return f[0] if len(f)==1 else None                       # two records for one place are no record
def hull(a): return [min(x[0] for x in a),max(x[1] for x in a)]
def claims(R,fn,val):
    """{claim: (what is shown, or None; where; why not)}, all in the names of the function."""
    o=one(R,**{"in":fn,"value":val,"outcome":"join"}); c=None
    if not o:
        c=next((r for r in R if "call" in r and r["in"]==fn and r.get("value")==val),None)
        if c and sum("call" in r and r["in"]==fn and r.get("value")==val for r in R)>1: c=None
        o=one(R,**{"in":c["call"],"outcome":"return"}) if c else None
    keys=("whole","rest","from","facts","writes")
    if not o: return {k:(None,"-","no record") for k in keys}
    if "unknown" not in o or o["unknown"]:                    # an owner with links, for one: no other field counts then
        return {k:(None,"-",o.get("unknown") or "the record does not say that it is complete") for k in keys}
    at=f"{o['in']} {o['at']}"+(f", called at {c['at']}" if c else ""); why="the field is missing"
    name=(lambda n:n if n=="new" else c["actuals"].get(n)) if c else (lambda n:n)
    out={}; frm=o.get("from")
    if frm is not None:
        frm={v:sorted({name(n) or "?" for n in ns}) for v,ns in frm.items()}
        if any("?" in ns for ns in frm.values()): frm=None; why="an argument has no name in the caller"
    out["from"]=(frm,at,why); d=o.get("domain"); d=d if d in(None,"own") else name(d); out["whole"]=(d if o.get("whole") is True else None,at,why)
    rest=o.get("rest"); rest={name(n):x for n,x in rest.items()} if rest is not None else None
    out["rest"]=(rest if rest is not None and None not in rest and all(x=="once" for x in rest.values()) else None,at,why)
    F=o.get("facts"); F=dict(F) if F is not None else None
    if c and o.get("from") is not None and "given" in c:      # an owner that is moved and not written keeps the facts of its caller
        src=[n for ns in o["from"].values() for n in ns]
        if "new" not in src and src and all(n in c["given"] and n in (o.get("unchanged") or ()) for n in src):
            G=[c["given"][n] for n in src]; F=F or {}
            for p in set.intersection(*(set(g) for g in G)):
                h=hull([g[p] for g in G]); F[p]=[max(h[0],F[p][0]),min(h[1],F[p][1])] if p in F else h
    out["facts"]=(F,at,why)
    e=o.get("effects"); out["writes"]=(sorted(e["writes"]) if e and e.get("all") is True else None,at,why)
    return out
def judge(k,a,b):
    """('goes on' | GONE | OPEN, detail)"""
    x,w,_=a; y,v,why=b
    if x is None: return OPEN,"it was not shown before"
    if y is None: return GONE if why=="the field is missing" else OPEN,why
    moved="" if w==v else f"the ground is now {v}"
    if k=="whole": return ("goes on",moved) if x==y else (GONE,f"its Domain was {x}, now {y}")
    if k=="rest":
        lost=sorted(set(x)-set(y)); return (GONE,"not told: "+", ".join(lost)) if lost else ("goes on",moved)
    if k=="from":
        new={q:sorted(set(y[q])-set(x.get(q,[]))) for q in y if set(y[q])-set(x.get(q,[]))}
        return (GONE,"also from "+"; ".join(f"{q}: {', '.join(n)}" for q,n in sorted(new.items()))) if new else ("goes on",moved)
    if k=="writes":
        new=sorted(set(y)-set(x)); return (GONE,"now also writes "+", ".join(new)) if new else ("goes on",moved)
    if not x: return OPEN,"it was not shown before"
    bad=[p for p,r in x.items() if p not in y or y[p][0]<r[0] or y[p][1]>r[1]]
    return (GONE,"; ".join(f"{p}: {x[p]} -> {y.get(p,'not told')}" for p in sorted(bad))) if bad else ("goes on",moved)
SAY={"whole":"the value is one live, complete package","rest":"each owner that went in ends or moves, once","from":"where the value can come from","facts":"what it holds","writes":"what else is written"}
def main(argv=None):
    a=argv or sys.argv[1:]; A,B=read(a[0]),read(a[1]); out=[]
    if refused(A): out=[(k,OPEN,"the old version is refused") for k in SAY]
    elif refused(B): out=[(k,GONE,"the new version is refused: "+refused(B)) for k in SAY]
    else:
        x,y=claims(A,a[2],a[3]),claims(B,a[2],a[3]); out=[(k,*judge(k,x[k],y[k])) for k in SAY]
    return out
if __name__=="__main__":
    for k,s,d in main(): print(f"{s:9}  {SAY[k]}"+(f"  ({d})" if d else ""))
    print("not told   which of them should be chosen, and whether the answer is right")
