from pathlib import Path
import sys


here = Path(__file__).resolve().parent
original_path = Path(sys.argv[1])
original = original_path.read_bytes().decode('utf-8')
(here / 'original.pank').write_bytes(original_path.read_bytes())

validation = '''        if (fields == usize(18446744073709551615)) {
            break Option<usize>::None;
        } else { };
'''
branch = '        if (end == len(line)) {\n'
assert original.count(branch) == 1
(here / 'overflow-guard.pank').write_text(original.replace(branch, validation + branch))

rewritten_branch = '''        let count = fields + usize(1);
        if (end == len(line)) {
            break Option<usize>::Some(count);
        } else {
            continue(end + usize(1), count);
        }
'''
old_branch = '''        if (end == len(line)) {
            break Option<usize>::Some(fields + usize(1));
        } else {
            continue(end + usize(1), fields + usize(1));
        }
'''
assert original.count(old_branch) == 1
(here / 'guarded-common-increment.pank').write_text(
    original.replace(old_branch, validation + rewritten_branch))
