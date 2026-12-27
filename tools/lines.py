"""Turns the hand-written places in expect/bad.json into line numbers."""
import json,pathlib
def lines(root):
    exp=json.loads((root/'expect/bad.json').read_text()); out={}
    for k,e in exp.items():
        s=(root/'cases/bad'/(k+'.nl')).read_text(); got=set()
        for a in e['at']:
            assert s.count(a)==1,(k,s.count(a),a)
            i=s.index(a); got.add(s.count('\n',0,i)+1+e.get('skip',0))
        for a in e.get('to_end_of',[]):
            assert s.count(a)==1,(k,s.count(a),a)
            i=s.index(a)+len(a); got|=set(range(min(got),s.count('\n',0,i)+2))
        out[k]=sorted(got)
    return out
if __name__=='__main__':
    root=pathlib.Path(__file__).resolve().parent.parent
    for k,v in lines(root).items(): print(k,v)
