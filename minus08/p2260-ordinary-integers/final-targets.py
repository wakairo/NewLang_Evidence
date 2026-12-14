from pathlib import Path
import re
import shlex
import sys

build = Path(sys.argv[1]).resolve()
initial = Path(sys.argv[2]).read_text()
failed = set(re.findall(r'Test\s+#\d+:\s+([^\s]+)\s+\.+\*\*\*(?:Failed|Timeout|Exception)', initial))
family = re.compile(r'^(p(1544|1549|1554|1561|1567|1572|1579|1592|1596|1605|1673|1682|1687|1694|1875|1878|1907|1931|1945|2007|2011|2073|2177|2227|2234|2260|497|504|589|596|603|605|626|628|633|634|651)_|p2175_ordinary_if_edges|p2143_if_comparison|cli\.check_source)')
targets = {Path(row).name.removesuffix('.dir') for row in
           (build/'CMakeFiles/TargetDirectories.txt').read_text().splitlines()}
selected = set()
# Native observers and rollback tools reached through Python runners.
required = {'newlangc', 'p2227_observe', 'p2234_owned', 'p713_public_probe',
            'p718_gate_test', 'p733_driver_test'}
for path in build.rglob('CTestTestfile.cmake'):
    for name, command in re.findall(r'^add_test\(\[=\[(.*?)\]=\] (.*)\)$', path.read_text(), re.M):
        if name not in failed and not family.search(name):
            continue
        selected.add(name)
        for arg in shlex.split(command):
            other = Path(arg)
            if other.parent == build and other.name in targets:
                required.add(other.name)
assert selected and failed <= selected, failed - selected
Path('evidence/final-selected.txt').write_text('\n'.join(sorted(selected)) + '\n')
Path('evidence/final-targets.txt').write_text('\n'.join(sorted(required)) + '\n')
print(len(selected), 'tests;', len(required), 'compile targets;', len(failed), 'initial failures included')
