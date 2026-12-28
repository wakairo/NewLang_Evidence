"""Can the check of today show, at each call, what the called function asserts about its parameters?
usage: shelf.py <newlangc> <workdir> shelf.nl (without its //@ lines). One question per run; the assertions stay where they are."""
import sys,subprocess,re
cc,wd,src=sys.argv[1:4]; S=open(src).read()
def q(p): return f"if ({p}) {{ unit }} else {{ let hv_z = hv_u8() - u8(1); unit }}; "
def fn(s,name):
    a=re.search(r'^(export\(c\) )?fn '+name+r'\(',s,re.M).start(); b=s.index("\n}",a)+2; return a,b
def ask(caller,anchor,setup,p,base=S,nth=0):
    a,b=fn(base,caller); t=base[a:b]; i=-1
    for _ in range(nth+1): i=t.index(anchor,i+1)
    i=max(t.rfind("\n",0,i)+1,0); t=t[:i]+setup+q(p)+t[i:]
    s="unchecked extern(c) fn hv_u8() -> u8;\n"+base[:a]+t+base[b:]
    f=wd+"/q.nl"; open(f,"w").write(s); r=subprocess.run([cc,"--errors=one","--check",f],capture_output=True,text=True); m=(r.stdout+r.stderr).split("\n")[0].replace(f,"")
    ok=r.returncode==0
    if not ok and "INTEGER-ARITHMETIC-PRECISION" not in m: m="?? "+m
    return "shown" if ok else "not shown" if not m.startswith("??") else m[:160]
r=subprocess.run([cc,"--check",src],capture_output=True,text=True); assert r.returncode==0,r.stderr+r.stdout
B=S.replace("    let n = len(text);\n    loop (i = usize(0), count","    let n = len(text); let hs = len(heads); assert(hs > usize(0));\n    loop (i = usize(0), count")
assert B!=S
Q=[("unlink","set_item(items, p","let hl = len(items); ","p < hl","set_item: i < len(items)"),
("set_times","set_item(items, i","let hl = len(items); ","i < hl","set_item: i < len(items)"),
("add_tag","set_item(items, count","let hl = len(items); ","count < hl","set_item: i < len(items)"),
("find","unlink(text","let hl = len(heads); ","slot < hl","unlink: slot < len(heads)"),
("add_tag","let k = find(","let hl = len(heads); ","slot < hl","find: slot < len(heads)"),
("drop_tag","let k = find(","let hl = len(heads); let hs = hash(t) % slots; ","hs < hl","find: slot < len(heads)"),
("add_tag","set_times(items","let hl = len(items); ","i < hl","set_times: i < len(items)"),
("drop_tag","if (k > usize(0))","let hl = len(items); ","k <= hl","set_times: k - 1 < len(items)"),
("read_all","let size = get_size","let hr = subspan(text, i + usize(1), left - usize(1)); let hl = len(text); ","hl >= usize(2)","get_size: 2 <= len(t)"),
("read_all","let size = get_size","let hl = len(text); ","i + usize(3) <= hl","get_size: i <= len(t) - 2"),
("read_all","let now = if","let hl = len(text); ","at <= hl","add_tag, drop_tag: at <= len(text)"),
("read_all","let now = if","let hl = len(text); ","at <= hl && size <= hl - at","add_tag, drop_tag: size <= len(text) - at"),
("read_all","let now = if","let hl = len(heads); ","hl > usize(0)","add_tag, drop_tag: 0 < len(heads)"),
("write_all","put2(out","let hl = len(out); ","hl >= usize(2)","put2: 2 <= len(t)"),
("write_all","put2(out","let hl = len(out); ","hl >= usize(2) && used <= hl - usize(2)","put2: i <= len(t) - 2"),
("write_all","put4(out","let hl = len(out); ","hl >= usize(4)","put4: 4 <= len(t)"),
("write_all","put4(out","let hl = len(out); let hu = used + usize(2); ","hl >= usize(4) && hu <= hl - usize(4)","put4: i <= len(t) - 4"),
("run","let wrote = loan_read","let hl = loan_read(items) { |a| len(array_span(a)) }; ","count <= hl","write_all: count <= len(items)"),
]
for c,an,se,p,name in Q: print(f"{c:10} -> {name:45} {ask(c,an,se,p)}")
print("with the premise 0 < len(heads) written once more, at read_all:",ask("read_all","let now = if","let hl = len(heads); ","hl > usize(0)",B))
print("and read_all's own premise, at run:",ask("run","let End","let hl = loan_read(heads) { |a| len(array_span(a)) }; ","hl > usize(0)",B))
