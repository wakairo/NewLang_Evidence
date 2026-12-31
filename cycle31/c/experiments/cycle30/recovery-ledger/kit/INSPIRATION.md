# Sources of the bug structures

- Pebble had a direction-switch correctness defect when the cursor had exhausted an iterator. The new task uses an array of interval cells, a four-state cursor and generational binding to independent snapshots. [Pebble #985](https://github.com/cockroachdb/pebble/pull/985)
- Pebble documented a production compaction iterator defect at the combination of merges resolving to absence, consumed state and snapshot stripes. The new task has ordered byte arithmetic with zero-as-absence, persistent prefix retirement and author-created invariants spanning both. [Pebble #6169](https://github.com/cockroachdb/pebble/pull/6169)
- Raft Engine documented a production bug in which previously retired entries reappeared after reopening. The new task separates retirement planning, a final pin check, a persistent logical floor and simulated byte-level publication. [Raft Engine #418](https://github.com/tikv/raft-engine/issues/418)

The specifications, source scaffolds, model, harness, input sequences and scoring families for this task were written for this experiment. The prompt is self-contained and excludes these links and the project-specific discussion. The references establish the origin of the failure patterns. They do not provide an implementation or input vectors for this ledger.
