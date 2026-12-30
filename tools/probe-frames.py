"""Create source probes for effects on an otherwise valid owner-selector arm."""
from pathlib import Path
import sys

base=Path(sys.argv[1]).read_text()
dest=Path(sys.argv[2])
dest.mkdir(exist_ok=True)
start='''        let OneBacking { allocation, raw } = second;'''
assert base.count(start)==1
extra_domain='''        let extra_lifetime = lifetime_domain();
        finalize_domain(extra_lifetime);
'''
extra_grant='''        match try_allocate_one<Node>() {
            None => { unit },
            Some(extra) => {
                let OneBacking { allocation: third, raw: area } = extra;
                deallocate(third, area)
            },
        };
'''
full_close='''        let OneBacking { allocation: prior_allocation, raw: prior_bytes } = second;
        let prior_slot = into_slot<Node>(prior_bytes);
        let previous_domain = lifetime_domain();
        let previous_root = loan_read(previous_domain) { |stable|
            initialize(prior_slot, Node { next: Option<ptr<Node>>::None, payload: u8(19) }, stable)
        };
        let prior_rest = loan_exclusive_read(previous_domain) { |ending|
            destroy(previous_root, ending)
        };
        let restored = erase_slot<Node>(prior_rest);
        finalize_domain(previous_domain);
        deallocate(prior_allocation, restored);
'''
for name,body in {'transient-domain':extra_domain,'extra-allocation-and-release':extra_grant}.items():
    (dest/(name+'.nl')).write_text(base.replace(start,body+start))
ordinary='''        let OneBacking { allocation, raw } = second;
        deallocate(allocation, raw);
'''
assert base.count(ordinary)==1
(dest/'peer-typed-incarnation.nl').write_text(base.replace(ordinary,full_close))
