from pathlib import Path
import sys

inputs=Path(sys.argv[1])/'inputs'
for kind,prefix in [('N2-typed','owner-entry'),('R1-then','owner-entry-mixed')]:
 for side in ('true','false'):
    s=(inputs/f'{kind}-{side}.nl').read_text()
    helper='''fn close_node(address: ptr<Node>, ticket: Allocation, lifetime: LifetimeDomain) -> unit {
    let ended = loan_exclusive_read(lifetime) { |ending| destroy(address, ending) };
    let bytes = erase_slot<Node>(ended);
    finalize_domain(lifetime);
    deallocate(ticket, bytes);
    unit
}
'''
    before=s.index('                let vacant_again =')
    after=s.index('                unit\n',before)
    s=s[:before]+'                close_node(p, allocation, domain);\n'+s[after:]
    s=s.replace('fn choose_packet(',helper+'\nfn choose_packet(',1)
    (inputs/f'{prefix}-{side}.nl').write_text(s)
