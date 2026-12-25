# Cから重なる番地を渡した時、Pankの中で何が崩れるか。本体は main で受理される。生成Cに手書きの入口を足して ASan/UBSan で動かす。
# python3 alias.py newlangc   … 列は、CHECK（呼び元なし）、別々の番地で呼ぶ、重ねて呼ぶ
import subprocess,sys,re,tempfile
RD='if (usize(0) < len(s)) { read(element(s, j)) } else { u8(0) }'
H='let j = %s; '+RD
Z='store(element(t, usize(0)), %s)'
IN=lambda t,x:f'if (usize(0) < len({t})) {{ {x} }} else {{ unit }}; '
# name: params, body, how C aliases (args after a distinct call), Pank call
C={
'ref+ref':('a: ref<write,usize>, b: ref<write,usize>','store(a, usize(0)); store(b, usize(99)); '+H%'read(a)','&n, &n'),
'read ref+ref':('a: ref<read,usize>, b: ref<write,usize>','let i = read(a); if (i < len(s)) { store(b, usize(99)); let j = read(a); read(element(s, j)) } else { u8(0) }','&n, &n'),
'ref+span':('a: ref<write,usize>, t: span<write,usize>','store(a, usize(0)); '+IN('t','store(element(t, usize(0)), usize(99))')+H%'read(a)','&n, SW(&n, 1)'),
'ref+u8 span':('a: ref<write,usize>, t: span<write,u8>','store(a, usize(0)); '+IN('t','store(element(t, usize(0)), u8(99))')+H%'read(a)','&n, SB((uint8_t *)&n, 8)'),
'array ref+ref':('a: ref<write,Array<usize,2>>, b: ref<write,usize>','store(element(array_span(a), usize(1)), usize(0)); store(b, usize(99)); '+H%'read(element(array_span(a), usize(1)))','(void *)two, &two[1]'),
'array ref+array ref shifted':('a: ref<write,Array<usize,2>>, b: ref<write,Array<usize,2>>','store(element(array_span(a), usize(1)), usize(0)); store(element(array_span(b), usize(0)), usize(99)); '+H%'read(element(array_span(a), usize(1)))','(void *)two, (void *)(two + 1)'),
'span+span, element refs':('t: span<write,usize>, u: span<write,usize>',IN('t',IN('u','let e = element(t, usize(0)); let g = element(u, usize(0)); store(e, usize(0)); store(g, usize(99)); let j = read(e); if (usize(0) < len(s)) { see(read(element(s, j))) } else { unit }')+'unit')+'u8(0)','SW(&n, 1), SW(&n, 1)'),
'span+u8 span, element refs':('t: span<write,usize>, u: span<write,u8>',IN('t',IN('u','let e = element(t, usize(0)); let g = element(u, usize(0)); store(e, usize(0)); store(g, u8(99)); let j = read(e); if (usize(0) < len(s)) { see(read(element(s, j))) } else { unit }')+'unit')+'u8(0)','SW(&n, 1), SB((uint8_t *)&n, 8)'),
}
C['ref+ref, record']=('a: ref<write,R>, b: ref<write,R>','store(a@x, usize(0)); store(b@x, usize(99)); '+H%'read(a@x)','(void *)two, (void *)two')
C['ref field+ref']=('a: ref<write,R>, b: ref<write,usize>','store(a@x, usize(0)); store(b, usize(99)); '+H%'read(a@x)','(void *)two, &two[0]')
C['whole array']=('a: ref<write,Array<usize,2>>, b: ref<write,usize>','store(a, Array<usize,2>{usize(0), usize(0)}); store(b, usize(99)); let v = read(a); '+H%'v[0]','(void *)two, &two[0]')
C['swap']=('a: ref<write,usize>, b: ref<write,usize>','store(a, usize(0)); store(b, usize(9)); swap(a, b); if (read(a) == usize(9)) { '+(H%'read(b)')+' } else { u8(0) }','&n, &n')
C['guard']=('a: ref<write,usize>, b: ref<write,usize>','let i = read(a); store(b, usize(99)); if (i < len(s)) { store(a, i); store(b, usize(99)); let j = read(a); read(element(s, j)) } else { u8(0) }','&n, &n')
C['read ref, twice']=('a: ref<read,usize>, t: span<read,usize>','if (read(a) < len(s)) { let j = read(a); read(element(s, j)) } else { u8(0) }','&n, SR(&n, 1)')
DEF={'ref<write,R>':('R { x: usize(0), y: usize(0) }','w','r%d'),'span<read,usize>':('Array<usize,2>{usize(0), usize(0)}','r','array_span(r%d)'),'ref<write,usize>':('usize(0)','w','r%d'),'ref<read,usize>':('usize(0)','r','r%d'),'span<write,usize>':('Array<usize,2>{usize(0), usize(0)}','w','array_span(r%d)'),'span<write,u8>':('Array<u8,2>{u8(0), u8(0)}','w','array_span(r%d)'),'ref<write,Array<usize,2>>':('Array<usize,2>{usize(0), usize(0)}','w','r%d')}
def prog(sig,body,call):
    f=f'struct R {{ x: usize, y: usize }}\nfn see(x: u8) -> unit {{ unit }}\nfn f(s: span<read,u8>, {sig}) -> u8 {{ {body} }}\n'
    if not call: return f+'fn main() -> unit { unit }\n'
    ty=re.findall(r': (.*?>)(?=, \w+:|$)',sig); L='';o='';c='';a=[]
    for i,t in enumerate(ty): v,m,e=DEF[t]; L+=f'let l{i} = {v}; '; o+=f'loan_{"write" if m=="w" else "read"}(l{i}) {{ |r{i}| '; c+=' }'; a.append(e%i)
    return f+f'fn main() -> unit {{ let z = Array<u8,2>{{u8(1), u8(2)}}; {L}let k = loan_read(z) {{ |y| {o}f(array_span(y), {", ".join(a)}){c} }}; see(k) }}\n'
