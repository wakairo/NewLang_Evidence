"""Check the relation from real arm frames to the downstream permit evidence."""
from pathlib import Path
import re
import sys

root=Path(sys.argv[1])
select=re.compile(r'F29 select at=(\d+) arm=(\d) left=(\d+/\d+) right=(\d+/\d+) representative=(\d+/\d+) actual=(\d+/\d+)')
frame=re.compile(r'F29 frame at=(\d+) selected=(\d+/\d+) peer=(\d+/\d+) returning=\d valid=1')
binding=re.compile(r'F29 binding_permit at=\d+ symbol=picked value=(\d+) backing=(\d+)')
terminal=re.compile(r'F29 owner_entry at=\d+ root=(\d+) inc=(\d+) alloc=(\d+) domain=(\d+)')
print('case\tentry\tarm\tleft\tright\trepresentative\tactual\tterminal-root/incarnation/backing/domain')
for group in ('same-owner','owner-entry-mixed'):
    for setting in ('true','false'):
        case=f'{group}-{setting}'
        for entry in ('check','emit'):
            lines=(root/'reading'/f'{case}-{entry}'/'stderr').read_text().splitlines()
            records=set()
            where=[i for i,line in enumerate(lines) if select.fullmatch(line)]
            for lower, index, upper in zip([-1]+where,where,where[1:]+[len(lines)]):
                site,arm,left,right,representative,actual=select.fullmatch(lines[index]).groups()
                before=[m.groups() for line in lines[lower+1:index] if (m:=frame.fullmatch(line))]
                if not {left,right}<={v for s,v,p in before if s==site}:
                    continue
                after=lines[index+1:upper]
                use=[m.groups() for line in after if (m:=binding.fullmatch(line))]
                if actual not in {'/'.join(pair) for pair in use}:
                    continue
                if group=='same-owner' and left==right==representative==actual:
                    records.add((arm,left,right,representative,actual,'-'))
                if group=='owner-entry-mixed':
                    end=[m.groups() for line in after if (m:=terminal.fullmatch(line))]
                    for proof in end:
                        if actual.split('/')[1]==proof[2]:
                            records.add((arm,left,right,representative,actual,'/'.join(proof)))
            assert {r[0] for r in records}=={'0','1'},(case,entry,records)
            if group=='owner-entry-mixed':
                assert any(arm=='0' and rep!=actual for arm,_,_,rep,actual,_ in records)
            for row in sorted(records):
                print(case,entry,*row,sep='\t')
