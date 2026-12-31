# Paired authoring at a common API budget

The experiment measures how much of the same storage contract can be verified at a comparable charge. Ledger ownership, toolchain, task phases, review burden, API model (gpt-6.1-terra medium), output cap, grading and phase controls apply to both languages. The starter files use the same ABI and have only the outer size check and low-level byte operations. The authors receive no reference implementation or OSS reproduction. The host contract is synthetic and the problem can be run entirely offline apart from the paid author requests.

## Scheduled repairs

- Attempts 1–2 implement and revise the base interval ledger.
- Attempts 3–4 apply and revise the crash-prefix and incremental retirement change.
- Attempts 5–6 apply and revise the optimistic conflict and restore change.
- Attempts 7 onward may repair or harden any final-stage property. A green public result is never a stop condition. The author gets the previous public result and can revisit behavior and supply source invariants.
- Whenever there is enough wallet balance and neither arm is interrupted, both reach these planned change and repair rounds. Up to attempt 6 the smaller attempt number goes first, then the lower settled charge; afterward the next slot goes to the cheaper eligible arm. Send one request at a time. Between requests run the keyless public assessor. Each response and the candidate materialized from it are bound to separately recorded hashes. Collect diagnostics or up to three public witnesses. A malformed edit counts and can be repaired. A settled transport failure stops that arm. A response with unknown usage keeps its reservation and blocks an automatic advance.

## Cost and stopping

The limit is $1.125 per language ($2.25 total), within the existing $18 wallet and its UTC offset–aware December 31, 2026 JST deadline. The existing conservative token reservation is used under the wallet lock, with one token per encoded byte plus framing. The per-call maximum is 16,384 output tokens. It is reduced as needed to fit the remaining funds; do not send if even a 4,096-token repair cannot be reserved or the request is oversized. There are at most 32 attempts per language. Report the actual stop condition and unused funds. Do not invent additional calls to spend the remaining cents if a valid repair cannot be reserved. The protocol enforces the project's deadline and requires the owner's existing API permission and key.

When both arms stop, freeze their histories. The primary budget is the smaller cumulative settled charge. In each arm choose the latest applied final-stage candidate at or below that charge. Report the two precise charges used for those candidates and the primary common ceiling. An arm that has no eligible final-stage candidate is recorded as unavailable for that comparison. Record first-pass and final-stage public results by spend; these are secondary metrics. The last attempted candidate, when different from the matched-budget candidate, is labeled separately and excluded from the primary score.

## Final scoring

The primary comparison is certified groups out of 21. Read [the rubric](ASSURANCE.md) before scoring. After paid repairs stop and matched-budget source hashes are fixed, run the same sealed suite once on those candidates, in both native configurations. Use independent candidate-specific review with identical obligations. Do not release hidden inputs, per-case hidden diagnostics or a review of the other arm to either author. Keep public observations, sealed observations, proof status, charges and time distinct.

The construction deliberately combines ordered transactions, snapshot retention, cursor boundary states, partial disk publication, durable idempotency, bounded retirement, and optimistic conflicts across ABA. Focused negative controls measure whether the evaluator distinguishes these interactions. A full-score tie is a ceiling observation and should be reported as such. Do not change the sealed set or tie-breaking after seeing author output.
