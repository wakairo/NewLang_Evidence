"""python3 faults.py TREE WORK [NAME...]: undo one part of the change at a time and run tests/p2524/run.py, which must fail."""
import os, pathlib, shutil, subprocess, sys
tree, work = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
S, M, G = 'semantic_check.c', 'main.c', 'integer_guard.c'
F = {
 'none': (S, '', ''),
 'a-same-value': (S, 'after.current_fact <= entry->last_value_fact)', 'after.current_fact <= entry->last_value_fact ||\n        after.current_value <= entry->value_count)'),
 'b-shared': (M, 'export_call_check(call, library ? context : alone, &diagnostic)', 'export_call_check(call, context, &diagnostic)'),
 'c-entry': (M, 'if (check_only && !entry_point) {', 'if (check_only && !entry_point && sum) {'),
 'd-u8': (S, 'if (nl_byte_u8_conversion_pair(source_kind, target->kind))', 'if (0)'),
 'd-copy': (S, '                         type.kind == NL_TYPE_BYTE ||\n                         type.kind == NL_TYPE_ARRAY ||', '                         type.kind == NL_TYPE_ARRAY ||'),
 'd-linear': (G, 'type.kind == NL_TYPE_BYTE ? NL_TYPE_U8\n                                                        : type.kind', 'type.kind'),
 'i-child': (S, 'ordinary_copy_child_replace(\n                 check, args[0], c->values[first - 1].reference, old)) ||\n            (kind != NL_CHECKED_SWAP && array_child_root(c, place) &&\n             nl_ordinary_copy_product_type(c, old.type));',
             'ordinary_copy_child_replace(\n                 check, args[0], c->values[first - 1].reference, old));'),
 'j-none': (G, 'return linear_proved(&goal, path, fits);\n}\n\n', 'return linear_proved(&goal, path, fits) && ((*fits = false), true);\n}\n\n'),
 'j-any': (G, 'return linear_proved(&goal, path, fits);\n}\n\n', 'return linear_proved(&goal, path, fits) && ((*fits = true), true);\n}\n\n'),
 'j-check-only': (S, 'arg, checked_path(check), &fits)) {', 'arg, checked_path(check), &fits) || !(fits = true)) {'),
 'e-callee': (S, 'd = faulty_definition(&check, declarations, total, d);', '(void)faulty_definition;'),
 'e-path': (S, 'caller->diagnostic_path = path;', '(void)path;'),
}
env = {**os.environ, 'CC': 'gcc-14'}
for name in sys.argv[3:] or F:
    file, old, new = F[name]; d = work / name
    shutil.rmtree(d, ignore_errors=True); shutil.copytree(tree / 'src', d / 'src')
    for x in ('CMakeLists.txt', 'include', 'tests', 'cmake', 'identity'):
        if (tree / x).exists(): os.symlink(tree / x, d / x)
    text = (d / 'src' / file).read_text(); count = text.count(old) if old else 1
    if old and count < 1: print(name, 'NOT FOUND'); continue
    if name.startswith('j-') and file == G and count > 1:
        i = text.index('bool nl_integer_linear_conversion('); j = text.index(old, i); text = text[:j] + new + text[j + len(old):]
    elif old and count > 1: print(name, 'found', count); continue
    elif old: text = text.replace(old, new)
    (d / 'src' / file).write_text(text)
    q = subprocess.run(['gcc-14', '-std=c17', '-O1', '-w', '-o', d / 'newlangc'] + os.environ['FLAGS'].split()
                       + sorted(str(p) for p in (d / 'src').glob('*.c') if p.name not in os.environ.get('SKIP', '').split()) , capture_output=True, text=True, cwd=d, env=env)
    if q.returncode: print(name, 'BUILD', q.stderr[-400:]); continue
    q = subprocess.run([sys.executable, '-B', tree / 'tests/p2524/run.py', d / 'newlangc', 'gcc-14', 'none'], capture_output=True, text=True)
    print(name, 'tests', 'pass' if not q.returncode else 'FAIL ' + q.stderr.strip().splitlines()[-1][:160], flush=True)
