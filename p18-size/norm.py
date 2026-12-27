import re
P=re.compile(r'\b(nl_(?!fn_|type_|sum_)[a-z_]*?)(\d+)\b')
def norm(t):
    out=[]; seen={}
    for l in t.split('\n'):
        if l and not l[0].isspace() and l[0] not in '{}#/': seen={}
        def g(m):
            d=seen.setdefault(m[1],{}); return m[1]+'#%d'%d.setdefault(m[2],len(d))
        out.append(P.sub(g,l))
    return '\n'.join(out)
