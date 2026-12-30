from pathlib import Path
root=Path('evidence/groups/formal/inputs')
formal=(root/'runtime-actual-and-terminal-result.nl').read_text().replace('assert(close_letter(empty) == u8(0));',
    'let ez = close_letter(empty);\n    assert(ez == u8(0));').replace(
    'assert(if (full) { v == u8(53) || v == u8(0) } else { v == u8(0) });',
    'if (full) { assert(v == u8(53) || v == u8(0)); } else { assert(v == u8(0)); };')
Path('probes/formal-correct.nl').write_text(formal)
variants={
'loop-simple':'loop (i = u8(0)) { return c; };',
'loop-simple-two':'loop (i = u8(0)) { if (full) { return c; } else { let n = close_letter(c); return Cabinet::Vacant; }; };',
'loop-simple-two-if':'if (full) { loop (i = u8(0)) { return c; }; } else { let n = close_letter(c); return Cabinet::Vacant; };',
'loop-repeat-two':'loop (i = full) { if (i) { return c; } else { let n = close_letter(c); return Cabinet::Vacant; }; };',
'loop-tail-close-first':'if (full) { return c; } else { unit };\n    loop (i = u8(0)) { let n = close_letter(c); return Cabinet::Vacant; };',
'loop-tail-return-first':'if (full) { loop (i = u8(0)) { return c; }; } else { unit };\n    let n = close_letter(c); Cabinet::Vacant',
'loop-uniform-empty':'let n = close_letter(c);\n    loop (i = u8(0)) { if (full) { return Cabinet::Vacant; } else { break unit; }; };\n    Cabinet::Vacant',
'loop-uniform-actual':'loop (i = u8(0)) { if (full) { return c; } else { break unit; }; };\n    c',
'loop-if-owner-and-break':'loop (i = u8(0)) { if (i == u8(0)) { continue(i + u8(1)); } else { if (full) { return c; } else { break unit; }; }; };\n    c',
'loop-no-return-as-control':'let n = loop (i = u8(0)) { if (i == u8(0)) { continue(i + u8(1)); } else { break i; }; };\n    if (full) { c } else { let n = close_letter(c); Cabinet::Vacant }',
'loop-owner-slot':'loop (p = c, i = u8(0)) { if (i == u8(0)) { continue(p, i + u8(1)); } else { if (full) { return p; } else { let n = close_letter(p); return Cabinet::Vacant; }; }; };',
'loop-same-consumed-fresh':'let n = close_letter(c);\n    loop (i = u8(0)) { return open_letter(u8(61)); };',
}
prefix=formal[:formal.index('    if (full) { c } else')]
suffix=formal[formal.index('\nfn main()'):]
for name,body in variants.items():
    Path('probes/'+name+'.nl').write_text(prefix+'    '+body+'\n}\n'+suffix)
