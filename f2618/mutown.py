"""PR 2618 の新しい所に欠陥を1つずつ入れ、道具が気付くかを見る。python3 mutown.py 組んだ版 組んだ版のworktree 作業用の写し [番号…]
作業用の写しは、worktree の写しで b/ に組んだ物。気付く＝元の版が断る物を通す、異常で終わる、Cにならない、動かして壊れる"""
import sys,subprocess,shutil,os,re,tempfile,pathlib,collections
from concurrent.futures import ProcessPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import ownfuzz,retfuzz,sumfuzz,random
K0,S,D=sys.argv[1:4]; F='src/semantic_check.c'; X='src/fixed_field.c'; C='src/c17_copy_call_internal.h'; U='src/sum.c'; R='src/raw_storage.c'
M=[('何もしない',[]),
('直和の中の、いちばん外のstructまでたどらない',[(F,'        place = outermost_place(check->context, place);\n        refresh_bindings(check, place);\n    }','        refresh_bindings(check, place);\n    }')]),
('直和を持つ名前を新しくしない',[(F,'                refresh_sum_bindings(check, root);\n                if (kind == NL_CHECKED_REPLACE)','                refresh_bindings(check, root);\n                if (kind == NL_CHECKED_REPLACE)')]),
('持ち主の欄を貸せる',[(F,'    if (!nl_product_owner_member(check->context, field))\n        return false;','    if (field || !nl_product_owner_member(check->context, field))\n        return false;')]),
('1つのreturnが終わらせたら終わったとする',[(F,'            ended = b && (j >= b->place_count || !b->places[j].live);','            if (b && (j >= b->place_count || !b->places[j].live)) break;\n            ended = k + 1 < nl_control_exits_count(exits);')]),
('returnを見ずに終わったとする',[(F,'            ended = b && (j >= b->place_count || !b->places[j].live);','            ended = b != 0;')]),
('終わらせた根を、呼ぶ側で終わったとしない',[(F,'        if (ended)\n            nl_raw_forget_root(c, j + 1);','        if (ended && !j)\n            nl_raw_forget_root(c, j + 1);')]),
('直和の外のstructを新しくしない',[(U,'    return c->places[root - 1].parent_aggregate\n               ? nl_fixed_member_changed(c, root, next)\n               : nl_sum_payload_changed(c, root);','    return nl_sum_payload_changed(c, root);')]),
('structの外の直和を新しくしない',[(X,'    return nl_sum_payload_changed(c, at);\n}\n\nNLCheckStatus nl_fixed_change(','    return NL_CHECK_OK;\n}\n\nNLCheckStatus nl_fixed_change(')]),
('場所のDomainの違いを見ない',[(F,'           (!a.live || a.governing_domain == b.governing_domain) &&\n','')]),
('腕の終わりで、持ち主が残っても断らない',[(F,'            !(edge->values[i].owner_place &&\n              edge->values[i].owner_place <= entry->place_count &&\n              nl_owner_product_type(edge, edge->values[i].type)))','            !nl_owner_product_type(edge, edge->values[i].type))')]),
('場所の無い根でも、同じ割当ての値を終わらせる',[(R,'    if (!region)\n        return;\n    for (size_t i = 0; i < c->value_count; ++i)\n        if (c->values[i].allocation_region == region)','    for (size_t i = 0; i < c->value_count; ++i)\n        if (c->values[i].allocation_region == region)')]),
('持ち主のstructの中身を確かめない',[(X,'    if (!nl_owner_product_type(c, type))\n        return ordinary_package(c, type, id, place, 0, 0);','    if (!nl_owner_product_type(c, type))\n        return ordinary_package(c, type, id, place, 0, 0);\n    if (id) return true;')]),
('ifの後で、持ち主のstructの変化を見ない',[(F,'         returning_field_update && i < check->function_place_floor; ++i)\n        if (nl_selectable_product_type(c, c->places[i].type) &&','         returning_field_update && i < check->function_place_floor; ++i)\n        if (nl_ordinary_copy_product_type(c, c->places[i].type) &&')]),
('中身のstructの値を新しくしない',[(X,'        const NLCheckStatus s = replace_member(\n            c, whole, c->places[at - 1].parent_field_index, value, &value);','        if (nl_owner_product_type(c, c->places[whole - 1].type)) return NL_CHECK_OK;\n        const NLCheckStatus s = replace_member(\n            c, whole, c->places[at - 1].parent_field_index, value, &value);')]),
('生成Cで、借りた直和の中身を確かめない',[(C,'            return copy_call_borrowed_payload(frame, ref);\n        if (!ref.occurrence_dependency &&','            return true;\n        if (!ref.occurrence_dependency &&'),(C,'    if (place.parent_sum)\n        return copy_call_borrowed_payload(frame, ref);\n    if (place.parent_aggregate)','    if (place.parent_sum)\n        return true;\n    if (place.parent_aggregate)')]),
]
def text(j):
    k,s=j
    if k=='s': return ownfuzz.M.sub(r'\2',sumfuzz.G(random.Random(s)).prog())
    return ownfuzz.M.sub(r'\2',ownfuzz.G(random.Random(s)).prog()) if k=='o' else retfuzz.gen(s)
def v(a):
    K,j=a; t=text(j); d=tempfile.mkdtemp(); p=d+'/a.nl'; open(p,'w').write(t)
    q=subprocess.run([K,'--check',p],capture_output=True,text=True); m=re.search(r'error\((\w+)\)\[([^\]]+)\]',q.stderr)
    r='受理' if not q.returncode else ('断る' if m and m[1] in('precision','semantic','unsupported') else '異常')
    if r=='受理' and subprocess.run([K,'--emit-c-library',d+'/x',p],capture_output=True).returncode: r='Cにならない'
    subprocess.run(['rm','-rf',d]); return r
J=[('o',610000+i) for i in range(3000)]+[('r',700000+i) for i in range(1000)]+[('s',800000+i) for i in range(2500)]
if __name__=='__main__':
    P=str(pathlib.Path(S)/'tests/p2557/places.py')
    with ProcessPoolExecutor(4) as ex:
        base=list(ex.map(v,[(K0,j) for j in J],chunksize=20)); print('元の版',collections.Counter(base),flush=True)
        for i,(n,E) in enumerate(M):
            if sys.argv[4:] and str(i) not in sys.argv[4:]: continue
            for g in(F,X,C,U,R): shutil.copyfile(S+'/'+g,D+'/'+g)
            ok=True
            for f,a,b in E: s=open(D+'/'+f).read(); ok&=s.count(a)==1; open(D+'/'+f,'w').write(s.replace(a,b))
            if not ok: print(i,n,'当てはまらない',flush=True); continue
            q=subprocess.run(['ninja','-C',D+'/b','newlangc'],capture_output=True,text=True)
            if q.returncode: print(i,n,'組めない',re.findall('error:.*',q.stdout)[:2],flush=True); continue
            k=D+'/b/newlangc'; w=list(ex.map(v,[(k,j) for j in J],chunksize=20)); c=collections.Counter(a+'→'+b for a,b in zip(base,w) if a!=b)
            e=[j for j,a,b in zip(J,base,w) if a!='受理' and b!='断る'][:3]
            p=subprocess.run(['python3',P,k,'gcc-14','address,undefined'],capture_output=True,text=True)
            print(i,n,'|',dict(c),e,'| 作者の試験',p.returncode,(p.stdout+p.stderr).strip().split('\n')[-1][:110],flush=True)
