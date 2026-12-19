# Track P #2338 Array/span evaluation order

The exact public Draft #2342 HEAD, parent, tree, synthetic and natural CI are
in raw/. The stop and earlier comparison Draft were preserved independently.

- Protected main and the peeled Minus 0.7 tag pin are
  06551992b3b22aa69e22d0e0a208da1550b597a3. The public Draft base is
  9d28e501bbbb1632b3ef1f5dccd3c02b69cb5e67, the pinned HEAD of Draft #2341.
- The stopped private candidate is 8be66fd67ae9684146a5a3109cf23c4f40c6d3ab.
  The private repair and public Array commit have the same qualified tree.
  The initial source and its full emitted C are also retained in the P work
  area with the original bundle and the first raw logs. Replay status and
  digests for that private fixture are included here.
- The earlier [restored archive](https://github.com/wakairo/NewLang_Evidence/tree/f703cf5d7d971408ee27d0f3c31cdb30c6e16425/p2338-order-array)
  retains the original FIRST, the comparison proof and the Array STOP receipts.
- raw/public-array.diff and raw/repair-only.diff preserve the full-index
  differences. The actual order regression, positive and negative native
  controls, preservation on failures, and qualification on the final tree
  are in raw/. The normal CTest inventory records the first missing-observer
  attempt separately from the completed normal run.

Run `python3 -B verify-evidence.py check .` from this directory to verify
all restored members.