def run(K,n):
    sig,body,al=C[n]; r=[]
    q=subprocess.run([K,'--check','/dev/stdin'],input=prog(sig,body,0),capture_output=True,text=True); r.append('OK' if not q.returncode else q.stderr[q.stderr.find('['):q.stderr.find(']')+1])
    q=subprocess.run([K,'/dev/stdin'],input=prog(sig,body,1),capture_output=True,text=True)
    if q.returncode: return r+[q.stderr[q.stderr.find('['):q.stderr.find(']')+1]]
    c=q.stdout; m=re.search(r'static uint8_t (nl_fn_\d+)\(const (nl_read_span_type_\d+) [^;]*,.*?\);',c); fn,sp=m.group(1),m.group(2)
    w=re.findall(r'typedef struct \{ (size_t|uint8_t) \*data; size_t length; \} (\w+);',c); mac=''.join(f'#define {"SW" if t=="size_t" else "SB"}(p, k) (({x}){{ (p), (k) }})\n' for t,x in w)
    c=c.replace('int main(void)','int old_main(void)')+mac+f'#include <stdlib.h>\nint main(void) {{ uint8_t *d = malloc(1); *d = 7; size_t n = 0, two[3] = {{0}}; (void)n; (void)two; {fn}(({sp}){{ d, 1 }}, {al}); free(d); return 0; }}\n'
    with tempfile.TemporaryDirectory() as d:
        open(d+'/x.c','w').write(c); g=subprocess.run(['gcc-14','-std=c17','-O0','-w','-fsanitize=address,undefined',d+'/x.c','-o',d+'/x'],capture_output=True,text=True)
        if g.returncode: return r+['CC '+g.stderr[-200:]]
        q=subprocess.run([d+'/x'],capture_output=True,text=True); m=re.search(r'AddressSanitizer: [\w-]+|runtime error.*',q.stderr); return r+[m.group(0) if m else 'no error']
if __name__=='__main__':
    for n in C: print(f'{n:30}',*run(sys.argv[1],n))
