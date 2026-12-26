# コンパイラの固定長の配列の、手前・ちょうど・1つ超えを、ASan/UBSan を入れて組み立てたコンパイラに読ませる。悪い例（bad）は、終わりの1つだけが誤り。
#   python3 bounds_id.py ふつうのnewlangc ASanのnewlangc
import sys,subprocess,re,tempfile,collections
from concurrent.futures import ThreadPoolExecutor
j=lambda f,n,s=' ':s.join(f(i) for i in range(n))
S={}
def add(n,ok,bad): S[n+'/ok']=ok; S[n+'/bad']=bad
M='fn main()->unit { unit }\n'
for n in (1,2,3,4,5,7,8,9,15,16,17,18,31,32,33):
    st='struct T { '+j(lambda i:f'f{i}: u8',n,', ')+' }\n'
    g=lambda last:st+'fn f(a: u8)->u8 { let t=T{'+j(lambda i:f'f{i}:u8({last if i==n-1 else 1})',n,', ')+'}; a / t@f%d }\n'%(n-1)+M
    add(f'fields{n}',g(3),g(0))
    wr=lambda last:st+'fn f(t: ref<write,T>)->unit { '+j(lambda i:f'store(t@f{i},u8({last if i==n-1 else 1}));',n)+' unit }\nfn g(a: u8)->u8 { let t=T{'+j(lambda i:f'f{i}:u8(2)',n,', ')+'}; let r=loan_write(t){|w| f(w)}; a / t@f%d }\n'%(n-1)+M
    add(f'field-writes{n}',wr(3),wr(0))
    su='sum T { '+j(lambda i:f'V{i}(u8)',n,', ')+', }\n'
    h=lambda last:su+f'fn f(a: u8)->u8 {{ let t=T::V{n-1}(u8({last})); match t {{ '+j(lambda i:f'V{i}(x) => {{ {"a / x" if i==n-1 else "a"} }},',n)+' } }\n'+M
    add(f'variants{n}',h(3),h(0))
    ho='fn f('+j(lambda i:f'h{i}: HeapArray<u8>',n,', ')+')->unit { '
    add(f'owners{n}',ho+j(lambda i:f'release_heap(h{i});',n)+' unit }\n'+M,ho+j(lambda i:f'release_heap(h{i});',n-1)+' unit }\n'+M)
    # 別々の書き込み用の参照。最後の1つが最初と同じ場所
    rf='fn f('+j(lambda i:f'r{i}: ref<write,u8>',n,', ')+')->unit { '+j(lambda i:f'store(r{i},u8(1));',n)+' unit }\n'
    cl=lambda k:'fn g()->unit { '+j(lambda i:f'let x{i}=u8(1);',n)+' '+j(lambda i:f'loan_write(x{0 if k and i==n-1 else i}){{|w{i}| ',n)+'f('+j(lambda i:f'w{i}',n,', ')+')'+'}'*n+' }\n'
    if n>1: S[f'loans{n}/ok']=rf+cl(0)+M; S[f'loans-same{n}/ok']=rf+cl(1)+M
    lp=lambda last:'fn f(n: usize)->u8 { loop ('+j(lambda i:f'v{i}=u8({last if i==n-1 else 1})',n,', ')+', i=usize(0)) { if (i < n) { continue('+j(lambda i:f'v{i}',n,', ')+', i + usize(1)); } else { break u8(9) / v%d; } } }\n'%(n-1)+M
    add(f'loop-state{n}',lp(3),lp(0))
    ex=lambda last:'fn f(a: usize)->u8 { let r=loop (i=usize(0)) { if (i < usize(99)) { '+j(lambda i:f'if (a == usize({i+9})) {{ break u8({last if i==n-1 else 1}); }} else {{ unit }};',n)+' continue(i + usize(1)); } else { break u8(1); } }; u8(9) / r }\n'+M
    add(f'exits{n}',ex(3),ex(0))
