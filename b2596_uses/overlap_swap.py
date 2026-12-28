#!/usr/bin/env python3
"""A caller gives two parameters that may be the same place without the same name; the new implementation is only safe
when they are apart. The record must not leave such a caller alone.  usage: overlap_swap.py <newlangc> <workdir>"""
import sys
from uses import *
D="struct W { a: usize, b: usize }\nstruct X { w: W, k: usize }\n"
LEAF={"ref<write,usize>":"{}","ref<read,usize>":"{}","ref<write,W>":"{}@a","ref<read,W>":"{}@a","ref<write,X>":"{}@w@a","ref<read,X>":"{}@w@a","span<write,usize>":"element({}, usize(0))","span<read,usize>":"element({}, usize(0))","span<write,W>":"element({}, usize(0))@a","span<read,W>":"element({}, usize(0))@a"}
def body(ta,tb,bad):
    i="".join(f"if (len({n}) == usize(0)) {{ return usize(0); }} else {{ unit }}; " for n,t in(("a",ta),("b",tb)) if t.startswith("span"))
    def place(n,t):
        s=LEAF[t].format(n)
        if s.startswith("element") and "@" in s: e,f=s.split("@"); return f"let {n}e = {e}; ",f"{n}e@{f}"
        if s.count("@")==2: x,y,z=s.split("@"); return f"let {n}w = {x}@{y}; ",f"{n}w@{z}"
        return "",s
    p,x=place("a",ta); q,y=place("b",tb)
    return i+p+q+f"if (read({x}) == usize(0)) {{ return usize(0); }} else {{ unit }}; "+(f"store({y}, usize(0)); " if bad else "")+f"usize(9) / read({x})"
U,W,X="usize","W","X"; w=lambda t:f"ref<write,{t}>"; r=lambda t:f"ref<read,{t}>"
CASES=[ # name, caller parameters, statements, argument a, argument b, type of a, type of b
("two elements, same index","s: span<write,usize>","if (len(s) == usize(0)) { return usize(0); } else { unit }; let x = element(s, usize(0)); let y = element(s, usize(0));","x","y",w(U),w(U)),
("two elements, unknown indexes","s: span<write,usize>, i: usize, j: usize","if (i >= len(s) || j >= len(s)) { return usize(0); } else { unit }; let x = element(s, i); let y = element(s, j);","x","y",w(U),w(U)),
("two elements, written in the call","s: span<write,usize>, i: usize, j: usize","if (i >= len(s) || j >= len(s)) { return usize(0); } else { unit };","element(s, i)","element(s, j)",w(U),w(U)),
("one read, one write","s: span<write,usize>, i: usize, j: usize","if (i >= len(s) || j >= len(s)) { return usize(0); } else { unit };","element(s, i)","element(s, j)",r(U),w(U)),
("struct and its field","z: ref<write,W>","","z","z@a",w(W),w(U)),
("field and its struct","z: ref<write,W>","","z@a","z",w(U),w(W)),
("struct and a field by name","z: ref<write,X>","let y = z@w;","z","y",w(X),w(W)),
("two names of one field","z: ref<write,W>","let x = z@a; let y = z@a;","x","y",w(U),w(U)),
("a new name of the parameter","z: ref<write,W>","let y = z;","z","y",w(W),w(W)),
("span and its element","s: span<write,usize>, i: usize","if (i >= len(s)) { return usize(0); } else { unit };","s","element(s, i)","span<write,usize>",w(U)),
("span and a part of it","s: span<write,W>, i: usize","if (i > len(s)) { return usize(0); } else { unit };","s","subspan(s, usize(0), i)","span<write,W>","span<write,W>"),
("the same span twice","s: span<write,usize>","","s","s","span<write,usize>","span<write,usize>"),
("read half and write half","s: span<write,usize>","","s","s","span<read,usize>","span<write,usize>"),
("apart: two fields","z: ref<write,W>","","z@a","z@b",w(U),w(U)),
("apart: two parameters","x: ref<write,usize>, y: ref<write,usize>","","x","y",w(U),w(U)),
]
if __name__=="__main__":
    ck=Checker(sys.argv[1],sys.argv[2]); miss=power=0
    for deep in(0,1):
        for name,ps,st,a,b,ta,tb in CASES:
            g=lambda bad:f"fn g(a: {ta}, b: {tb}) -> usize {{ {body(ta,tb,bad)} }}"
            s=D+g(False)+"\n"+(f"fn h(a: {ta}, b: {tb}) -> usize {{ g(a, b) }}\n" if deep else "")+f"fn f({ps}) -> usize {{ {st} {'h' if deep else 'g'}({a}, {b}) }}\n"
            if not ck(s)[0]: print(f"{name:36} {'through h' if deep else 'direct   '} the first program is refused",ck(s)[1][:90]); continue
            u=Uses(s,ck); over={"g":g(True)}; alone=ck(D+over["g"])[0]; R=u.record(("f",())); omit=u.survives(("f",()),over); ok=ck(u.join([over.get(n,t) for n,t in u.text0.items()]))
            power+=not ok[0] and alone; bad=omit and not ok[0]; miss+=bad
            print(f"{name:36} {'through h' if deep else 'direct   '} B alone {'passes' if alone else 'REFUSED'} | record {R} | {'left alone' if omit else 'again'} | today {'passes' if ok[0] else 'refuses '+ok[1][ok[1].find('['):][:28]} {'<== MISS' if bad else ''}")
    print("swaps that today refuses while B alone passes:",power,"| misses:",miss)
