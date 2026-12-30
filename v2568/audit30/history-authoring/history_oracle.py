"""Independent dictionary/value-history oracle for the two-bank historical guard."""
from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from random import Random
import sys

sys.dont_write_bytecode = True
FIXTURE = (Path(__file__).resolve().parents[2] / "audit29" / "owner-audit-4x")
spec = spec_from_file_location("existing_frame_oracle", FIXTURE/"rig/oracle.py")
base = module_from_spec(spec)
sys.modules[spec.name] = base
spec.loader.exec_module(base)
f = base.frame
op = base.operation
respond = base.response


def acquire(heap, size, events, tag):
    heap.next_id += 1
    ident = heap.next_id
    ok = ident != heap.fail
    heap.trace.append(("calloc", ident, size, ok))
    events.append((tag, ident, ok))
    if not ok:
        return None
    heap.live.add(ident)
    heap.peak = max(heap.peak, len(heap.live))
    return ident


class Index:
    def __init__(self, heap, owners, depth):
        self.heap = heap
        self.depth = depth
        self.live = list(owners)
        self.state = ({}, {})
        self.prior = {}
        self.rev = 0
        self.events = []
        self.selections = []

    def archive(self, before, after):
        for key in before.keys() | after.keys():
            if before.get(key) != after.get(key):
                self.prior[key] = [before.get(key), *self.prior.get(key, [])][:self.depth-1]

    def process(self, encoded):
        if encoded[0] == 5:
            return self.guarded(encoded)
        initial = self.state[0].copy()
        state = list(self.state)
        output, self.rev = base.transact(self.heap, state, self.live, self.rev, encoded)
        self.state = tuple(state)
        self.archive(initial, self.state[0])
        return output

    def guarded(self, encoded):
        _, count, packed, options = encoded[:4]
        key, age = packed % 16, packed // 16
        if count > 3 or options > 1 or age >= self.depth:
            return respond(2, 0, self.rev, 0)
        if count == 0:
            return respond(0, 0, self.rev, 0)
        first = self.heap.next_id + 1
        prepared = self.heap.staged(2)
        self.events.append(("guard-stage", first, prepared is not None))
        if prepared is None:
            return respond(3, 0, self.rev, 0)

        def rollback(code):
            for owners in prepared:
                self.heap.release(owners)
            return respond(code, len(replies), self.rev, 0, replies)

        working = [bank.copy() for bank in self.state]
        writes, replies = [], []
        for slot in range(count):
            cmd = encoded[4+4*slot:8+4*slot]
            plan = base.action(working,cmd)
            replies.append(plan.reply)
            if plan.reply[0] != 0:
                if options == 1 and plan.reply[0] == 1 and cmd[0] in base.QUERY:
                    continue
                return rollback(plan.reply[0])
            if plan.banks:
                writes.append(plan.banks)
                base.apply(working,plan.changes)
        current = self.state[0].get(key)
        previous = self.prior.get(key,[])
        historical = current if age == 0 else (previous[age-1] if age <= len(previous) else None)
        selected = {
            "key":key,"age":age,"available_predecessors":len(previous),"historical":historical,
            "current":current,"prepared_b":working[1].get(key),"prepared_a":working[0].get(key),
            "old_b_present":key in self.state[1],
        }
        self.selections.append(selected)
        if not (
            set().union(*writes) == {0,1} and key not in self.state[1] and current is not None
            and historical is not None and working[0].get(key) == current
            and working[1].get(key) == historical
        ):
            selected["disposition"] = "guard-rejected"
            return rollback(4)
        packet = acquire(self.heap, 32, self.events, "late-commit-packet")
        if packet is None:
            selected["disposition"] = "late-allocation-failed"
            return rollback(3)
        selected["disposition"] = "published"
        self.archive(self.state[0],working[0])
        self.state = tuple(working)
        self.heap.release((packet,))
        for bank, owners in enumerate(prepared):
            self.heap.release(self.live[bank])
            self.live[bank] = owners
        self.rev = (self.rev + 1) % 256
        return respond(0, len(replies), self.rev, len(writes), replies)


