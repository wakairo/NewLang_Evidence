# C of one function with its variables numbered by declaration, scope by scope; and the two spellings of a proved sum made one
import re
N=r'nl_(?!fn_|c_|[a-z_]*type_)[a-z_]+?_\d+(?:_\d+)*'
DEC=re.compile(r'^\s*(?!return\b|goto\b|else\b|if\b|case\b|while\b)(?:(?:const|volatile|struct|static|unsigned)\s+)*[A-Za-z_]\w*(?:\s*\*\s*|\s+)(?:(?:const|restrict)\s+|\*\s*)*('+N+r')\s*(?:=|;|\[)')
U1=re.compile(r'^(\s*)const (\w+) (nl_int_\w+)_0 = (.*);\n\s*const \w+ \3_1 = (.*);\n\s*const \w+ (nl_binary_\d+) = \(\w+\)\(\(uintmax_t\)\3_0 ([-+*/%]) \(uintmax_t\)\3_1\);$',re.M)
U2=re.compile(r'^(\s*)const uintmax_t nl_bits_(\d+) = \(\(uintmax_t\)(\w+) ([-+*]) \(uintmax_t\)(\w+)\) & UINTMAX_C\(\d+\);\n\s*const (\w+) nl_binary_\2 = .*;$',re.M)
G=re.compile(r'^\s*const _Bool (nl_division_invalid_\d+) = .*;\n(\s*const \w+ nl_binary_\d+ = )\1 \? \(abort\(\), 0\) : (.*)\(\1 \? 1 : (nl_int_\w+)\)\);$',re.M)
def forms(t):
    t,c=G.subn(r'\2\3\4);',t)
    t,a=U1.subn(r'\1const \2 \6 = \4 \7 \5;',t)
    t,b=U2.subn(r'\1const \6 nl_binary_\2 = (\6)((intmax_t)\3 \4 (intmax_t)\5);',t)
    return t,(a+b,c)
def norm(t):
    S=[{}]; k=0; o=[]; first=True
    for l in t.split('\n'):
        if first:
            for x in re.findall(N,l): S[0].setdefault(x,'v%d'%k); k+=1
            first=False
        else:
            for c in re.match(r'[\s}]*',l)[0]:
                if c=='}' and len(S)>1: S.pop()
            m=DEC.match(l)
            if m: S[-1][m[1]]='v%d'%k; k+=1
        def f(m):
            for s in reversed(S):
                if m[0] in s: return s[m[0]]
            return '?'+m[0]
        o.append(re.sub(r'\b'+N+r'\b',f,l))
        b=re.sub(r'^[\s}]*','',l)
        for c in b:
            if c=='{': S.append({})
            elif c=='}' and len(S)>1: S.pop()
    return '\n'.join(o)
