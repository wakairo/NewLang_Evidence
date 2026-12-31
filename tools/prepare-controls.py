"""Create independently named controls from public sources, with pre-run expectations."""
from pathlib import Path
import json
import sys

root, output = (Path(x) for x in sys.argv[1:])
output.mkdir(exist_ok=True)
declarations = (root/'public/mainline/fixtures/adjacent-binding.nl').read_text().split('export(c) fn pick')[0]
cases = {}
def put(name,body,kind,expect,returns=None,masks=None):
    (output/(name+'.nl')).write_text(declarations+body)
    cases[name]={'entry':kind,'purpose':expect,'returns':returns,'masks':masks}

sequence='''    let first = open_letter(u8(5));
    let second = open_letter(u8(6));
'''
renew='''fn renew(first: Cabinet, second: Cabinet) -> Cabinet {
    let old_first = close_letter(first);
    let old_second = close_letter(second);
    BODY
}
export(c) fn pick(i: u8) -> u8 {
'''+sequence+'''    let fresh = renew(first, second);
    close_letter(fresh)
}
'''
for name,body in [
    ('producer-direct','open_letter(u8(7))'),
    ('producer-bound','let fresh = open_letter(u8(7)); fresh'),
    ('producer-rebound','let fresh = open_letter(u8(7)); let forwarded = fresh; forwarded'),
    ('producer-explicit-return','return open_letter(u8(7));'),
]:
    put(name,renew.replace('BODY',body),'producer', 'accept-normal' if 'explicit' not in name else 'observe-return',
        {'0':7,'1':7,'2':7,'3':7,'4':0,'5':0,'6':0,'7':0}, list(range(8)))
put('producer-old-live',renew.replace('let old_second = close_letter(second);','unit;').replace('BODY','open_letter(u8(7))'),
    'producer','reject')
put('producer-arm-only','''fn renew(first: Cabinet, i: u8) -> Cabinet {
    if (i < u8(3)) { first }
    else { let old = close_letter(first); open_letter(u8(7)) }
}
export(c) fn pick(i: u8) -> u8 {
    close_letter(renew(open_letter(u8(5)), i))
}''','producer','reject-deferred')
# A fresh but unrelated Domain is not the producer's retained root.
broken=declarations.replace('fn open_letter(v:', 'fn issue_bad(v:').replace(
    'Cabinet::Sealed(Claim { root: root, room: room, rule: rule })',
    'let other = lifetime_domain(); Cabinet::Sealed(Claim { root: root, room: room, rule: other })')
assert broken!=declarations
(output/'producer-wrong-domain.nl').write_text(broken+'''
fn renew(first: Cabinet) -> Cabinet { let old = close_letter(first); issue_bad(u8(7)) }
fn main() -> unit { unit }
''')
cases['producer-wrong-domain']={'entry':'main','purpose':'reject','returns':None,'masks':None}

branch='''export(c) fn pick(i: u8) -> u8 {
'''+sequence+'''    let selected = if (i < u8(3)) { let closed = close_letter(second); first }
                   else { let closed = close_letter(first); second };
    let value = close_letter(selected);
    AFTER
}
'''
put('bound-result-used',branch.replace('AFTER','assert(value <= u8(6)); value'),'choice','accept-normal',
    {'left':5,'right':6},list(range(4)))
put('consumed-owner-reused',branch.replace('AFTER','close_letter(selected)'),'choice','reject')
put('both-terminated-before-choose',branch.replace('let selected = if',
    'let old = close_letter(first); let selected = if').replace('AFTER','value'),'choice','reject')
put('missing-peer-close',branch.replace('let closed = close_letter(second);','unit;').replace('AFTER','value'),
    'choice','reject')
put('same-scope-redeclared',branch.replace('AFTER','let selected = u8(9); value'),'choice','reject')
put('nested-scope-shadow',branch.replace('AFTER','{ let selected = u8(9); assert(selected == u8(9)); }; value'),
    'choice','accept-normal',{'left':5,'right':6},list(range(4)))
put('callee-shadowed',branch.replace('let selected = if','let close_letter = u8(3); let selected = if').replace('AFTER','value'),
    'choice','reject')

# Producer success followed by real early Return must never cause a second terminal.
early='''export(c) fn pick(i: u8) -> u8 {
    let source = open_letter(u8(5));
    let chosen = if (i < u8(3)) { let done = close_letter(source); return u8(8); }
                 else { source };
    let answer = close_letter(chosen);
    answer
}
'''
put('early-return',early,'early','accept-normal',{'left':8,'right':5},[0,1])
(output/'plan.json').write_text(json.dumps(cases,indent=2,sort_keys=True)+'\n')