def expected(commands, initial, fail, depth, log=False):
    heap = base.Heap(fail)
    size = len(commands)
    if size > 1024 or size%16 != 0 or len(initial) < size:
        return 2,initial,heap,[],[]
    if size == 0:
        return 0,initial,heap,[],[]
    owners = heap.staged(2)
    if owners is None:
        return 3,initial,heap,[],[]
    index = Index(heap,owners,depth)
    history = acquire(heap,32+16*(2*depth-1),index.events,"persistent-journal")
    if history is None:
        heap.release([owner for pair in owners for owner in pair])
        return 3,initial,heap,index.events,[]
    output = b"".join(index.process(commands[i:i+16]) for i in range(0,size,16))
    heap.release((history,))
    heap.release([owner for pair in index.live for owner in pair])
    assert not heap.live
    return 0,output+initial[size:],heap,index.events,index.selections if log else []


def put(key, value, tag=2):
    return f(0,op(0,key,tag,value))


def guard(key, age, tag, value, a_slot=(0,8,10,33)):
    return f(5,a_slot,op(128,key,tag,value),op(130,key),revision=16*age+key)


def probe(*keys):
    return b"".join(f(4, op(2,key),op(130,key),options=1) for key in keys)


def corpus():
    yield from ((f"baseline/{k}",v) for k,v in base.frame_corpus().items() if k!="malformed_mode")
    seed = put(1,10) + put(1,20) + put(5,65,6)
    other = put(7,17,9)
    current = guard(1,0,2,20)
    cases = {
        "current": seed+current,
        "old-value-over-qualified-age": seed+guard(1,1,2,10),
        "late-packet-poison": put(1,10)+put(5,42,6)
                              +guard(1,0,2,10,a_slot=op(4,5,0,1))
                              +guard(5,1,6,42,a_slot=op(0,8,10,2)),
        "valid-age-empty": seed+f(5,revision=1),
        "unavailable-early-history": put(1,20)+guard(1,2,2,20),
        "invalid-header": seed+bytes([5,4,0x01,0])+bytes(12),
        "old-valued-tag": put(1,10,3)+put(1,20,2)+guard(1,1,3,10),
        "detect-latest-value": seed+guard(1,1,2,20),
        "detect-latest-tag": put(1,10,3)+put(1,20,2)+guard(1,1,2,10),
        "unrelated-a-and-b-write": seed+other+f(0,op(128,6,7,27))+guard(1,1,2,10),
        "identical-value-write-publishes": seed+put(1,20)+guard(1,1,2,10),
        "preview-does-not-count": seed+f(3,op(4,1,0,4),op(128,3,7,24))+guard(1,1,2,10),
        "failed-slot-does-not-count": seed+f(1,op(4,1,0,4),op(129,6))+guard(1,1,2,10),
        "no-change-in-final-state": seed+f(1,op(4,1,0,4),op(0,1,2,20))+guard(1,1,2,10),
        "multiple-writes-coalesce": seed+f(1,op(4,1,0,4),op(4,1,0,4))+guard(1,1,2,20),
        "deleted-state-at-age1": seed+f(0,op(1,1))+put(1,30,3)+guard(1,1,2,20),
        "old-record-across-deletion-at-age2": seed+f(0,op(1,1))+put(1,30,3)+guard(1,2,2,20),
        "guard-failure-does-not-count": seed+guard(1,1,2,99,a_slot=op(4,5,0,1))
                                         +guard(5,1,6,65,a_slot=op(0,8,10,2)),
        "fatal-slot-prior-to-missing-history": put(1,20)+f(5,op(0,8,10,33),op(128,1,2,20),op(129,9),
                                                         revision=0x21,options=1),
        "tolerated-lookup-keeps-slot": seed+f(5,op(130,1),op(0,8,10,33),op(128,1,2,10),
                                               revision=0x11,options=1),
        "preserve-current-a": seed+guard(1,1,2,10,a_slot=op(4,1,0,1)),
        "old-b-present": seed+f(0,op(128,1,3,17))+guard(1,1,2,10),
        "guarded-publish-becomes-history": put(1,10)+put(5,42,6)+guard(1,0,2,10,a_slot=op(4,5,0,1))
                                           +guard(5,1,6,42,a_slot=op(0,8,10,2)),
        "newest-a-key-uses-own-history": seed+put(5,66,6)+put(5,67,6)
                                         +guard(1,1,2,10)+guard(5,2,6,65),
    }
    for k,v in cases.items():
        yield f"history/{k}",v+probe(1,5,8)+put(15,42,15)+probe(1,5,8)
    for age in (1, 2, 4, 8, 15):
        turns = []
        for x in range(age+1):
            turns.append(put(1,10+x))
            turns.append(f(3,op(4,1,0,19)) if x % 2 else put(6,x,7))
        turns += [guard(1,age,2,10),probe(1,6,8)]
        yield f"deep/d{age}-mixed-chronology", b"".join(turns)
    long_history = []
    for turn in range(16):
        long_history.append(put(1,10+turn))
        if turn < 15:
            long_history.extend((
                f(0,op(128,6,7,8+turn)),
                f(3,op(4,1,0,1)),
                f(1,op(4,1,0,1),op(129,15)),
            ))
    long_history.extend((guard(1,15,2,10),probe(1),probe(6)))
    assert len(long_history)==64
    yield "deep/oldest-of-sixteen-at-full-64-frames",b"".join(long_history)
    entries = [put(1,10+i) for i in range(19)]
    # Exercise oldest retained entry after eviction, with an adjacent older expected value.
    yield "deep/evicted-boundary-good", b"".join(entries)+guard(1,15,2,13)+probe(1,8)
    yield "deep/evicted-boundary-bad", b"".join(entries)+guard(1,15,2,12)+probe(1,8)
    rng = Random(300116)
    for trial in range(10):
        k1, k2 = rng.sample(range(0, 6), 2)
        t1, t2 = rng.sample(range(1, 8), 2)
        selected_age = rng.randrange(1,16)
        setup = [put(k1,80,t1),put(k2,60,t2)]
        for phase in range(1,selected_age+1):
            setup += [put(k1,80+phase,t1)]
            if phase % 3 == 0:
                setup += [put(k2,60+phase,t2)]
            if phase % 4 == 0:
                setup += [f(3,op(0,k1,t1,17))]
        exact = (trial % 2 == 0)
        end = [guard(k1,selected_age,t1,80 if exact else 81),probe(k1,k2,8)]
        yield f"fixed-history/{trial:02d}",b"".join(setup+end)


