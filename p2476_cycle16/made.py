import json,os,shutil,collections,re
import see
D=json.load(open('in2.json'));N=json.load(open('names.json'))
O='/home/user/NewLang_Compiler/tests/p2476/specialized/made/';shutil.rmtree(O,ignore_errors=True);os.makedirs(O)
H={'integration/live_return_native_test.py':'return','integration/live_tail_return_test.py':'return','integration/packet_fork_test.py':'fork','integration/packet_retention_test.py':'retained','p2193/run.py':'p2193','p2199/run.py':'p2199','p2524/run.py':'p2524'}
def text(h): return open('/home/user/w/inl16/'+h+'.nl').read()
def name(d):
    h=next((H[x] for x in d[1] if x in H and H[x]!='p2193'),None) or 'p2193'
    ds=[n for n in N[d[0]] if n.startswith('p2193-')] if h=='p2193' else [n for n in N[d[0]] if not n.startswith('p2193-')]
    return h+'-'+os.path.basename(ds[-1])
def sub(a,b):
    it=iter(b);return all(x in it for x in a)
rows=[];full=[];best={}
used=collections.Counter()
for d in sorted(D,key=lambda d:len(text(d[0]))):
    old=d[2][1] if d[2][0] else 'accepted';new=d[3][1] if d[3][0] else 'accepted'
    n=None
    try:n=name(d)
    except Exception:n='custody-'+os.path.basename(N[d[0]][0])
    a=b=None;note=''
    if new=='accepted':
        b=see.build('rw/in_'+d[0]+'.nl','nat/ib','30',see.new);b=[(c,see.canon(o,'01','02').strip(),e) for c,o,e in b]
        if any(x[0] or x[2] for x in b): print('BAD',n,b)
        if old=='accepted':
            a=see.build('/home/user/w/inl16/'+d[0]+'.nl','nat/ia','0',see.old);a=[(c,see.canon(o,'00','01').strip(),e) for c,o,e in a]
            ok=len(a)==len(b) and all(p[0]==q[0] and p[2]==q[2] and sub([z for z in p[1].replace('=0 ','').split()],q[1].split()) for p,q in zip(a,b))
            note='same' if ok else 'DIFF';
            if not ok:print('DIFF',n,a,b)
    full.append((n,d[0],old,new,note))
    keep=new=='accepted' or (new!='CUSTODY-TYPE-PROFILE' and old!='accepted' and (old,new) not in best)
    if not keep or old=='NODE-C-RESOURCE':continue
    best[old,new]=1
    used[n]+=1
    if used[n]>1:n=n[:-3]+f'-{used[n]}.nl'
    open(O+n,'w').write(text(d[0]));rows.append((n,old,new,b))
json.dump(rows,open('made.json','w'))
open('made-full.tsv','w').write('\n'.join('\t'.join(x) for x in sorted(full))+'\n')
print(len(rows),collections.Counter((r[1]=='accepted',r[2]=='accepted') for r in rows),collections.Counter(x[4] for x in full))
