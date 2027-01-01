"""配列の長さの直し（PR 2672）と、大小の直しの試作に欠陥を1つずつ入れる。python3 mut72.py 合わせた版のsrcを持つフォルダ 作業場所
出す物：repoの試験 rotate.py が落ちるか、Fの表（lateshift、lenid、lateid、latepair）の誤受理の数"""
import sys,os,shutil,subprocess,re
S,W=sys.argv[1:3]; H=os.path.dirname(os.path.abspath(__file__))
M=[('長さを比べない','control.c','if (a->length_value &&\n','if (false && a->length_value &&\n'),
('前からある数は何でもよい','control.c','    return supplied == outer ||\n','    return true || supplied == outer ||\n'),
('くり返しの中の数は比べない','control.c','              : package_includes(at, a->length_value, b->length_value,\n                                 depth + 1)))','              : true))'),
('渡された長さが無くてもよい','control.c','if (a->length_value &&\n','if (a->length_value && b->length_value &&\n'),
('外の数の境目を最大に','control.c','a->length_value <= at->outer','a->length_value <= at->outer + 1000'),
('配列そのものを一覧に載せない','semantic_check.c','if (changed && nl_heap_array_type(entry, before.type))','if (false && changed && nl_heap_array_type(entry, before.type))'),
('合流の後に部品を直さない','semantic_check.c','if (c->places[index].fixed_field_count &&\n        !host(check, nl_fixed_refresh_product','if (false && c->places[index].fixed_field_count &&\n        !host(check, nl_fixed_refresh_product'),
('中身を比べない','control.c','!nl_raw_includes(start, b) || !keeps_contents(h, b)','!nl_raw_includes(start, b)'),
('中身は最初の場所だけ','control.c','i <= a->place_count; ++i) {\n        const NLValueFactId held','i <= 1; ++i) {\n        const NLValueFactId held'),
('部品のある場所も全体で比べる','control.c','!a->places[i - 1].fixed_field_count &&\n            nl_sem','nl_sem'),
('部品の中身は比べない','control.c','a->places[i - 1].live && !a->places[i - 1].fixed_field_count &&','a->places[i - 1].live && !a->places[i - 1].parent_aggregate && !a->places[i - 1].fixed_field_count &&')]
for n,f,a,b in M:
    d=W+'/m'; shutil.rmtree(d,ignore_errors=True); shutil.copytree(S,d,ignore=shutil.ignore_patterns('.git')); p=f'{d}/src/{f}'; s=open(p).read()
    if s.count(a)!=1: print(n,'置換元が',s.count(a)); continue
    open(p,'w').write(s.replace(a,b))
    subprocess.run(['cmake','-S',d,'-B',d+'/b','-G','Ninja','-DCMAKE_C_COMPILER=gcc-14','-DNEWLANG_FRONTEND_ONLY=ON','-DBUILD_TESTING=OFF','-DCMAKE_BUILD_TYPE=Release','-DCMAKE_C_FLAGS=-Wno-error'],capture_output=True)
    q=subprocess.run(['ninja','-C',d+'/b','newlangc'],capture_output=True,text=True); k=d+'/b/newlangc'
    if q.returncode: print(n,'組めない',q.stdout[-300:]); continue
    t=subprocess.run(['python3','-B',d+'/tests/p2670/rotate.py',k,'gcc-14','none'],capture_output=True,text=True); r=(t.stderr.strip().split('\n') or [''])[-1][:60]
    c=[]
    for x in('lateshift','lenid','lateid','latepair'):
        o=subprocess.run(['python3',f'{H}/{x}.py',k],capture_output=True,text=True).stdout
        c.append((x,sum(int(z) for z in re.findall(r"'悪受理': (\d+)",o)) if x!='latepair' else len(re.findall('置く|運ぶ|if',o.split('悪い受理')[1].split(']')[0])), sum(int(z) for z in re.findall(r"'良受理': (\d+)",o))))
    print(n,'|試験',('落ちる '+r) if t.returncode else '気付かない','|誤受理と良い受理',c,flush=True)
