"""The one table of #2476: each program that needs the four entries, on main 56c8f060."""
import json,collections
R=[l.split('\t') for l in open('programs.tsv').read().splitlines()[1:]]
P={r[0]:r for r in R};out=[];K=collections.Counter()
STATE={'move':'書き換えれば移せる（宣言1行）','done':'移行ずみ（原本のまま）','lack':'一般の経路の能力不足'}
for r in R:
    if r[3]!='accepted' or '/made/' in r[0]: continue
    s='done' if r[1]=='Unrelated' else 'move' if r[4]=='accepted' else 'lack'
    out.append(('原本',r[0],STATE[s],r[2],r[5],r[4]));K['原本',s]+=1
M={m[0]:m for m in json.load(open('made.json'))};N=json.load(open('names.json'))
HASH={}
for l in open('made-full.tsv').read().splitlines():
    n,h,old,new,note=l.split('\t')
    if old!='accepted':continue
    s='move' if new=='accepted' else 'lack'
    row=next((r for r in R if '/made/' in r[0] and open('/home/user/NewLang_Compiler/'+r[0]).read()==open('/home/user/w/inl16/'+h+'.nl').read()),None)
    why=row[2] if row else ('an owner waits in an Option: ' if 'CUSTODY' in new else 'an if gives the same owner in both arms: ')+n[:-3].split('-',1)[1].replace('-',' ').replace('_',' ')
    out.append(('試験の中',n+' ('+h+')',STATE[s],why,row[5] if row else '-',new));K['試験の中',s]+=1
for x in json.load(open('intest.json')):
    if x[2][0]==0 and x[3][0]==0 and 'loan_read_ptr' in open('/home/user/w/inl16/'+x[0]+'.nl').read():
        out.append(('試験の中',x[1][0]+' ('+x[0]+')',STATE['done'],'a loan through a pointer to a local node','-','accepted'));K['試験の中','done']+=1
open('dependents.tsv','w').write('\n'.join('\t'.join(r) for r in [('所在','プログラム','状態','もとの試験の目的','実際の値と解放（確保の失敗も）','一般の経路の判定'),*out])+'\n')
print(K,len(out))
