#!/usr/bin/env python3
"""The line that was fixed in #2568 before the compiler wrote any record. THE RECORDS HERE ARE WRITTEN BY HAND: they try follow.py, not the compiler."""
import json,os,tempfile,copy
import follow
P="?Sealed@root*@seal"; E={"all":True,"writes":[]}; ab={"Sealed":["a","b"],"Vacant":["a","b"]}; once={"a":"once","b":"once"}
join={"outcome":"join","in":"go","at":"31:9","value":"k","from":ab,"whole":True,"domain":"own","unchanged":["a","b"],"rest":once,"facts":{P:[5,6]},"effects":E,"unknown":None}
ret={"outcome":"return","in":"choose","at":"30:1","from":ab,"whole":True,"domain":"own","unchanged":["a","b"],"rest":once,"facts":{},"effects":E,"unknown":None}
call={"call":"choose","in":"go","at":"33:9","value":"k","actuals":{"a":"a","b":"b"},"given":{"a":{P:[5,5]},"b":{P:[6,6]}}}
def but(r,**k): r=copy.deepcopy(r); r.update(k); return r
def less(r,*k): return {a:b for a,b in r.items() if a not in k}
ok="goes on"; G="gone"; U="not known"
#        name                after                                                whole rest from facts writes
CASES=[("extracted",         [ret,call],                                           ok,ok,ok,ok,ok),
 ("same text",               [join],                                               ok,ok,ok,ok,ok),
 ("arms swapped",            [but(ret),call],                                      ok,ok,ok,ok,ok),
 ("forgets to close one",    [{"refused":"P5-SCOPE-OBLIGATION"}],                   G,G,G,G,G),
 ("gives a new one, 9",      [but(ret,**{"from":{"Sealed":["new"],"Vacant":["new"]}},facts={P:[9,9]}),call], ok,ok,G,G,ok),
 ("new one, no facts",       [but(ret,**{"from":{"Sealed":["new"]}}),call],         ok,ok,G,G,ok),
 ("writes elsewhere",        [but(ret,effects={"all":True,"writes":["log[]"]}),call],ok,ok,ok,ok,G),
 ("arguments 5 and 200",     [ret,but(call,given={"a":{P:[5,5]},"b":{P:[200,200]}})],ok,ok,ok,G,ok),
 ("another owner goes in",   [ret,but(call,actuals={"a":"a","b":"c"})],             ok,G,G,ok,ok),
 ("writes into a first",   [but(ret,unchanged=["b"]),call],                         ok,ok,ok,G,ok),
 ("not told if written",   [less(ret,"unchanged"),call],                          ok,ok,ok,G,ok),
 ("written, and told 200", [but(ret,unchanged=["b"],facts={P:[6,200]}),call],       ok,ok,ok,G,ok),
 ("written, told 5 or 6",  [but(ret,unchanged=["b"],facts={P:[5,6]}),call],         ok,ok,ok,ok,ok),
 ("an outer Domain",       [but(ret,domain="a"),call],                             G,ok,ok,ok,ok),
 ("Domain is not told",    [less(ret,"domain"),call],                             G,ok,ok,ok,ok),
 ("no from",                 [less(ret,"from"),call],                              ok,ok,G,G,ok),
 ("no given facts",          [ret,less(call,"given")],                             ok,ok,ok,G,ok),
 ("effects not all",         [but(ret,effects={"all":False,"writes":[]}),call],     ok,ok,ok,ok,G),
 ("whole is false",          [but(ret,whole=False),call],                          G,ok,ok,ok,ok),
 ("one is not told of",      [but(ret,rest={"a":"once"}),call],                     ok,G,ok,ok,ok),
 ("one ends twice",          [but(ret,rest={"a":"once","b":"twice"}),call],         ok,G,ok,ok,ok),
 ("a reason is given",       [but(less(ret,"from","whole","rest","facts","effects"),unknown="in a cycle of calls"),call],U,U,U,U,U),
 ("a reason, fields too",  [but(ret,unknown="an owner with links"),call],           U,U,U,U,U),
 ("no word on unknown",    [less(ret,"unknown"),call],                            U,U,U,U,U),
 ("no record of the callee", [call],                                               U,U,U,U,U),
 ("two records for a place", [ret,ret,call],                                       U,U,U,U,U),
 ("nothing",                 [],                                                   U,U,U,U,U)]
def run(a,b):
    f=[]
    for r in(a,b):
        t=tempfile.NamedTemporaryFile("w",suffix=".jsonl",delete=False); t.write("".join(json.dumps(x)+"\n" for x in r)); t.close(); f.append(t.name)
    try: return follow.main([*f,"go","k"])
    finally: [os.remove(x) for x in f]
bad=0
for n,after,*want in CASES:
    got=run([join],after); s=[x[1] for x in got]; bad+=s!=want; print("ok  " if s==want else "BAD ",n,"" if s==want else got)
back=run([ret,call],[join]); s=[x[1] for x in back]; bad+=s!=[ok]*5; print("ok  " if s==[ok]*5 else "BAD ","put back in place")
print(len(CASES)+1,"cases by hand,",bad,"wrong"); raise SystemExit(bool(bad))
