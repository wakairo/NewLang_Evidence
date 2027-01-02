"""python3 manyown36.py 基準 候補：持ち主を渡して返す呼出しを m 回並べ、--check とCの生成の終了コード、時間、最大メモリを比べる。
検査は通るのにCを作れない物に「###」を付ける。短い例は deepown36.nl（2回ずつ呼ぶ関数を8段）"""
import os,subprocess,sys
A,B=sys.argv[1:3]
def t(k,a,f):
    p=subprocess.Popen([k]+a+[f],stdout=-3,stderr=-3); _,s,u=os.wait4(p.pid,0); p.returncode=0; return os.waitstatus_to_exitcode(s),u.ru_utime+u.ru_stime,u.ru_maxrss//1024
D='''struct N { k: u8, next: Option<ptr<N>> }
struct Own { r: ptr<N>, a: Allocation, d: LifetimeDomain, n: u8 }
fn close(o: Own) -> unit { let Own { r, a, d, n } = o; let e = loan_exclusive_read(d) { |w| destroy(r, w) }; deallocate(a, erase_slot<N>(e)); finalize_domain(d) }
fn pass(o: Own) -> Own { o }
fn write(o: Own) -> Own { let Own { r, a, d, n } = o; loan_read(d) { |t| let w = ref_from_ptr(write, r, t); store(w@k, n) }; Own { r: r, a: a, d: d, n: n } }
fn w2(o: Own) -> Own { write(write(o)) }
'''
M='match try_allocate_one<N>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let d0 = lifetime_domain(); let s0 = into_slot<N>(raw); let p = loan_read(d0) { |t| initialize(s0, N { k: u8(1), next: Option<ptr<N>>::None }, t) }; let o0 = Own { r: p, a: allocation, d: d0, n: u8(0) }; '
def prog(kind,m):
    if kind=='mkclose': b=''.join(M+'close(pass(o0)) }, }; ' for _ in range(m)); return D+'fn main() -> unit { '+b+'unit }\n'
    if kind=='ends': b=''.join(f'let o{i+1} = f{i%8}(o{i}); ' for i in range(m)); F=''.join(f'fn f{i}(o: Own) -> Own {{ {"write(" * (i+1)}o{")" * (i+1)} }}\n' for i in range(8)); return D+F+'fn main() -> unit { '+M+b+f'close(o{m}) }}, }} }}\n'
    b=''.join(f'let o{i+1} = {kind}(o{i}); ' for i in range(m))
    return D+'fn main() -> unit { '+M+b+f'close(o{m}) }}, }} }}\n'
extra='fn cnt(o: Own) -> Own { let Own { r, a, d, n } = o; Own { r: r, a: a, d: d, n: u8(9) } }\nfn rd(o: Own) -> Own { let Own { r, a, d, n } = o; let v = loan_read(d) { |t| let w = ref_from_ptr(read, r, t); read(w@k) }; Own { r: r, a: a, d: d, n: v } }\nfn ea(o: Own) -> Own { if (o@n < u8(3)) { return o; } else { unit }; o }\n'
D+=extra
for k in('pass','write','cnt','rd','ea','w2','ends','mkclose'):
    for m in(20,80,150,260,300,800):
        f='/tmp/manyown36.nl'; open(f,'w').write(prog(k,m)); r=[[t(K,a,f) for a in(['--check'],[])] for K in(A,B)]
        print(k,m,*[f'検査{c[0]} {c[1]:.3f}秒 {c[2]}MB C{g[0]}'+(' ###' if (c[0]==0)!=(g[0]==0) else '') for c,g in r],sep=' | ')
