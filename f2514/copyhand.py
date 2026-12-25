import subprocess,sys
H='fn f(d: span<write,u8>, s: span<read,u8>, n: usize) -> usize { %s }\nfn main() -> unit { unit }\n'
G='if (n <= len(s)) { if (n <= len(d)) { %s } else { usize(0) } } else { usize(0) }'
C={
'chunk ok':G%'loop (i = usize(0), k = usize(0)) { if (i < n) { copy_elements(subspan(d, k, usize(1)), subspan(s, i, usize(1))); if (read(element(s, i)) == u8(0)) { continue(i + usize(1), k); } else { continue(i + usize(1), k + usize(1)); } } else { break k; } }',
'chunk bad len':G%'loop (i = usize(0), k = usize(0)) { if (i < n) { copy_elements(subspan(d, k, usize(1)), subspan(s, i, i)); continue(i + usize(1), k); } else { break k; } }',
'chunk bad k':G%'loop (i = usize(0), k = usize(0)) { if (i < n) { copy_elements(subspan(d, k, usize(1)), subspan(s, i, usize(1))); continue(i + usize(1), k + usize(2)); } else { break k; } }',
'result ok':G%'let k = loop (i = usize(0), k = usize(0)) { if (i < n) { if (read(element(s, i)) == u8(0)) { continue(i + usize(1), k); } else { continue(i + usize(1), k + usize(1)); } } else { break k; } }; copy_elements(subspan(d, usize(0), k), subspan(s, usize(0), k)); k',
'result ok, i is n at the end':G%'let k = loop (i = usize(0), k = usize(0)) { if (i < n) { if (read(element(s, i)) == u8(0)) { continue(i + usize(1), k); } else { continue(i + usize(1), k + usize(1)); } } else { break i; } }; copy_elements(subspan(d, usize(0), k), subspan(s, usize(0), n)); k',
'equal by loop bad':G%'let k = loop (i = usize(0), k = usize(0)) { if (i < n) { if (read(element(s, i)) == u8(0)) { continue(i + usize(1), k); } else { continue(i + usize(1), k + usize(1)); } } else { break k; } }; copy_elements(subspan(d, usize(0), k), subspan(s, usize(0), n)); k',
'whole bad':'copy_elements(d, s); len(d)','whole one side bad':'if (len(d) <= len(s)) { copy_elements(d, s); len(d) } else { usize(0) }','whole ok':'if (len(d) == len(s)) { copy_elements(d, s); len(d) } else { usize(0) }',
'two sides ok':'if (len(d) <= len(s)) { if (len(s) <= len(d)) { copy_elements(d, s); len(d) } else { usize(0) } } else { usize(0) }',
}
F='struct T { u: usize, v: usize }\nfn g(d: span<write,u8>, s: span<read,u8>, o: ref<write,T>) -> unit { let n = read(o@u); if (n <= len(d)) { if (n <= len(s)) { let a = subspan(d, usize(0), n); %s let b = subspan(s, usize(0), %s); copy_elements(a, b) } else { unit } } else { unit } }\nfn main() -> unit { unit }\n'
P=[(k,H%v) for k,v in C.items()]+[('field ok',F%('','read(o@u)')),('field changed bad',F%('store(o@u, usize(0));','read(o@u)')),('field other ok',F%('store(o@v, usize(0));','read(o@u)')),('field other bad',F%('','read(o@v)'))]
for k,t in P:
    q=subprocess.run([sys.argv[1],'--check','/dev/stdin'],input=t,capture_output=True,text=True); r='OK' if not q.returncode else q.stderr[q.stderr.find('['):q.stderr.find(']')+1]
    print('!!!' if 'bad' in k and r=='OK' else '   ',k,r)
