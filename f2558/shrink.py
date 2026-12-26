# 上限の横断点検（#2558）：上限を1つだけ小さくしたコンパイラを作り、mainが断る物を受理しないかを数える。
#   python3 shrink.py コンパイラの元（書き換える写し） 作業用のビルド先 mainのnewlangc 例の置き場 [名前の一部]
# 小さくして断る物が増えるのは安全の側。受理が増えたら「!!!」と、その例の名前を出す。
import sys,os,re,subprocess,collections,json,time
from concurrent.futures import ThreadPoolExecutor
SRC,BLD,MAIN,POOL=sys.argv[1:5]; only=sys.argv[5] if len(sys.argv)>5 else ''
L=[ # ファイル、置き換える正規表現、小さい値
('src/linear_facts.c','MAX_COMBINED_FACTS = ()8',[1,2,4]),('src/linear_facts.c','MAX_COMBINATIONS = ()20000',[1,16,300]),('src/linear_facts.c',r'SHORT_COMBINATIONS = ()256',[1]),
('src/linear_facts.c','MEMORY_ANSWERS = ()1024',[1]),('src/linear_facts.c','MEMORY_WORDS = ()1 << 20',[1]),('src/linear_facts.c',r'\(NLWide\)1 << ()120',[3,34,64]),('src/linear_facts.h','NL_LINEAR_TERMS = ()8',[2,3]),
('src/integer_guard.c','LOOP_RELATIONS = ()8',[1]),('src/integer_guard.c','LOOP_REFUSALS = ()8',[1]),('src/integer_guard.c','LOOP_TRIALS = ()256',[1,8]),('src/integer_guard.c','LOOP_LONE_TRIALS = ()64',[1]),('src/integer_guard.c','LOOP_QUESTIONS = ()24',[1,3]),
('src/semantic_check.c','PATH_WORLDS = ()16',[2,3]),('src/semantic_check.c','PATH_TRIALS = ()NL_SEMANTIC_MAX_ENTRIES',[1,4]),('src/semantic_check.c','PATH_ROUNDS = ()64',[1,2]),('src/semantic_check.c','MAX_SEPARATE_ORIGINALS = ()16',[1,2]),('src/semantic_check.c','LOOP_FACT_PASSES = ()8',[1,2]),
('src/control.h','NL_CONTROL_MAX_EXITS ()64',[1,3]),('src/control.h','NL_CONTROL_MAX_SLOTS ()16',[1,2]),('src/unchecked_ref_internal.h','NL_UNCHECKED_COPY_LIMIT ()16',[1]),('src/division_usize_internal.h','NL_CHECKED_MAX_BODY_CALLS = ()128',[1,3]),
('include/newlang/semantic.h','NL_SEMANTIC_MAX_VALUE_DEPENDENCIES ()4',[1,2]),('include/newlang/semantic.h','NL_SEMANTIC_MAX_VARIANTS ()16',[3]),('include/newlang/semantic.h','NL_SEMANTIC_MAX_ENTRIES ()4096',[24,48,96,200]),('include/newlang/semantic.h','NL_SEMANTIC_MAX_PARAMETERS ()128',[2,4]),
('include/newlang/semantic.h','NL_SEMANTIC_MAX_DEPTH ()128',[2,4,7,11,16]),('include/newlang/semantic.h','NL_SEMANTIC_MAX_FUNCTION_DECLARATIONS ()128',[2]),('include/newlang/semantic.h',r'NL_SEMANTIC_MAX_FIELDS\s*\\\s*()16',[4,6]),('include/newlang/parser.h','NL_PARSER_MAX_DEPTH ()128',[12]),('include/newlang/parser.h','NL_PARSER_MAX_NODES ()4096',[150]),
]
def chk(k,f):
    try: q=subprocess.run([k,'--check',f],capture_output=True,text=True,timeout=60)
    except subprocess.TimeoutExpired: return f,-99,'TIMEOUT'
    m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); return f,q.returncode,m[1] if m else ''
F=sorted(f for f in os.listdir(POOL) if f.endswith('.nl')); ex=ThreadPoolExecutor(4); os.chdir(POOL)
base={f:(c,m) for f,c,m in ex.map(lambda f:chk(MAIN,f),F)}; R=[f for f in F if base[f][0]]; print('例',len(F),'mainが断る',len(R),flush=True)
def build():
    q=subprocess.run(['cmake','--build',BLD,'--target','newlangc'],capture_output=True,text=True); return q.returncode==0,(re.findall(r'error: .*',q.stdout) or [''])[0][:120]
for p,pat,vs in L:
    if only not in pat: continue
    o=open(f'{SRC}/{p}').read(); old=re.search(pat+r'(\s*<<\s*\d+|\w+)?',o); assert old,pat
    for v in vs:
        s,e=old.start(1),old.end(); w=o[:s]+str(v)+o[e:]; open(f'{SRC}/{p}','w').write(w); ok,err=build(); open(f'{SRC}/{p}','w').write(o)
        name=re.sub(r'[^A-Za-z_ 0-9].*|\(\).*','',pat).replace('NL_','').strip(' =') or 'NLWide'
        if not ok: print(name,v,'作れない',err,flush=True); continue
        r=list(ex.map(lambda f:chk(BLD+'/newlangc',f),R)); acc=[f for f,c,_ in r if c==0]; odd=[(f,c) for f,c,_ in r if c<0]; mov=sum(m!=base[f][1] for f,c,m in r if c)
        print('!!!' if acc else '   ',name,o[s:e],'→',v,'受理に変わった',len(acc),acc[:4],'診断が変わった',mov,'異常終了' if odd else '',odd[:3],flush=True)
build()
