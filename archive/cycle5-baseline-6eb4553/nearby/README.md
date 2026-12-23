段階Aの外で止まる形（main 6eb4553 とPR #2451 で同じ）。`take` の二結果の受取りは `P8-BODY-PROFILE`、同じ処理を `destroy` で書けばnative。自己参照型の、リンク以外のfieldは `u8` だけが通り、`u16`、`usize`、`bool` は `AVS-DECL-PROFILE`。
