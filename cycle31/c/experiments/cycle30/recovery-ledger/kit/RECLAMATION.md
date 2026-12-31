# Stage 2, crash prefixes and incremental receipt retirement

All stage 1 operations remain. The host now exercises real prefixes of the proposed byte-write plan. A power cut after any prefix (including 0 and the entire plan) drops the reply and zeroes RAM. If the selector write did not persist, the next call must see the entire old durable state, even after another mutation and crash. If the selector did persist, the next call must see the entire new durable state. The host observes write addresses, order and limits. The active image is immutable in every plan until the selector changes. Proof of recovery must cover successive failed attempts to publish into a partially written inactive image.

All fields retain their stage 1 meanings. Add:

| Opcode | Operation and supplied fields |
| --- | --- |
| 16 | START_RETIRE(tag). Require floor < tag ≤ highest committed ID, otherwise BAD. BUSY if a job exists (after validating tag). Persist a job with cut = tag, done = 0 and target = number of current receipts with ID ≤ cut. Capture this prefix length once. |
| 17 | STEP_RETIRE. Require a job or return MISSING. Advance done by exactly one if done < target, durably. If done already equals target return OK with zero writes. Neither change makes any receipt disappear. |
| 18 | FINISH_RETIRE. Require a job or return MISSING. BUSY if done < target. Recheck durable snapshot pins and return CONFLICT if an open snapshot captured a nonzero highest commit ID ≤ cut. Otherwise atomically remove the captured receipt prefix, set floor to cut, clear the job and make room for new receipts. |
| 19 | CANCEL_RETIRE. Require a job or return MISSING. Durably clear it without changing receipts or floor. |
| 20 | JOB. MISSING if no job. Otherwise return count = done, tag = cut and aux = target. |

All successful mutating job operations preserve live cells and revision, snapshot contents, transaction and cursor state. Jobs and their counters survive restart. New commits may append during a job if there is space. They always survive FINISH because their IDs are greater than cut. OPEN during a job may create a pin that did not exist when the job began. DROP may unblock the finish. A cut in an ID gap still advances the retirement floor. After retirement a retry with tag at or below floor returns GONE, even if that ID was never committed. It cannot apply its operations or resurrect a receipt. FINISH must reclaim the captured receipt capacity used by later COMMIT. For opcodes outside stages 1 and 2 return BAD.
