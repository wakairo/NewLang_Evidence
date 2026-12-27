exec(open('/tmp/v.py').read().split("for e,t in")[0])
X='fn t(v: bool) -> bool { v }\nstruct P { done: bool, k: usize }\n'
for b in ['!p','!!p','!!!p','!t(p)','!p && q','p && !q || !r','!{ a == b }','!{ p && q }','let w = P { done: p, k: a }; !w@done','let w = P { done: p, k: a }; !!w@done && q','!p == q','!a < b','!a','!w','!a == b','!-a','! p','p != !q']:
    r=one(b,'bool',None,X); print(b,'|','CHECK ok' if 'backend' in r else r)
