"""Small helpers to edit the C test files."""
import re,sys
from pathlib import Path
class F:
    def __init__(s,p): s.p=Path(p); s.t=s.p.read_text()
    def rmfn(s,*names):
        for n in names:
            m=re.search(r'^(?:static|void|bool|NLCheckStatus|int)[^;{}()]*\b'+n+r'\([^;{]*\)\n?\s*\{',s.t,re.M)
            assert m,(s.p,n)
            a=m.start(); e=s.t.index('\n}\n',m.end()-1)+3
            # leading comment
            c=re.search(r'(/\*(?:(?!\*/).)*\*/\n)$',s.t[:a],re.S)
            if c: a=c.start(1)
            s.t=s.t[:a]+s.t[e:]
        return s
    def sub(s,a,b,n=1):
        c=s.t.count(a); assert c==n,(s.p,c,a)
        s.t=s.t.replace(a,b); return s
    def cut(s,a,b,new=''):
        """from first char of a up to (not including) b"""
        assert s.t.count(a)==1,(s.p,s.t.count(a),a)
        i=s.t.index(a); j=s.t.index(b,i); s.t=s.t[:i]+new+s.t[j:]; return s
    def rx(s,a,b,n=None):
        s.t,c=re.subn(a,b,s.t,flags=re.M); assert c and (n is None or c==n),(s.p,a,c); return s
    def noinc(s): return s.sub('#include "newlang/checked_c_node.h"\n','')
    def save(s): s.p.write_text(s.t)
