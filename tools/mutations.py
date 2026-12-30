from pathlib import Path
p=Path('probes')
src=(p/'loop-if-owner-and-break.nl').read_text()
src=src.replace('if (full) { assert(v == u8(53) || v == u8(0)); } else { assert(v == u8(0)); };','assert(v == u8(53) || v == u8(0));')
(p/'loop-same-owner-break-return.nl').write_text(src)
for name,ret in [
('loop-same-owner-drop','return Cabinet::Vacant;'),
('loop-same-owner-replace','let n = close_letter(c); return open_letter(u8(61));'),
('loop-same-owner-ended','let n = close_letter(c); return c;'),
('loop-same-owner-explicit-early','return c;'),
]:
    new=src.replace('return c;',ret)
    if name.endswith('early'):
        new=new.replace('assert(cookie == u8(219));','assert(cookie == u8(219));\n    if (cookie == u8(0)) { return c; } else { unit };')
    (p/(name+'.nl')).write_text(new)
