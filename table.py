"""Records tests/p2476/programs.tsv from the old route and checks the new one against it."""
import json,re,subprocess,sys
sys.path.insert(0,'.')
import see,purpose
T='/home/user/NewLang_Compiler/'
R={l.split('\t')[0]:l.rstrip('\n').split('\t') for l in open('study.tsv')}
WHY={'P6-AVAILABILITY-JOIN':'the arms of an if leave different owners','UNREACHED-ARM-END':'an arm that does not run has no known pointer to end','RESULT-MATCH-CONTINUATION':'the arms of a match inside a loan give an owner','P5-AGGREGATE-FIELD':'an owner names a member twice','P3-WRITE-REF-REQUIRED':'replace takes a value that is not a write reference','P5-SCOPE-OBLIGATION':'an owner is still held when its scope ends','P3-USE-AFTER-CONSUME':'an owner is used after it moved','P3-TYPE-MISMATCH':'a value has another type','ALLOCATED-DOMAIN-MISMATCH':'a pointer is used with the domain of another node','P5-DUPLICATE-BINDING':'a name is bound twice','P8-EXIT-DEPENDENCY':'a reference leaves its loan','P4-ALLOCATION-MISMATCH':'a node is released with the Allocation of another node','P3-REF-CONFLICT':'a node ends while a loan of it is live','P3-UNKNOWN-BINDING':'a name is not bound','FIELD-UNKNOWN-FIELD':'a struct has no such field','P13-IF-OPEN':'an arm of an if leaves a loan or an owner open','P13-JOIN-PRECISION':'the arms of an if leave different owners','ALLOCATED-EXHAUSTIVENESS':'a match over a request lacks an arm','P9-RETURN-TYPE':'a function returns another type','P13-IF-RESULT':'the arms of an if give different types','USIZE-ADDITION-PRECISION':'an addition has no proved bound','P5-DISCARDABLE-REQUIRED':'an owner is dropped as a statement','P3-STALE-POINTER':'a pointer is used after its node ended','ALLOCATED-CAPTURED-JOIN-PRECISION':'an arm of a match over a request consumes an outer owner','P14-CONTINUE-TYPE':'continue has a value of another type','P5-AGGREGATE-FIELD-COUNT':'an owner lacks a member','P5-FIELD-TYPE':'a link leads to another type'}
NAMES={'tests/generated/p2193/0d4d4b34e98d.nl':'the owner waits in two locals during other work','tests/generated/p2193/09b84251aa29.nl':'an owner passes through three calls','tests/generated/p2193/3c788ef80a06.nl':'an owner passes through one call','tests/p1312/control.nl':'one write instead of the loop'}
out=['\t'.join(('program','declares','purpose','before','now','what it does'))]
def events(s): # node content and numbers of the old C, in the words of watch.c
    s=re.sub(r'F(\d+)\[(\S+) (\d+)\]',lambda m:f'F{m[1]}( {m[2].replace("LOCAL","@local")} {m[3]} )',s)
    return re.sub(r'=(\d+)',r'\1',s)
seen={f:(a,b) for f,a,b in json.load(open('see.json'))}
P=[x for x in open('/tmp/ptr17.txt').read().split()]
C=json.load(open('ptr.json')); n=0
for f in sorted([*R,*P]):
    if f in P: a,b=C[f];ch,before,now='Unrelated','accepted','accepted'
    else:
        r=R[f];ch='LiveTail';before='accepted' if r[1]=='0' else r[2];now='accepted' if r[7]=='0' else r[8];a,b=seen.get(f,(None,None))
    if before=='accepted': why=purpose.text(f)
    elif now=='accepted': why='outside the old route: '+' '.join(w for w in re.split(r'[-_]',NAMES.get(f,f.split('/')[-1][:-3])) if w not in('negative','unsupported','regression','v2','N','U','A','D'))
    else: why=WHY.get(now)
    if why is None: why='?'+f if now=='accepted' else '!'+now
    out.append('\t'.join((f,ch,why,before,now,' | '.join(events(q[1]) for q in b) if b else '-')))
for n,old,new,b in sorted(json.load(open('made.json'))):
    words=' '.join(re.split(r'[-_]',n[:-3])[1:]).replace(' 2','')
    kind={'fork':'an if picks who releases the returned owner: ','retained':'the caller keeps the returned owner in a local: ','return':'a function detaches a node and returns its owner: ','p2193':'an owner passes through calls and locals: ','p2524':'a function detaches a node and returns its owner: '}[n.split('-')[0]]
    why=kind+words if new=='accepted' else WHY.get(new,'!'+new)
    out.append('\t'.join(('tests/p2476/specialized/made/'+n,'LiveTail',why,old,new,' | '.join(events(q[1]) for q in b) if b else '-')))
open('programs.tsv','w').write('\n'.join(out)+'\n')
print(len(out)-1)
