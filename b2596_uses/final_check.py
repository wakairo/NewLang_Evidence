#!/usr/bin/env python3
"""Is each record enough as it is stored? Every record, and every `origin`, is checked again with exactly the facts that
are kept. For comparison: the record that one gets by asking for each fact alone whether it can go, and dropping all
that can. A caller that has two reasons for one proof passes without either, but not without both.
usage: final_check.py NEWLANGC WORKDIR program.nl ..."""
import sys,os,collections
from multiprocessing import Pool
from uses import *
def one(job):
    path,cc,wd=job; u=Uses(open(path).read(),Checker(cc,wd)); c=collections.Counter(); bad=[]
    if not u.check(u.src)[0]: return c,bad
    todo=[(x,None) for x in u.nodes()]; seen=set()
    while todo:
        x,goal=todo.pop()
        if (x,goal) in seen: continue
        seen.add((x,goal))
        if goal and (goal[0]=="same" and not u.probe(x[0],goal)): continue
        U=u.least_use(x,goal); k="origin" if goal else "record"
        if U is None: c[k+" none"]+=1; continue
        c[k]+=1; ok=u.alone(x,U,goal)[0]; c[k+" not enough as stored"]+=not ok
        if not ok: bad.append((path,x,goal))
        if not U: continue
        c[k+" not empty"]+=1; sh=u.shapes(u.node_text(x)); far=u.overlapping(x)
        todo+=[((g,s),a) for g,F in U.items() if F!=BODY for a in F for s in sh.get(g,())]
        cs=[g for g in u.calls[x[0]] if g!=x[0]]; full={g:BODY if g in far or not u.able(g) else u.facts(g) for g in cs}
        if not u.alone(x,full,goal)[0]: continue
        each={g:F if F==BODY else frozenset(a for a in F if not u.alone(x,dict(full,**{g:F-{a}}),goal)[0]) for g,F in full.items()}
        c[k+" asked fact by fact"]+=1; c[k+" that dropping all at once breaks"]+=not u.alone(x,each,goal)[0]
    return c,bad
if __name__=="__main__":
    cc,wd,*ps=sys.argv[1:]; os.makedirs(wd,exist_ok=True); t=collections.Counter()
    with Pool(4) as p:
        for c,bad in p.imap_unordered(one,[(x,cc,wd) for x in ps]): t.update(c); [print("NOT ENOUGH",*b) for b in bad]
    for k,v in sorted(t.items()): print(v,k,sep=" | ")
