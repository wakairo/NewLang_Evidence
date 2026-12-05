Same-target original, exact ca746cda3b203de573dfd945e6d57eb39068e408.
Case 04 original C SHA-256 727b9b31fd3d7a7313688f01be363c77b02b99c0dd46e0e22b931661d53de379.

The emitted body nl_fn_13 maps to observe_east by the local 53, the
relay/producer inputs, the two-argument selection, its discarded call and
the retained tail. Its first actual is materialized in lines 63–65, before
the second begins in lines 66–70. At line 71 the two completed values are
supplied respectively to the first and second parameters of nl_fn_11;
lines 35–43 return its second formal. The seed copy remains used at line 75.

The emitted body nl_fn_14 maps to observe_west. It completes the first
actual at lines 83–85, then the second at lines 86–88, and invokes nl_fn_10
with their corresponding positions at line 89. Lines 45–53 return its
first formal. In nl_fn_18, lines 97–99 intentionally route formal 2 first
and formal 1 second to nl_fn_11, then lines 102–104 route both in source
order to the discarded call. The tail returns the earlier saved result.
The unit entry body completes the first observer at lines 111–113 before
the second at 114–116, then passes both actuals at lines 117–119.

Each of those actual computations is a separate C full expression. This
records the C17 lowering order for these original bytes. The executable
value probes below are independent predeclared scalar observations. Pure
values permit an optimizing host implementation to elide computations;
there is no runtime side-effect/ordering trace in this test.
