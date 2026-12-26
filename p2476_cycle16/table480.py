"""Sort the CTest entries that need the specialized C17 route (#2476)."""
import re,collections,os
from sort480 import F,J,S,R,lack_o
P={l.split('\t')[0]:l.split('\t') for l in open('/home/user/NewLang_Compiler/tests/p2476/specialized/programs.tsv').read().splitlines()[1:]}
INT=re.compile(r'(_auth\w*|integrity|evidence|tamper|poison|metadata|_owned\w*|_observe|_emit\w*|backend|carrier|origin|_foreign|snapshot|_C17_|_prior_C17|_seal|_current|_fragment\w*|_noncoincident|_safety|_flow|_gate|_public|_ownership|_proof|_controls|lifecycle|_fields|fail_closed|_entry_\w+|foreign_arm|loan_exit|rollback|checked_c_node|resource_status|oom|_prefix|scope|node_join_(?!source|native\.)\w+|node_two_normal_join|p572)')
SMALL={'p2524_checked_calls.integration':'1例が `LiveTail` を使う','p2175_ordinary_if_edges_owned.unit':'並べた例のうち `LiveTail` を使う物がある','p752_cli.integration':'並べた例のうち `LiveTail` を使う物がある','p1531_direct_prefix_scope.integration':'並べた例の一部が `LiveTail` を使う','p2476_specialized_programs.integration':'`Option<LiveTail>` を断る番号が変わる'}
HOLD={'custody_native.integration','custody_source.integration','custody_source_hold.integration','p2193_whole_transport_native.integration','p2199_owner_choice_native.integration'}
rows=[]
for n in F:
    c=J[n].get('command',[])
    nl=sorted({x.replace(R,'') for x in c if x.endswith('.nl')})
    py=[x.replace(R,'') for x in c if x.endswith('.py')]
    d=os.path.dirname(py[0]) if py else ''
    if n=='p694_named_output.integration':continue
    if n not in S:
        rows.append((n,'0 試験は残る（少し直す）','専用の出力器の名前を引くか、断ることを確かめるだけ。その行を外せば、今のまま通る',nl));continue
    if n in SMALL:
        rows.append((n,'0 試験は残る（少し直す）',SMALL[n]+'。その例だけを直す',nl));continue
    if n in HOLD:
        rows.append((n,'3 移せていない',{'p2199_owner_choice_native.integration':'`if` の両方の腕が同じ持ち主を返す例がある','p2193_whole_transport_native.integration':'持ち主を `Option` に入れる例がある。ほかの例は run.py にある'}.get(n,'持ち主を `Option` に入れる'),nl));continue
    exe=os.path.basename(c[0]) if c else ''
    if re.search(r'p1055_old_origin|p1077_scoped',n):
        rows.append((n,'1 一般の試験で同じ目的を確かめている','値、解放の順番、確保の失敗: run.py',nl));continue
    named=exe in ('p774_driver_oom','p733_driver_test') or re.search(r'named_(oom|foreign|if|no_clobber)|driver_oom|codegen_oom',n)
    if named and 'codegen' not in n:
        rows.append((n,'1 一般の試験で同じ目的を確かめている','コンパイラの確保が失敗しても、出力先を壊さない: p2476_owner_*、p2476_unchecked_*',nl));continue
    if re.search(r'oom|rollback|_fault|history',n):
        rows.append((n,'2 目的が専用の実装だけの物','専用の証拠か専用の出力器の中で、確保を1つずつ失敗させる',nl));continue
    if n in ('custody_source_evidence.unit','node_join_native_carrier.unit') or INT.search(n) and not re.search('native|_source',n):
        rows.append((n,'2 目的が専用の実装だけの物','専用の証拠を直接読むか書き換える、又は専用のCの文を調べる',nl));continue
    if re.search(r'N-|negative|wrong-domain|loan-escape|owner-consumed',n):
        rows.append((n,'1 一般の試験で同じ目的を確かめている','誤ったプログラムを断る: run.py の「断る」行',nl));continue
    rows.append((n,'1 一般の試験で同じ目的を確かめている','値、解放の順番、確保の失敗: run.py',nl))
lost=[]
for n,k,w,nl in rows:
    if k[0]=='1' :
        for x in nl:
            t=open(R+x).read()
            if 'LiveTail' in t and x not in P:lost.append((n,x))
            if x in lack_o:lost.append((n,x,'lack'))
fix=[]
for n,k,w,nl in rows:
    if k[0]=='2' and nl and not any('LiveTail' in open(R+x).read() for x in nl):
        w+='。`LiveTail` を使わないプログラムなので、CHECKの記録を見る部分は残し、出力器を呼ぶ部分だけを外す'
    fix.append((n,k,w,nl))
rows=fix
print(collections.Counter(r[1] for r in rows),sum('部分は残し' in r[2] for r in rows),[r[0] for r in rows if '部分は残し' in r[2]]);print(lost)
order=sorted(rows,key=lambda r:(r[1],r[0]))
open('/home/user/w/i16/tests480.tsv','w').write('試験\t仕分け\t理由と今の場所\t引数のプログラム\n'+''.join('\t'.join((n,k,w,' '.join(nl)))+'\n' for n,k,w,nl in order))
