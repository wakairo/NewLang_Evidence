"""Mの重なり方の確かめ（way_holds ほか）を1か所ずつ外したコンパイラを作る。python3 waycuts36.py 元の木 出力先 [名前…]（元は no-bodies-with-ways.diff を当てた木）"""
import sys,os,shutil,subprocess
from concurrent.futures import ThreadPoolExecutor
S,B=sys.argv[1],sys.argv[2]+'/'; F='semantic_check.c'; R='recursion_check_internal.h'
M={'w1':(F,'    if (!lent_meet(c, in, out) || in->root != out->root ||','    if (in->root != out->root ||'),
'w2':(F,'    if (!lent_meet(c, in, out) || in->root != out->root ||','    if (!lent_meet(c, in, out) ||'),
'w3':(F,'        rest.depth != p->depth + first ||','        rest.depth < p->depth + first ||'),
'w4':(F,'        (first && rest.steps[0] != EFFECT_ELEMENT))','        false)'),
'w5':(F,'            (p->steps[k] == CYCLE_ELEMENT ? EFFECT_ELEMENT : p->steps[k]))\n            return false;','            (p->steps[k] == CYCLE_ELEMENT ? EFFECT_ELEMENT : p->steps[k]))\n            continue;'),
'w6':(F,'            (!places[i] || places[way->parts[i].holder - 1] != 1))','            (!places[i] || !places[way->parts[i].holder - 1]))'),
'w7':(F,'                if (!place_lies(c, a, b, x))\n                    return false;','                (void)place_lies;'),
'w8':(F,'                       lent_meet(c, a, b)) {\n                return false;','                       lent_meet(c, a, b)) {\n                continue;'),
'w9':(F,'                       (!x->holder || x->holder != y->holder) &&','                       !x->holder && !y->holder &&'),
'w10':(F,'nl_ordinary_copy_sum_type(c, place.type) && !at->span;','nl_ordinary_copy_sum_type(c, place.type);'),
'w11':(F,'                one &= k == i || call.lent.places[k].parameter != at->parameter;','                one &= true;'),
'w12':(F,'    return !cycle_repeats(c, f, way->parts);','    return true;'),
'w13':(F,'           a->variant == b->variant &&','           '),
'w14':(F,'           !memcmp(a->parts, b->parts, sizeof(a->parts));','           true;'),
'base':(F,'/* Whether the first place lies','/* Whether  the first place lies')}
os.makedirs(B,exist_ok=True)
def go(k):
    f,a,b=M[k]; d=B+k; shutil.copytree(S,d+'-s',ignore=shutil.ignore_patterns('.git')); p=f'{d}-s/src/{f}'; s=open(p).read()
    if s.count(a)!=1: return k,'置換できない',s.count(a)
    open(p,'w').write(s.replace(a,b))
    subprocess.run(['cmake','-G','Ninja','-S',d+'-s','-B',d,'-DCMAKE_C_COMPILER=gcc-14','-DNEWLANG_FRONTEND_ONLY=ON','-DBUILD_TESTING=OFF','-DCMAKE_BUILD_TYPE=Release','-DCMAKE_C_FLAGS_RELEASE=-O1','-DNEWLANG_SUMMARY_RETURN=never','-DNEWLANG_SUMMARY_ENTRIES=always'],capture_output=True)
    q=open(d+'/build.ninja').read().replace('-Werror',''); open(d+'/build.ninja','w').write(q); r=subprocess.run(['ninja','-j2','-C',d,'newlangc'],capture_output=True,text=True)
    if not r.returncode: shutil.copy(d+'/newlangc',B+k+'.bin')
    shutil.rmtree(d+'-s'); shutil.rmtree(d); return k,r.returncode,r.stdout[-300:] if r.returncode else ''
if __name__=='__main__':
    with ThreadPoolExecutor(3) as e:
        for x in e.map(go,sys.argv[3:] or M): print(x,flush=True)
