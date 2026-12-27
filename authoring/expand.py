"""Expands @"text" in a template to an Array<u8,N> literal, 14 bytes a line."""
import re,sys,pathlib
def one(m):
    raw=m.group(1); out=[]; i=0
    while i<len(raw):
        c=raw[i]
        if c=='\\': i+=1; c={'n':'\n','t':'\t'}.get(raw[i],raw[i])
        out.append(ord(c)); i+=1
    e=['u8(%d)'%x for x in out]
    if len(e)<=14: return 'Array<u8,%d>{%s}'%(len(e),', '.join(e))
    rows=[', '.join(e[k:k+14]) for k in range(0,len(e),14)]
    return 'Array<u8,%d>{\n        %s\n    }'%(len(e),',\n        '.join(rows))
s=pathlib.Path(sys.argv[1]).read_text()
pathlib.Path(sys.argv[2]).write_text(re.sub(r'@"((?:[^"\\]|\\.)*)"',one,s))
