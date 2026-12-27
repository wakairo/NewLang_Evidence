"""固定する前の読み合わせ。仕様書の綴りと区切りだけを見る。コンパイラではない。"""
import re, sys, pathlib
core = set('unit true false i8 i16 i32 i64 u8 u16 u32 u64 m8 m16 m32 m64 usize byte fn let return match if else loop continue break'.split())
ops = set('read replace store swap len element subspan array_span copy_elements release_heap assert'.split())
for path in map(pathlib.Path, sys.argv[1:]):
    s = path.read_text(); lines = s.split('\n')
    stack = []
    for n, line in enumerate(lines, 1):
        for ch in line:
            if ch in '({': stack.append((ch, n))
            elif ch in ')}':
                if not stack or stack[-1][0] != {')': '(', '}': '{'}[ch]: print(path, n, 'unbalanced', ch); sys.exit(1)
                stack.pop()
    if stack: print(path, 'open', stack)
    for n in range(len(lines) - 1):
        a, b = lines[n].strip(), lines[n+1].strip()
        if a.endswith('}') and b and not re.match(r'[})&|]|fn |struct |sum |export|else|in ', b) and lines[n].startswith(' '):
            print(path, n + 1, 'missing ; ?', a, '//', b)
    scopes = [set()]
    for m in re.finditer(r'\{(?: \|(\w+)\|)?|\}|let (\w+) =|let \w+ \{([^}]*)\} =|(\w+)\((\w+)\) => |loop \(([^{]*)\) \{|fn \w+\((.*?)\) ->', s, re.S):
        t = m.group(0); n = s[:m.start()].count('\n') + 1
        def bind(name):
            if name in core or name in ops: print(path, n, 'reserved or hides core op', name)
            if name in scopes[-1]: print(path, n, 'bound again', name)
            scopes[-1].add(name)
        if t.startswith('loop'):
            scopes.append(set(re.findall(r'(\w+) = ', m.group(6))))
        elif t.startswith('{'):
            scopes.append(set()); 
            if m.group(1): bind(m.group(1))
        elif t == '}': scopes.pop()
        elif m.group(2): bind(m.group(2))
        elif m.group(3):
            for f in m.group(3).split(','): bind(f.split(':')[-1].strip())
        elif m.group(7) is not None:
            ps = re.findall(r'(\w+):', m.group(7))
            if len(ps) != len(set(ps)): print(path, n, 'same parameter')
            for p in ps:
                if p in core or p in ops: print(path, n, 'parameter', p)
    names = re.findall(r'^(?:export\(c\) |unchecked extern\(c\) )?(?:fn|struct|sum) (\w+)', s, re.M)
    for x in names:
        if names.count(x) > 1 or x in core or x in ops: print(path, 'declaration', x)
    calls = set(re.findall(r'(?<![\w@:|>])([a-z_]\w*)\(', s)) - set(names) - core - ops
    print(path.name, sorted(calls - set('loan_read loan_write try_heap_array initialize destroy deallocate finalize_domain lifetime_domain ref_from_ptr loan_exclusive_read extern export'.split())) or 'ok')
