# どの確保を返すかを選ぶ関数（721e4144）。予防の3つの守りに届く形と、その対。python3 choose.py newlangc…  受理はC17まで流す。
import sys,subprocess
N='struct Node { next: Option<ptr<Node>>, payload: u8, }\n'; N2='struct Node { payload: u8, }\n'
rel=lambda n:f'let OneBacking {{ allocation: a_{n}, raw: r_{n} }} = {n}; deallocate(a_{n}, r_{n});'
A,B,P=rel('first'),rel('second'),rel('picked')
SG='(keep: bool, first: OneBacking, second: OneBacking) -> OneBacking'
def prog(fn,mid,main='step(true); step(false);'):
    return f'''{fn}
fn step(keep: bool) -> unit {{ match try_allocate_one<Node>() {{ None => {{ unit }}, Some(first) => {{ match try_allocate_one<Node>() {{ None => {{ {A} unit }}, Some(second) => {{ {mid} unit }}, }} }}, }} }}
fn main() -> unit {{ {main} unit }}
'''
CALL='let picked = choose(keep, first, second); '
new=lambda ok,fail:f'match try_allocate_one<Node>() {{ None => {{ {fail} }}, Some(fresh) => {{ {ok} }}, }}'
stm=lambda ok,fail:new(ok+' unit',fail)+';'
C={}
def add(n,fn,mid): C[n]=prog(fn,mid)
F=lambda b:f'fn choose{SG} {{ {b} }}'
good=F(f'if (keep) {{ {B} return first; }} else {{ {A} return second; }}')
add('plain/ok',good,CALL+P)
# returned value made inside the call: it is not one that the caller had before
add('fresh/ok',F(new(f'{A} {B} return fresh;',f'{B} return first;')),CALL+P)
add('fresh-keeps-first/bad',F(new(f'{B} return fresh;',f'{B} return first;')),CALL+P)
add('fresh-drops/bad',F(new(f'{B} return first;',f'{B} return first;')),CALL+P)
add('fresh-one/ok',F(f'{B} '+new(f'{A} return fresh;','return first;')),CALL+P)
add('fresh-one/bad',F(f'{B} '+new('return fresh;','return first;')),CALL+P)
add('fresh-tail/bad',F(f'{B} if (keep) {{ return first; }} else {{ unit }}; '+new('fresh','first')),CALL+P)
add('fresh-tail/ok',F(f'{B} if (keep) {{ return first; }} else {{ unit }}; '+new(f'{A} fresh','first')),CALL+P)
add('fresh-caller-first/bad',F(f'{B} '+new(f'{A} return fresh;','return first;')),CALL+P+' '+A)
# no result decided: the function leaves by loops, or does not return on a path
add('all-loop/bad',F(f'loop (k = usize(0)) {{ if (keep) {{ {B} return first; }} else {{ return second; }} }}'),CALL+P)
add('all-loop/ok',F(f'loop (k = usize(0)) {{ if (keep) {{ {B} return first; }} else {{ {A} return second; }} }}'),CALL+P)
add('loop-forever/ok',F('loop (k = usize(0)) { continue(k); }'),CALL+P)
add('loop-value/ok',F(f'let x = loop (k = usize(0)) {{ if (keep) {{ {B} break first; }} else {{ {A} break second; }} }}; x'),CALL+P)
add('loop-value/bad',F(f'let x = loop (k = usize(0)) {{ if (keep) {{ {B} break first; }} else {{ break second; }} }}; x'),CALL+P)
add('nested-ret/bad',F(f'let x = if (keep) {{ {B} return first; }} else {{ if (keep) {{ {A} return second; }} else {{ return second; }} }}; x'),CALL+P)
add('nested-ret/ok',F(f'let x = if (keep) {{ {B} return first; }} else {{ if (keep) {{ {A} return second; }} else {{ {A} return second; }} }}; x'),CALL+P)
add('match-ret/bad',F(f'match Option<usize>::Some(usize(1)) {{ None => {{ {A} return second; }}, Some(k) => {{ return first; }}, }}'),CALL+P)
add('match-ret/ok',F(f'match Option<usize>::Some(usize(1)) {{ None => {{ {A} return second; }}, Some(k) => {{ {B} return first; }}, }}'),CALL+P)
# the same allocation out of both arms, with conditional effects
add('same/ok',F(f'if (keep) {{ {B} first }} else {{ {B} first }}'),CALL+P)
add('same-leak/bad',F(f'if (keep) {{ {B} first }} else {{ first }}'),CALL+P)
add('value-same/bad','',f'let picked = if (keep) {{ {B} first }} else {{ first }}; '+P)
add('value-same/ok','',f'let picked = if (keep) {{ {B} first }} else {{ {B} first }}; '+P)
add('value-same-then-second/bad','',f'let picked = if (keep) {{ {B} first }} else {{ first }}; '+P+' '+B)
add('value-same-if/bad','',f'let picked = if (keep) {{ {B} first }} else {{ first }}; '+P+f' if (keep) {{ {B} unit }} else {{ unit }};')
add('value-same-if-not/ok2','',f'let picked = if (keep) {{ {B} first }} else {{ first }}; '+P+f' if (keep) {{ unit }} else {{ {B} unit }};')
add('mixed-parts/bad','',f'let picked = if (keep) {{ {B} first }} else {{ {A} second }}; let OneBacking {{ allocation, raw }} = picked; deallocate(allocation, raw); deallocate(allocation, raw);')
# calls again, with the first choice still pending
add('twice/bad',good+'\nfn drop1(x: OneBacking) -> unit { '+rel('x')+' unit }','let picked = choose(keep, first, second); drop1(picked); '+P)
add('twice/ok',good+'\nfn drop1(x: OneBacking) -> unit { '+rel('x')+' unit }','let picked = choose(keep, first, second); drop1(picked);')
add('pending-operand/bad',good+'\nfn both(x: OneBacking, y: usize) -> unit { '+rel('x')+' unit }','both(choose(keep, first, second), if (keep) { return unit; } else { usize(1) });')
add('pending-operand/ok',good+'\nfn both(x: OneBacking, y: usize) -> unit { '+rel('x')+' unit }','both(choose(keep, first, second), if (keep) { usize(0) } else { usize(1) });')
add('direct/ok',good+'\nfn drop1(x: OneBacking) -> unit { '+rel('x')+' unit }','drop1(choose(keep, first, second));')
add('swapped-args/ok',good,'let picked = choose(keep, second, first); '+P)
add('chain/bad',good+f'\nfn outer{SG} {{ let x = choose(keep, first, second); if (keep) {{ return x; }} else {{ {rel("x")} return x; }} }}','let picked = outer(keep, first, second); '+P)
add('caller-third/ok',good,stm('let picked = choose(keep, first, fresh); '+P+' '+B,A+' '+B+' unit'))
add('caller-third/bad',good,stm('let picked = choose(keep, first, fresh); '+P,A+' '+B+' unit'))
add('caller-third-wrong/bad',good,stm('let picked = choose(keep, first, fresh); '+P+' '+rel('fresh'),A+' '+B+' unit'))
if __name__=='__main__':
    for n,s0 in C.items():
        r=[]
        for k in sys.argv[1:]:
            for h in (N,N2):
                s=h+s0; q=subprocess.run([k,'--check','/dev/stdin'],input=s,capture_output=True,text=True); t=q.stdout+q.stderr
                if q.returncode==0:
                    e=subprocess.run([k,'/dev/stdin'],input=s,capture_output=True,text=True); r.append('OK' if e.returncode==0 else 'OK/'+e.stderr[e.stderr.find('['):e.stderr.find(']')+1])
                else: r.append('CRASH' if q.returncode<0 else t[t.find('['):t.find(']')+1])
        print(('!!! ' if n.endswith('/bad') and any(x[:2]=='OK' for x in r) else '    ')+n,' '.join(r))