def trials(depth):
    for name,commands in corpus():
        cap = len(commands)-1 if name=="baseline/capacity" else min(1060,len(commands)+13)
        initial = bytes([195]) * cap
        _,_,heap,events,_ = expected(commands,initial,0,depth)
        if name.startswith(("baseline/fixed_random_","fixed-history/","deep/")) or name=="baseline/maximum_64_frames":
            # Cover all guard and commit allocation positions, and a fixed set for large prefixes.
            important = {start+i for kind,start,_ in events if kind=="guard-stage" for i in range(4)}
            important.update(start for kind,start,_ in events if kind=="late-commit-packet")
            positions = sorted({n for n in (0,1,4,5,6,heap.next_id//2,heap.next_id,*important)
                                if n<=heap.next_id})
        else:
            positions = range(heap.next_id+1)
        for fault in positions:
            yield name,commands,initial,fault


def coverage(depth):
    states, events, ages = Counter(), Counter(), Counter()
    positions = 0
    for _,data,out,fail in trials(depth):
        positions += 1
        _,_,_,event_list,selected = expected(data,out,fail,depth,log=True)
        for category,_,success in event_list:
            events[f"{category}:{'success' if success else 'failed'}"] += 1
        for record in selected:
            states[record["disposition"]] += 1
            if record["disposition"]=="published":
                ages[record["age"]] += 1
    return {"positions":positions,"scripts":len(dict(corpus())),"journal_events":dict(events),
            "guard_dispositions":dict(states),"published_age_observations":dict(ages)}


if __name__ == "__main__":
    import json
    print(json.dumps({depth:coverage(depth) for depth in (1,8,16)},indent=2))
