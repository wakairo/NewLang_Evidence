#!/usr/bin/env python3
"""The same file as assurance.py writes, in few words. Every line comes from the items; nothing is judged here.
usage: brief.py ASSURANCE.json"""
import sys,json,collections
d=json.load(open(sys.argv[1])); s=d["subject"]; I=d["items"]; F=d["functions"]; c=d.get("change"); out=print
SAFE=("range","arithmetic","initialized","lifetime","release","alias"); short=lambda p:p.replace(": assert(",": (",1); mark=lambda n:n+("*" if c and n in c.get("changed",[])+c.get("added",[]) else "")
short=lambda p:p.replace(": assert(",": (",1)
out(f"{s['source']} {s['sha256'][:12]}, compiler {s['compiler']['commit']}, contracts={s['contracts']}"+(f", compared with {s['base_sha256'][:12]}" if s["base_sha256"] else ""))
if not s["accepted"]: out("REFUSED by the compiler. Nothing below counts as checked."); [out("  "+x) for x in d["diagnostics"]]
if c and "changed" not in c: out("CHANGE UNKNOWN: "+c["unknown"])
if c and c.get("base_contracts",s["contracts"])!=s["contracts"]: out(f"THE SETTING CHANGED: contracts was {c['base_contracts']}")
if c and c.get("promises_of_c")=="changed": out("WHAT C HAS TO KEEP CHANGED: every promise of C below has to be judged again")
for u in d["unknown"]: out("UNKNOWN: "+u)
if c and "changed" in c: out("Changed: "+(", ".join(c["changed"]) or "-")+". Added: "+(", ".join(c["added"]) or "-")+". Removed: "+(", ".join(c["removed"]) or "-")+". Same text: "+str(len(c["same"]))+". A star marks changed or added."+(" Types or extern declarations changed." if c["declarations_changed"] else ""))
if c and c.get("weaker"):
    out("WEAKER than before:")
    say=collections.defaultdict(list)
    for w in c["weaker"]: say[short(w["premise"]) if "premise" in w else mark(w["function"]),w["before"],w["now"],tuple(w.get("premises_added",()))].append(w.get("about"))
    for (n,b,a,ps),k in say.items(): out(f"  {n}"+(" ("+", ".join(k)+")" if k[0] else "")+(f": {b} -> {a}" if a!=b else f": still {a}")+(", now also leans on "+"; ".join(map(short,ps)) if ps else ""))
g=collections.defaultdict(lambda:collections.defaultdict(set))
for x in I:
    if x["about"] in SAFE and x["function"]: g[x.get("was",x["status"]),tuple(x["premises"])][x["function"]].add(x["about"])
if s["accepted"]:
    out("\nSAFETY of the operations in each body (ranges, arithmetic, first write, lifetime, release, overlap), checked by the compiler for this version:")
    for (st,ps),fs in sorted(g.items(),key=lambda x:(["static","runtime","external","author","unknown"].index(x[0][0]),x[0][1])):
        out(f"  {st}: "+", ".join(map(mark,fs))+("  <- "+"; ".join(map(short,ps)) if ps else ""))
bare=[n for n in F if not any(n in fs for fs in g.values())]
if bare: out("  no such operation: "+", ".join(map(mark,bare)))
A=[(k,p) for k,p in d["premises"].items() if p["kind"]=="assert"]
if A and s["accepted"]:
    out("\nASSERTS ("+("a false one stops the program" if s["contracts"]=="check" else "a false one is undefined behavior" if s["contracts"]=="assume" else "what a false one does is not known")+"):")
    ok=[k for k,p in A if p["shown"] and not any(short(k)==short(x["function"]+": "+x["text"]) and x["premises"] for x in I if x["about"]=="stop" and x["function"])]
    giv=[k for k,p in A if p["shown"] and k not in ok]
    if ok: out("  shown never to fail: "+"; ".join(map(short,ok)))
    if giv: out("  shown never to fail as long as the ones not shown hold: "+"; ".join(map(short,giv)))
    for x in I:
        if x["about"]=="stop" and x["function"] and not x["basis"].startswith("the compiler shows"):
            l=x.get("look_at"); out(f"  NOT SHOWN: {mark(x['function'])} line {x['line'][0]}: {x['text']}"+(". May have changed: "+("next to it "+", ".join(l["changed_next_to_it"]) if l["changed_next_to_it"] else "")+("; " if l["changed_next_to_it"] and l["changed_before_it"] else "")+("before it "+", ".join(l["changed_before_it"]) if l["changed_before_it"] else "")+(". It was shown before this change." if x.get("shown_before") else "") if l else ""))
sure=[x for x in I if x["about"]=="boundary" and x["status"]=="static"]
if sure: out("\nPROMISES THAT THE COMPILER PROVES ITSELF: "+"; ".join(mark(x["function"])+": "+x["text"].split(" [")[0] for x in sure))
B=[x for x in I if x["about"]=="boundary" and x["status"]!="static"]
if B: out("\nTAKEN ON TRUST:"); [out(f"  {x.get('was',x['status'])}: {mark(x['function'])}: {x['text']}"+("  JUDGE AGAIN" if x["status"]=="expired" else "")+("  NEW" if x.get("new") or c and x["premises"][0] in c.get("premises_added",[]) else "")) for x in B]
cut=collections.defaultdict(list)
for x in I:
    if x["about"]=="answer" and x["function"]: cut[x["function"]].append(x)
if cut: out("\nDIGITS CUT OFF ON PURPOSE (that the number fits is not checked): "+"; ".join(mark(n)+f" lines {xs[0]['line'][0]}-{xs[-1]['line'][0]}"+(", next to changed "+", ".join(xs[0]["look_at"]["changed_next_to_it"]) if xs[0].get("look_at",{}).get("changed_next_to_it") else "") for n,xs in cut.items()))
if s["accepted"]: out("\nWHAT A CALL CAN WRITE, and its result where the arguments do not overlap (told by the compiler):")
for n,f in F.items() if s["accepted"] else (): out(f"  {mark(n)}: "+("unknown, "+f["unknown"] if f.get("unknown") else "writes "+(", ".join(f["may_write"]) or "nothing")+("; "+"; ".join(f["result"]) if f["result"] else "")))
M=[(n,f["may_stop"]) for n,f in F.items() if isinstance(f.get("may_stop"),dict)]
if M: out("\n"+("MAY MEET an assert that is not shown, which is undefined if false: " if s["contracts"]=="assume" else "MAY STOP the program at an assert that is not shown: ")+"; ".join(mark(n)+(" itself" if m["own"] else "")+(" and" if m["own"] and m["in_calls"] else "")+(" in a call" if m["in_calls"] else "") for n,m in M if m["own"] or m["in_calls"])+". None of them in: "+(", ".join(mark(n) for n,m in M if not m["own"] and not m["in_calls"]) or "-")+". At the entry checks for C: "+(", ".join(mark(n) for n,m in M if m["entry_check"]) or "-")+".")
if c and "expired" in c and s["accepted"]: out(f"\nHAVE TO BE JUDGED AGAIN: {c['expired']['items']} of {c['expired']['of']} items, {c['expired']['next_to_a_change']} of them next to a change.")
out("\nOUTSIDE: "+"; ".join(x["basis"] for x in I if x["status"]=="outside" and not x["function"])+".")