for n in (15,16,17,61,62,63,64,65,66,126,127,128,129,130):
    pa=lambda last:'fn f('+j(lambda i:f'p{i}: u8',n,', ')+f')->u8 {{ p{n-1} }}\nfn g()->u8 {{ let v=f('+j(lambda i:f'u8({last if i==n-1 else 1})',n,', ')+'); u8(9) / v }\n'+M
    add(f'params{n}',pa(3),pa(0))
    fn=lambda last:'\n'.join(f'fn h{i}()->u8 {{ u8({last if i==n-1 else 1}) }}' for i in range(n))+f'\nfn f()->u8 {{ u8(9) / h{n-1}() }}\n'+M
    add(f'functions{n}',fn(3),fn(0))
    ca=lambda last:'fn h(a: ref<write,u8>, v: u8)->unit { store(a,v); unit }\nfn f()->u8 { let x=u8(1); '+j(lambda i:f'let r{i}=loan_write(x){{|w| h(w,u8({last if i==n-1 else 1}))}};',n)+' u8(9) / x }\n'+M
    add(f'calls{n}',ca(3),ca(0))
    ex=lambda last:'fn f(a: usize)->u8 { let r=loop (i=usize(0)) { if (i < usize(99)) { '+j(lambda i:f'if (a == usize({i+9})) {{ break u8({last if i==n-1 else 1}); }} else {{ unit }};',n)+' continue(i + usize(1)); } else { break u8(1); } }; u8(9) / r }\n'+M
    add(f'exits{n}',ex(3),ex(0))
    dp=lambda last:'fn f(a: usize)->u8 { let x=u8(9) / '+'{ '*n+f'u8({last})'+' }'*n+'; x }\n'+M
    add(f'depth{n}',dp(3),dp(0))
    di=lambda last:'fn f(a: usize)->u8 { let r='+j(lambda i:f'if (a == usize({i+9})) {{ u8(1) }} else {{ ',n)+f'u8({last})'+' }'*n+'; u8(9) / r }\n'+M
    add(f'nested-if{n}',di(3),di(0))
    sn=lambda last:'\n'.join(f'struct D{i} {{ v: {"u8" if i==0 else "D%d"%(i-1)} }}' for i in range(n))+f'\nfn f()->u8 {{ let x='+j(lambda i:f'D{n-1-i}{{v:',n,'')+f'u8({last})'+'}'*n+'; '+j(lambda i:f'let x{i}={"x" if i==0 else "x%d"%(i-1)}@v;',n)+f' u8(9) / x{n-1} }}\n'+M
    if n<70: add(f'struct-depth{n}',sn(3),sn(0))
if __name__=='__main__':
    def go(z):
        n,t=z
        with tempfile.TemporaryDirectory() as d:
            open(d+'/i.nl','w').write(t); o=[]
            for k,m in((sys.argv[1],0),(sys.argv[2],0),(sys.argv[2],1)):
                try: q=subprocess.run([k,*(['--check'] if not m else ['--emit-c17-to',d+'/o.c']),d+'/i.nl'],capture_output=True,text=True,timeout=300)
                except subprocess.TimeoutExpired: o.append('TIMEOUT'); continue
                if 'Sanitizer' in q.stderr or 'runtime error' in q.stderr or q.returncode<0: o.append('!!! '+q.stderr[:300]); continue
                x=re.search(r'\((\w+)\)\[([\w-]+)\]',q.stderr); o.append('OK' if not q.returncode else x[2] if x else q.stderr[:60])
            return n,o
    T=collections.defaultdict(list); c=collections.Counter()
    with ThreadPoolExecutor(4) as ex:
        for n,o in ex.map(go,S.items()):
            g=n.split('/')[1]; c[g,o[0]=='OK']+=1
            if g=='bad' and 'OK' in o or any('!!!' in x for x in o) or o[0]!=o[1]: print('!!!',n,o)
            T[re.sub(r'\d+/','/',n)].append((int(re.search(r'\d+',n)[0]),o[0]))
    print(dict(c))
    for k,v in T.items(): 
        out=[]; 
        for n,r in v:
            if not out or out[-1][1]!=r: out.append([n,r])
        print(k,' '.join(f'{n}〜{r}' for n,r in out))
