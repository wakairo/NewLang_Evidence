"""src/*.nl の @"文字列" を Array<u8,N>{u8(..), …} に広げて good/ に置く。原本は good/ と bad/ の方。"""
import re,sys,pathlib
root=pathlib.Path(__file__).resolve().parent.parent
pat=re.compile(r'@"((?:[^"\\]|\\.)*)"')
esc={'n':10,'t':9,'"':34,'\\':92}
def lit(m,ind):
    out=[];s=m.group(1);i=0
    while i<len(s):
        if s[i]=='\\': out.append(esc[s[i+1]]);i+=2
        else: out.append(ord(s[i]));i+=1
    n=len(out); xs=['u8(%d)'%b for b in out]
    if n<=10: return 'Array<u8,%d>{%s}'%(n,', '.join(xs))
    pad=' '*(ind+4)
    rows=[', '.join(xs[k:k+16]) for k in range(0,n,16)]
    return 'Array<u8,%d>{\n%s%s\n%s}'%(n,pad,(',\n'+pad).join(rows),' '*ind)
def expand(t):
    res=[]
    for line in t.split('\n'):
        ind=len(line)-len(line.lstrip())
        res.append(pat.sub(lambda m:lit(m,ind),line))
    return '\n'.join(res)
if __name__=='__main__':
    for f in sorted((root/'src').glob('*.nl')):
        t=expand(f.read_text()); assert '@"' not in t
        (root/'good'/f.name).write_text(t)
