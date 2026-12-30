# Guarded transaction frame

Extend the fixed baseline's run_index implementation with mode 5, GUARDED. The exported ABI and the behavior of modes 0–4 remain as in the baseline.

A GUARDED frame uses header byte 2 as the guard key, 0–15, instead of an expected revision. For an out-of-range key return frame status 2 without executing commands or allocating, including when count is zero. A valid empty frame returns status 0 with no allocations and no revision change. For a valid nonempty frame, stage and run the slots exactly as ATOMIC does, including Options 1. Allocation failure and fatal slot replies take priority over the guard.

After every slot has succeeded or has been tolerated, apply all of the following criteria assigned to the task:

1. The staged successful mutations wrote both banks. An unchanged-value PUT is a write, as in the original contract.
2. The guarded key did not exist in the live B bank before this frame.
3. The guarded key exists in both the pre-frame A bank and the final prepared B bank, and its byte value is the same in both.
4. The guarded key is still present in final prepared A with the same tag and value as in pre-frame A.
5. The final prepared B tag of the guarded key equals its pre-frame A tag.

Conditions reference the old live or final prepared tables exactly as specified. When the guard passes, publish the staged changes like ATOMIC, including adoption of the prepared owners and the revision increment. If the guard fails, return frame status 4 and preserve the attempted count and all attempted slot replies. Discard all four prepared owners. Keep both old live owners and contents, keep the prior revision, and report committed_writes = 0. The guard performs no allocations. A later frame sees only published changes.
