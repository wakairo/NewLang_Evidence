import subprocess,os,re
P='/tmp/w/probes/advisor-probes/compiler-0a4864c9/unentered-arm/'
pre={d:(lambda s:s[:s.index('fn main()')])(open(P+d+'/u1_unentered_arm_calls_function.nl').read()) for d in('own','heap')}
K='let c = Cabinet::Vacant;\n'
D={
# ok = should be accepted
'ok_outer_closed_after':'fn main() -> unit { let b = open_letter(u8(3)); '+K+'match c { Vacant => { unit }, Sealed(claim) => { let n = close_letter(Cabinet::Sealed(claim)); unit }, }; let m = close_letter(b); unit }',
'BAD_outer_consumed_in_both_then_again':'fn main() -> unit { let b = open_letter(u8(3)); '+K+'match c { Vacant => { let m = close_letter(b); unit }, Sealed(claim) => { let n = close_letter(Cabinet::Sealed(claim)); let m = close_letter(b); unit }, }; let k = close_letter(b); unit }',
'BAD_outer_leak_real_arm':'fn main() -> unit { let b = open_letter(u8(3)); '+K+'match c { Vacant => { unit }, Sealed(claim) => { let n = close_letter(Cabinet::Sealed(claim)); let m = close_letter(b); unit }, } }',
'ok_outer_consumed_both':'fn main() -> unit { let b = open_letter(u8(3)); '+K+'match c { Vacant => { let m = close_letter(b); unit }, Sealed(claim) => { let n = close_letter(Cabinet::Sealed(claim)); let m = close_letter(b); unit }, } }',
'BAD_arm_leaks':'fn main() -> unit { '+K+'match c { Vacant => { unit }, Sealed(claim) => { unit }, } }',
'BAD_arm_twice':'fn finish(claim: Claim) -> u8 { close_letter(Cabinet::Sealed(claim)) }\nfn main() -> unit { '+K+'match c { Vacant => { unit }, Sealed(claim) => { let n = finish(claim); let k = finish(claim); unit }, } }',
'ok_arm_return':'fn f() -> u8 { '+K+'match c { Vacant => { u8(1) }, Sealed(claim) => { return close_letter(Cabinet::Sealed(claim)); }, } }\nfn main() -> unit { let r = f(); assert(r == u8(1)) }',
'ok_arm_opens_inside':'fn main() -> unit { '+K+'match c { Vacant => { unit }, Sealed(claim) => { let e = open_letter(u8(9)); let n = close_letter(Cabinet::Sealed(claim)); let k = close_letter(e); unit }, } }',
'ok_arm_nested_match':'fn main() -> unit { '+K+'match c { Vacant => { unit }, Sealed(claim) => { let d = Cabinet::Sealed(claim); match d { Vacant => { unit }, Sealed(again) => { let n = close_letter(Cabinet::Sealed(again)); unit }, } }, } }',
'ok_two_empty_sums':'fn main() -> unit { '+K+'let d = Cabinet::Vacant; match c { Vacant => { let k = close_letter(d); unit }, Sealed(claim) => { let n = close_letter(Cabinet::Sealed(claim)); let k = close_letter(d); unit }, } }',
'ok_in_loop':'fn main() -> unit { let z = loop (i = u8(0)) { if (i < u8(3)) { '+K+'match c { Vacant => { unit }, Sealed(claim) => { let n = close_letter(Cabinet::Sealed(claim)); unit }, }; continue(i + u8(1)); } else { break i; } }; assert(z == u8(3)) }',
'ok_value_result':'fn main() -> unit { '+K+'let r = match c { Vacant => { u8(4) }, Sealed(claim) => { close_letter(Cabinet::Sealed(claim)) }, }; assert(r == u8(4)) }',
'BAD_value_result_assert':'fn main() -> unit { '+K+'let r = match c { Vacant => { u8(4) }, Sealed(claim) => { close_letter(Cabinet::Sealed(claim)) }, }; let q = u8(1) / (r - u8(4)); unit }',
'ok_swap_result':'fn main() -> unit { let b = open_letter(u8(3)); '+K+'let e = match c { Vacant => { b }, Sealed(claim) => { let n = close_letter(b); Cabinet::Sealed(claim) }, }; let k = close_letter(e); unit }',
'ok_loop_in_arm':'fn main() -> unit { '+K+'match c { Vacant => { unit }, Sealed(claim) => { let z = loop (i = u8(0)) { if (i < u8(3)) { continue(i + u8(1)); } else { break i; } }; let n = close_letter(Cabinet::Sealed(claim)); unit }, } }',
'ok_replace_then':'fn main() -> unit { let c = open_letter(u8(2)); let k = close_letter(c); let d = Cabinet::Vacant; match d { Vacant => { unit }, Sealed(claim) => { let n = close_letter(Cabinet::Sealed(claim)); unit }, } }',
}
def go(a):
    p=subprocess.run(a,capture_output=True,text=True,timeout=20);m=re.findall(r'\[([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+)\]',p.stderr);return str(p.returncode)+(('/'+m[0]) if m else '')
T='/home/user/NewLang_Compiler/tests/p2507/trace.c'
for n,s in D.items():
    row=[n]
    for d in('heap','own'):
        f=f'/tmp/w/un/{d}_{n}.nl';open(f,'w').write(pre[d]+s+'\n')
        a,b,c=go(['bold/newlangc','--check',f]),go(['bnew/newlangc','--check',f]),go(['bnew/newlangc','--emit-c17-to','/tmp/w/x.c',f]);x=''
        if c=='0':
            q=subprocess.run(['gcc-14','-std=c17','-O1','-w','-fsanitize=address,undefined','x.c',T,'-Wl,--wrap=malloc,--wrap=calloc,--wrap=free','-o','x.x'],capture_output=True,text=True)
            if q.returncode:x='CCFAIL'+q.stderr[:200]
            else:
                for k in '0123':
                    r=subprocess.run(['./x.x'],capture_output=True,text=True,env=dict(os.environ,P2507_FAIL=k));t=r.stdout.split();A=sum(y[0]=='A' for y in t);F=sum(y[0]=='F' for y in t);x+='ok ' if r.returncode==0 and A==F and 'anitizer' not in r.stderr else f'BAD({r.returncode},{A},{F}) '
        row.append(f'{d}: {a} -> {b} c17={c} {x}')
    print(' | '.join(row))
