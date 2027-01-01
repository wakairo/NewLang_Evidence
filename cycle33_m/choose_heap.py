import subprocess,sys
N=sys.argv[1]
def go(ch,use,la='usize(4)',lb='usize(4)',va='u8(5)',vb='u8(6)'):
    return f'''fn choose(p: bool, a: HeapArray<u8>, b: HeapArray<u8>) -> HeapArray<u8> {{ {ch} }}
fn go(p: bool) -> u8 {{
    match try_heap_array<u8>({la}) {{ None => {{ u8(0) }}, Some(a) => {{
        match try_heap_array<u8>({lb}) {{ None => {{ release_heap(a); u8(0) }}, Some(b) => {{
            loan_write(a) {{ |r| let s = array_span(r); store(element(s, usize(0)), {va}) }};
            loan_write(b) {{ |r| let s = array_span(r); store(element(s, usize(0)), {vb}) }};
            let k = choose(p, a, b);
            let x = loan_read(k) {{ |r| let s = array_span(r); {use} }};
            release_heap(k); x }}, }} }}, }}
}}
fn main() -> unit {{ let x = go(true); let y = go(false); unit }}
'''
PL='if (p) { release_heap(b); a } else { release_heap(a); b }'
WR='loan_write(a) { |r| let s = array_span(r); if (len(s) > usize(0)) { store(element(s, usize(0)), u8(200)) } else { unit } }; '+PL
R0='read(element(s, usize(0)))'
C={
'範囲（5か6 に +249）':go(PL,R0+' + u8(249)'),
'選ぶ前に中身を書く（誤りが正しい）':go(WR,R0+' + u8(249)'),
'選ぶ前に中身を書く、使うだけ':go(WR,R0),
'短い方の長さで読む':go(PL,'read(element(s, usize(3)))','usize(8)','usize(4)'),
'条件で長い方だけ読む':go(PL,'if (p) { read(element(s, usize(7))) } else { u8(0) }','usize(8)','usize(4)'),
'条件を逆にして読む（誤りが正しい）':go(PL,'if (p) { u8(0) } else { read(element(s, usize(7))) }','usize(8)','usize(4)'),
'条件で中身の範囲':go(PL,'if (p) { '+R0+' + u8(250) } else { u8(0) }'),
'新しい物を返す腕':go('if (p) { release_heap(b); a } else { release_heap(a); match try_heap_array<u8>(usize(1)) { None => { b }, Some(c) => { release_heap(b); c }, } }'.replace('None => { b }','None => { b }'),'read(element(s, usize(0)))'),
'新しい物の長さで読む（誤りが正しい）':go('if (p) { release_heap(b); a } else { release_heap(a); match try_heap_array<u8>(usize(1)) { None => { b }, Some(c) => { release_heap(b); c }, } }','read(element(s, usize(3)))'),
}
for k,s in C.items():
    open('/tmp/x.nl','w').write(s); r=subprocess.run([N,'--trace-definition-proofs','/tmp/x.nl'],capture_output=True,text=True)
    t=[l.split('\t')for l in (r.stdout+r.stderr).split('\n') if l.startswith('go\t')]
    e=[l for l in (r.stdout+r.stderr).split('\n') if 'error' in l]
    print(k,'|','受理' if r.returncode==0 else '断る '+e[0].split('[')[1].split(']')[0] if e else r.returncode,'|',' '.join(f'{x[1]}-{x[2]}-{x[3]}' for x in t))
