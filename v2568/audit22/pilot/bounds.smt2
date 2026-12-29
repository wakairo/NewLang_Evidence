(set-logic QF_BV)
(declare-const length_at_call (_ BitVec 64))
(declare-const length_at_access (_ BitVec 64))
(declare-const upper (_ BitVec 64))
(declare-const index (_ BitVec 64))
(assert (bvugt length_at_call (_ bv0 64)))
(assert (bvule index upper))
(assert (not (bvult index length_at_access)))

; Both implementations on the nonempty access path.
(push)
(assert (= upper (bvsub length_at_call (_ bv1 64))))
(assert (= length_at_access length_at_call))
(check-sat)
(pop)

; The return contract no longer limits the index.
(push)
(assert (= upper length_at_call))
(assert (= length_at_access length_at_call))
(check-sat)
(pop)

; The record of what the call can modify is missing.
(push)
(assert (= upper (bvsub length_at_call (_ bv1 64))))
(check-sat)
(pop)
