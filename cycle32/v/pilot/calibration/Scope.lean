def published (old successor : Nat) (first second : Bool) : Nat :=
  if first && second then successor else old

theorem failedFirstPreserves (old successor : Nat) :
    published old successor false true = old := rfl

theorem failedSecondPreserves (old successor : Nat) :
    published old successor true false = old := rfl

theorem successPublishes (old successor : Nat) :
    published old successor true true = successor := rfl

theorem scanBound (n : Nat) : n < n + 1 := Nat.lt_succ_self n
