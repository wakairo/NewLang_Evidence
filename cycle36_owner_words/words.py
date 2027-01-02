"""words.py COMPILER REST_DIR: gives each function that takes or returns an owner a body that does only what its words would tell
(which owners are handed back, which are ended, what is new), and asks whether the caller still passes (#2596, cycle 36)."""
import sys,re,os,glob,subprocess,collections
V=os.path.abspath(sys.argv[1]); OUT='/tmp/words'; os.makedirs(OUT,exist_ok=True)
MAX={'u8':255,'u16':65535,'u32':2**32-1,'u64':2**64-1,'usize':2**64-1,'i8':127,'i16':32767,'i32':2**31-1,'i64':2**63-1}
def funcs(s):
    out=[]
    for m in re.finditer(r'(?m)^fn (\w+)\(',s):
        i=m.end(); d=1
        while d: d+={'(':1,')':-1}.get(s[i],0); i+=1
        b=s.index('{',i); j=b; d=0
        while 1:
            d+={'{':1,'}':-1}.get(s[j],0); j+=1
            if not d: break
        out.append((m[1],s[m.end():i-1],s[i:b],b,j))
    return out
def split(a):
    o=[];d=0;c=''
    for ch in a:
        d+={'<':1,'(':1,'>':-1,')':-1}.get(ch,0)
        if ch==',' and not d: o.append(c);c=''
        else: c+=ch
    return [tuple(x.strip() for x in y.split(':',1)) for y in o+[c] if y.strip()]
def words(s):
    used=collections.Counter(); types=set(); ed=[]
    fields={m[1]:dict(split(m[2])) for m in re.finditer(r'struct (\w+) \{([^}]*)\}',s)}
    for n,a,r,b,j in funcs(s):
        k=re.match(r'[a-z]+',n)[0]; body=s[b:j]; ps=split(a); new=None
        if k in('choose','pick'): new=re.sub(r'^\{ if \(\w+\)','{ if (w_coin())',body)
        elif k=='keep': new='{ '+ps[0][0]+' }'
        elif k=='turns' and 'LifetimeDomain' in r: new='{ '+ps[0][0]+' }'
        elif k=='turns':
            m=re.search(r'let (\w+) \{[^}]*\} = o;.*?(?=continue\((.*?\}), )',body,re.S)
            if m:
                c=re.search(r'continue\((\w+ \{[^}]*\})',body)[1]
                new='{ let o = '+ps[0][0]+'; '+m[0]+' '+c+' }'
                new=re.sub(r'store\((\w+@\w+), (\w+)\((\d+)\)\)',lambda z:(types.add(z[2]),f'store({z[1]}, w_{z[2]}({z[2]}({z[3]})))')[1],new)
        elif k in('own','make'):
            t=dict(ps).get('v')
            if t in MAX: types.add(t); new=re.sub(r'(: )v(?=[ ,}])',rf'\1w_{t}(v)',body)
        if new and new!=body: ed.append((b,j,new)); used[k]+=1
    for b,j,new in reversed(ed): s=s[:b]+new+s[j:]
    s+='\nfn w_coin() -> bool { match try_allocate_one<u8>() { None => { false }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); true }, } }\n'
    for t in types: s+=f'fn w_{t}(v: {t}) -> {t} {{ if (w_coin()) {{ v }} else {{ if (w_coin()) {{ {t}(0) }} else {{ {t}({MAX[t]}) }} }} }}\n'
    return s,used
if __name__=='__main__':
    L=[l.split('\t') for l in open('/mnt/project-files/track-t-right1539/rest-LIST.tsv')][1:]
    C=collections.Counter(); U=collections.Counter(); bad=[]
    for l in L:
        if not re.search('owner|LifetimeD|takes a ptr',l[4]) or not l[0].startswith('t/public'): continue
        s,u=words(open(os.path.join(sys.argv[2],l[0])).read()); f=f'{OUT}/{os.path.basename(l[0])}'; open(f,'w').write(s); U+=u
        p=subprocess.run([V,'--check',f],capture_output=True,text=True); C[p.returncode]+=1
        if p.returncode: bad.append((l[0],l[2],p.stderr.split('\n')[0][-200:]))
    print('exit codes',dict(C),'bodies replaced',dict(U)); [print(*x) for x in bad[:30]]
