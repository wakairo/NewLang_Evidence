from pathlib import Path
import sys

name, mode_text, log_name, exit_name, stderr_name = sys.argv[1:]
mode = int(mode_text)
assert Path(exit_name).read_text().strip() == "0"
assert not Path(stderr_name).read_bytes()
entries = [line.split() for line in Path(log_name).read_text().splitlines()]
events = [(parts[0], tuple(int(value) for value in parts[1:])) for parts in entries]

def seen(kind):
    return [values for event, values in events if event == kind]

def position(kind, first):
    return next(index for index, (event, values) in enumerate(events)
                if event == kind and values and values[0] == first)

truth = name.endswith("-true")
raw = name.startswith("n2-raw")
lt = name.startswith("lt-same")
selected = 1 if truth else 2
peer = 3 - selected
assert events[-1] == ("FINISH", ()) and len(seen("FINISH")) == 1
attempts = [(1, 0)] if mode == 1 else [(1, 1), (2, int(mode == 0))]
assert seen("MALLOC") == [(*trial, 24) for trial in attempts]
assert seen("TRIAL") == attempts
assert seen("ARM") == [(2 if success else 1,) for _, success in attempts]
if mode == 1:
    release = []
    expected_initializers = []
elif mode == 2:
    release = [1]
    expected_initializers = [(1, 59)] if lt else []
elif lt:
    release = [2, 1]
    expected_initializers = [(1, 59), (2, 167)]
else:
    release = [peer, selected]
    expected_initializers = [] if raw else [(selected, 37 if truth else 211)]
assert seen("RELEASE") == [(index,) for index in release]
assert seen("FREE") == [(index,) for index in release]
for ordinal in release:
    assert position("RELEASE", ordinal) < position("FREE", ordinal)
actual_inits = seen("INIT")
assert [(index, datum) for index, datum, _ in actual_inits] == expected_initializers
domains = {index: domain for index, _, domain in actual_inits}
assert len(set(domains.values())) == len(domains)
assert sorted(seen("SLOT")) == sorted((index,) for index in domains)
assert sorted(seen("END")) == sorted((index, domains[index]) for index in domains)
assert sorted(seen("RAW")) == sorted((index,) for index in domains)
assert sorted(seen("FINALIZE")) == sorted((domain,) for domain in domains.values())
assert sorted(seen("DOMAIN")) == sorted((domain,) for domain in domains.values())
for ordinal, domain in domains.items():
    stages = [
        position("SLOT", ordinal), position("INIT", ordinal),
        position("END", ordinal), position("RAW", ordinal),
        position("FINALIZE", domain), position("RELEASE", ordinal),
        position("FREE", ordinal),
    ]
    assert stages == sorted(stages) and len(set(stages)) == len(stages)
    assert all(domain == seen_domain for index, seen_domain, _ in seen("ROOT") if index == ordinal)

if mode == 0:
    if lt:
        assert seen("COPY") == [(1, 1, 2)]
        assert seen("CHANGE") == [(1, 0, 2), (1, 2, 0)]
        packet_stages = ["SEND", "PRODUCER", "LIVE-RETURN", "LIVE-RECEIVE", "HANDOFF", "TERMINAL"]
        indexes = []
        for event in packet_stages:
            assert seen(event) == [(2, domains[2])]
            indexes.append(position(event, 2))
        assert indexes == sorted(indexes)
        assert indexes[-1] < position("END", 2) < position("FREE", 2) < position("END", 1)
        assert len(seen("TERMINAL-EXIT")) == 1
        assert position("FIELD", 1) < position("COPY", 1) < position("END", 1)
    elif not raw:
        assert seen("COPY") == [(selected, 0, 0)]
        assert position("FREE", peer) < position("INIT", selected)
        assert position("INIT", selected) < position("FIELD", selected)
        assert position("FIELD", selected) < position("COPY", selected) < position("END", selected)
    else:
        assert not seen("COPY")
else:
    assert not seen("COPY")
    assert not seen("CHANGE")
    assert not seen("SEND")
    assert not seen("TERMINAL")
    assert not seen("TERMINAL-EXIT")

continuation = None
if mode == 0 and name.startswith("r1-then") and not truth:
    continuation = 83
if mode == 0 and name.startswith("r1-else") and truth:
    continuation = 147
assert seen("CONT") == ([] if continuation is None else [(continuation,)])
if continuation is not None:
    assert position("FREE", peer) < position("CONT", continuation) < position("INIT", selected)
