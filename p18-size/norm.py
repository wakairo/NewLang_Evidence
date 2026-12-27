import re
P=re.compile(r'\b(nl_(?!fn_|type_|sum_)[a-z_]*?)(\d+)\b')
D=re.compile(r'(\b(?:const )?[\w ]+?\*?\s*(?:const )?)\b(nl_local_)(\d+)( = |;|, |\))')
DECL=re.compile(r'^\s*(?:const )?(?:u?int\w*|size_t|_Bool|nl_type_\d+|nl_heap_array|nl_\w+)[ *]+(?:const )?nl_local_(\d+)(?: =|;)')
def norm(t):
    """Renames the variables of each function in the order of their declarations."""
    out=[]; seen={}; n=0
    for l in t.split('\n'):
        if l and not l[0].isspace() and l[0] not in '{}#/': seen={}; n=0
        m=DECL.match(l); fresh=None
        if m: n+=1; fresh=(m[1],n)
        def g(m):
            nonlocal n
            if fresh and m[1]=='nl_local_' and m[2]==fresh[0] and m.start()<l.index('=') if '=' in l else False:
                return 'nl_local_#%d'%fresh[1]
            d=seen.setdefault(m[1],{})
            if m[2] not in d: n+=1; d[m[2]]=n
            return m[1]+'#%d'%d[m[2]]
        q=P.sub(g,l)
        if fresh: seen.setdefault('nl_local_',{})[fresh[0]]=fresh[1]
        out.append(q)
    return '\n'.join(out)
