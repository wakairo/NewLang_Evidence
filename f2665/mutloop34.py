#!/usr/bin/env python3
"""本線の最後の候補（06c94376）の新しい規則を1か所ずつ壊し、乱数と手の例が気付くかを見る。
usage: mutloop34.py WORKTREE BUILD 番号..."""
import sys,subprocess,os
W,B=sys.argv[1:3]; N=sys.argv[3:]; H=os.path.dirname(os.path.abspath(__file__)); S=W+'/src/semantic_check.c'
M={
'1':('外の根を治める時に断らない','    if (!owner->authority)\n        return false;\n    for','    if (owner)\n        return false;\n    for'),
'2':('合流で Domain の違いを見ない','else if (edge->owner.domain != first->owner.domain) {','else if (!first) {'),
'3':('continue で Domain の違いを見ない','        if (!edges[i].owner.authority && holds[i] &&\n            edges[i].owner.domain != received[i].domain) {','        if (!holds && !edges[i].owner.authority) {'),
'4':('前の持ち主を終えたかを見ない','        if (holds[i] && !same[i] &&\n            (world','        if (!holds && !same[i] &&\n            (world'),
'5':('前の根を指す ptr を残す','                !refers_to_root(entry, value, received[i].root))','                !refers_to_root(entry, value, received[i].root) || holds[i])'),
'6':('次の中身を写さない','        if (!edges[i].payload)\n            continue;\n        const CopyIncoming contents','        if (!edges[i].payload || holds[i])\n            continue;\n        const CopyIncoming contents'),
'7':('直和の変種を足さない','loop->replaced_tags[slot] |= edge.tags','loop->replaced_tags[slot] ? loop->replaced_tags[slot] : (loop->replaced_tags[slot] = edge.tags)'),
'8':('構造体の方かを見ない','        if (original[i].allocation == members[1])\n            return false;','        if (!original)\n            return false;'),
'9':('合流で、いつも同じ持ち主とみる','            kept &= kept_owner(entry, edge);','            kept &= kept_owner(entry, edge) || edge;'),
'10':('共有の持ち主を、いつも前の道で選ぶ','    size_t roles[3];\n    for (size_t i = 0; i < count; ++i) {\n        const NLValueId id = results[i].value;\n        if (!nl_shared','    size_t roles[3];\n    if (nl_shared_owner_fields(before, results[0].type, roles))\n        return true;\n    for (size_t i = 0; i < count; ++i) {\n        const NLValueId id = results[i].value;\n        if (!nl_shared'),
'11':('前の道で、中身の変化を見ない','            if (nl_fixed_contains(before, root, j + 1) &&\n                !same_current_place(before->places[j], post[i]->places[j]))','            if (!post && nl_fixed_contains(before, root, j + 1))'),
'12':('同じ人でなくても同じとみる','        same[i] = holds[i] && edges[i].owner.root == received[i].root &&','        same[i] = holds[i] || (edges[i].owner.root == received[i].root) &&'),
'13':('仮引数の Domain を、分かっていても仮定で上書きする','        (c->places[root - 1].governing_domain &&\n         c->places[root - 1].governing_domain != domain))','        (!c))'),
'14':('Domain が2つでも1つ目と仮定する','return check->symbolic_domains == 1 ? 1 : 0;','return check->symbolic_domains >= 1 ? 1 : 0;'),
}
orig=open(S).read()
try:
    for n in N:
        d,a,b=M[n]
        if orig.count(a)!=1: print(n,d,'場所が',orig.count(a)); continue
        open(S,'w').write(orig.replace(a,b)); r=subprocess.run(['ninja','-C',B,'newlangc'],capture_output=True,text=True)
        if r.returncode: print(n,d,'組めない',[l for l in r.stdout.split('\n') if 'error' in l][:2]); continue
        K=B+'/newlangc'; out=[]
        for t in(['shared34.py','7','700',K],['FN','7','700',K],['loop34.py','7','500',K],['lhand34.py',K],['whole34.py',K],['neg34.py',K],['govern34.py',K]):
            o=subprocess.run(['python3',H+'/'+t[0].replace('FN','shared34.py'),*t[1:]],capture_output=True,text=True,env={**os.environ,'FN':str(int(t[0]=='FN'))}).stdout.split('\n')
            out+=[t[0].replace('34.py','')+': '+l.strip()[:130] for l in o if '!!!' in l or '食い違い' in l or '受理  ' in l or '印が悪い物' in l or '異常' in l and 'INTERNAL' not in l or ('悪' in l and ' 0 0' in l and t[0]!='lhand34.py')]
        print(('見つけた ' if out else '見逃し   ')+n,d,len(out),out[:3],flush=True)
finally: open(S,'w').write(orig)
