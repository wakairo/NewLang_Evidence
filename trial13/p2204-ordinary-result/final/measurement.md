# Trial 13 ordinary Result and explicit Err Return

The first binaries and source oracles were fixed on the unmodified, protected
4b45eaff1ed4c0cb9e8a62074af75e7e5c6322d0. The complete pair of producer,
adapter and caller examples first failed at the Result constructor's type
application in SOURCE (P5-EXPECTED-ITEM-END). A signature-only contrast gave
P2-SYNTAX-UNSUPPORTED; the independent scalar call compiled normally. P9's
seven host-prepared tests passed, a distinct path. The positive and negative
first raw files retain the original CHECK, stdout C17 and named output
runs. A phase that was not reached was not counted as tested.

The first implementation, 9895eeb, parsed the historical P6 unsupported
constructor Result<u32,Error>::Ok(x). rework/p6-parser-FIRST.stderr retains
the old unit test's exact expectation and the unexpected parse result. Its
first full test run was interrupted after the issue was reproduced
separately. The following commit retains the existing P6 parser boundary
for unselected constructor types, with the existing test and other
historical material intact. The complete qualification is for e45bef9.

The candidate extends the existing predefined sum grammar and interns the
ordinary Result by its ordered payload types. A package of unknown variant
carries neither a guessed tag nor a payload or occurrence. Both variant
guards check their own payload binding under the existing MATCH rules.
Only the real normal edge produces the continuation value. Explicit Return
keeps its actual target and its actual variant/payload in the existing exit
set; the checked caller result belongs to the ordinary direct invocation.
The retained world uses the existing CHECK custody tree.

The ordinary Copy C17 planner checks the source-issued constructor operand,
by-value match arms, bindings, and normal/Return results. Runtime examines
one tag on the evaluated scrutinee and reads that arm's payload. A
non-terminating branch hands its scalar result to the continuation. The
Err arm returns its own constructed error to the caller. Borrowed matches,
non-Copy payloads, layout/FFI commitments and new authority are outside the
qualified profile. The C carrier is private to its generated translation
unit. Existing field, Option/MATCH, H and Trial 12 controls are separate.

tests/p2204/probe.c inspects the ordinary source-issued main BODY, actual
arguments and producer forks, adapter MATCH and target-qualified Return,
and the caller's result binding and consumers. Each native case compiles and
runs the intact ordinary CLI output. An additional test-only copy inserts
observers whose binding and function IDs come from that same owned graph.
It measures actual main's received tag/payload, the consumer selected on
that tag, and how many times the success function is executed. No observer
API is added to production C. Narrow and mixed-width primary cases, equal
Ok/Err payloads, reversed arm order, and independent Copy/renamed bindings
are part of the integrated test. The additional ordered type pairs were
measured separately with Clang O2, together with a direct call as the
adapter's match scrutinee. Both kinds of adjunct use the final compiler.

Five registered negative cases record exact first diagnostics, rollback of
source unit registration, zero ordinary stdout C, non-creation of an absent
named destination and preservation of an existing named destination.
The driver exhausts reached allocation failures for one Ok and one Err
input and checks output rollback and retry in normal, ASan/LSan and UBSan.
