from pathlib import Path

root=Path(sys_path) if (sys_path:=__import__('sys').argv[1]) else Path.cwd()
subjects=root/'inputs'
for side in ('true','false'):
    source=(subjects/f'N2-typed-{side}.nl').read_text()
    actual='''    } else {
        let OneBacking { allocation, raw } = first;
        deallocate(allocation, raw);
        second
    };'''
    same='''    } else {
        let OneBacking { allocation, raw } = second;
        deallocate(allocation, raw);
        first
    };'''
    assert source.count(actual)==1
    (subjects/f'same-owner-{side}.nl').write_text(source.replace(actual,same))
