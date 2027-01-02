import subprocess,sys,itertools
sys.path.insert(0,'/home/user/c36/stack'); sys.path.insert(0,'/home/user/c36/sum')
from sumin36 import H
I='let t = Array<u8,4> { u8(1), u8(2), u8(3), u8(4) }; let z = loan_read(t) { |s| read(element(array_span(s), usize(v))) }; '
BB=sys.argv[1:]
# 早く返す値 R。腕に置く所、渡す直和、形
FORM={'Noの if':('if (c == u8(0)) { return u8(R); } else { unit }; u8(2)','end(x); u8(3)'),'Yesの if':('u8(2)','end(x); if (c == u8(0)) { return u8(R); } else { unit }; u8(3)'),
'終える前のif':('u8(2)','if (c == u8(0)) { end(x); return u8(R); } else { unit }; end(x); u8(3)'),
'Noだけreturn':('return u8(R);','end(x); u8(3)'),'Yesだけreturn':('u8(2)','end(x); return u8(R);'),'両方return':('return u8(R);','end(x); return u8(2);'),
'中のmatch':('match j { None => { return u8(R); }, Some(w) => { unit }, }; u8(2)','end(x); u8(3)'),
'2段のif':('if (c < u8(5)) { if (c == u8(0)) { return u8(R); } else { unit }; unit } else { unit }; u8(2)','end(x); u8(3)'),
'loopの中':('loop (i = u8(0)) { if (i < u8(3)) { if (i == c) { return u8(R); } else { unit }; continue(i + u8(1)); } else { break i; } }; u8(2)','end(x); u8(3)'),
'値':('u8(R)','end(x); u8(3)')}
MK={'不明':('let m = if (b == u8(0)) { end(x); Maybe::No } else { Maybe::Yes(x) }; ',0),'No':('end(x); let m = Maybe::No; ',1),'Yes':('let m = Maybe::Yes(x); ',2)}
WRAP={'関数':lambda a,b:f'fn f(m: Maybe, c: u8, j: Option<u8>) -> u8 {{ match m {{ No => {{ {a} }}, Yes(x) => {{ {b} }}, }} }}','letの後':lambda a,b:f'fn f(m: Maybe, c: u8, j: Option<u8>) -> u8 {{ let r = match m {{ No => {{ {a} }}, Yes(x) => {{ {b} }}, }}; r }}','捨てる':lambda a,b:f'fn f(m: Maybe, c: u8, j: Option<u8>) -> u8 {{ let r = match m {{ No => {{ {a} }}, Yes(x) => {{ {b} }}, }}; u8(1) }}',
'番地':lambda a,b:f'fn g(w: ref<write,N>, m: Maybe, c: u8, j: Option<u8>) -> u8 {{ let r = match m {{ No => {{ {a.replace("return","store(w@k, u8(R)); return")} }}, Yes(x) => {{ {b.replace("return","store(w@k, u8(R)); return")} }}, }}; r }}\nfn f(m: Maybe, c: u8, j: Option<u8>) -> u8 {{ let n = N {{ k: u8(1), next: Option<ptr<N>>::None }}; let r = loan_exclusive(n) {{ |w| g(w, m, c, j) }}; loan_read(n) {{ |q| read(q@k) }} }}'}
WHERE={}
def run(b,t,c='--check'):
    p=subprocess.run(['/home/user/build/'+b,c,'/dev/stdin'],input=t,capture_output=True,text=True); return 'ok' if not p.returncode else (p.stderr.split('[')[1].split(']')[0] if '[' in p.stderr else p.stderr[:60])
tot={b:[0,0] for b in BB}
for (fn,(a,b)),(mn,(mk,kind)),(wn,w) in itertools.product(FORM.items(),MK.items(),WRAP.items()):
  for R in(9,1):
    t=H+w(a,b).replace('(R)',f'({R})')+f'\nfn go(g: OneBacking, b: u8, c: u8, j: Option<u8>) -> unit {{ let x = own(g, u8(1)); {mk}let v = f(m, c, j); {I}unit }}\nfn main() -> unit {{ match try_allocate_one<N>() {{ None => {{ unit }}, Some(g) => {{ go(g, u8(0), u8(0), Option<u8>::None) }}, }} }}\n'
    yes='Yes' in fn or fn=='終える前のif'; no=not yes; bad=R==9 and (kind==0 or (kind==1 and no) or (kind==2 and yes)) and not(wn=='捨てる' and fn=='値')
    if wn=='番地' and fn=='値': bad=False
    r=[run(x,t) for x in BB]
    for x,y in zip(BB,r): tot[x][0]+=bad and y=='ok'; tot[x][1]+=(not bad) and y!='ok'
    if any((y=='ok')==bad for y in r) : print('!!' if bad and 'ok' in r else '  ','悪' if bad else '良',fn,mn,wn,R,r)
print('誤受理、断る良',tot)
