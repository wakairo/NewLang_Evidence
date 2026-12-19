# 案A · #2351 固定差分レビュー

対象は公開 f91e3859 と production 差分 SHA-256
`28653ee54d874d0fa853e30b2570cf0e1b0926e888fb99b3d01734421cabe090`。
候補 compiler SHA-256
`de4b7b36087280c90712ec76d4b17fed77e717bdd39223232e217d2fc1980f2c`。
独立 R の原本、oracle、raw は参照していない。本文の PROFILE は案A自作入力の実測。

## ケースの判別

- `plain-local-array.nl` は実際に呼ばれる引数なし u8 helper で局所の `Array<u8,1>` を束縛するだけ。a8ea3f70、f91e3859、候補は CHECK/C17 3/3 と `P3-INTERNAL`。未呼出し、main 内、usize/unit/Array 戻り値、u8 仮引数 identity、外からの Array 仮引数はいずれも 0/0。実呼出しの旧 Copy body capture（semantic_check.c 7131、6199）に対し、`nominal` が固定 Array を受け、`nl_copy_trio` が二つの u8 子だけを要求する（copy_body.c 235、252、525）。Array 2-u8 は通り、1・3-u8、2-usize、2-Option、1-field product は P3。固定 Array の child match を含む対応例も局所構築だけ P3、値渡し formal は候補 0/0、native 57。
- `postloan-match-in-loop.nl` は単一の Array read loan 中に実 child の通常 match で Option を得る。loan 完了後の同じ ordinary scalar 反復の通常 match は f91 CHECK/C17 3/3、呼出し位置の `RESULT-MATCH-PROFILE`。中間の second match をなくしてスカラーを渡す対照は f91 で 0/0。実 child Copy を直接 loan 結果にする `read-result-then-match-in-loop.nl` は同じ f91 の PROFILE、同じ実 child と match を反復外に置く対照は f91 0/0。候補はいずれも 0/0、strict GCC/Clang O0/O2 と Clang ASan/LSan/UBSan の生成物実行が通る。成功の実 read 0→1、実値 73、短入力の read ゼロ、実値 211 を生成 C 計装で両修復対照の strict GCC/Clang O0/O2 で確認。
- `loop-detached-ordinary-formal.nl` は名義 Packet を通常三引数の helper に渡し、usize/u8 carry と通常 IF/Copy の後で実値を照合する。旧 3/3 PROFILE → 候補 0/0、実値 73/211、strict GCC/Clang O0/O2 と Clang ASan/LSan/UBSan の生成物実行。同じ実 caller を外した定義対照は f91 が内部の match span で拒否し、候補は 0/0。候補の到達は Array の構文だけへの当て直しを要求しない。
- 別添字による無根拠 read は候補 `SPAN-ELEMENT-BOUNDS`。write mode と一つの loan 内の入れ子 loop は引き続き entry PROFILE。直接 Return/Break/Continue arm は `requires normal arms` の PROFILE。既存 borrowed-payload は旧新とも 0/0 と strict Clang O0/O2 native。scalar loan 中の detached match は PROFILE、scope 逃避は `P8-EXIT-DEPENDENCY`。負例 10 件の stdout 0 と既存 bytes/inode/mtime/mode、欠落出力の不在を確認。
- 追加参考。二つの通常 match で選んだ u8 を usize に広げた後 `Option<usize>` を運ぶ独立隣接形は f91/候補とも CHECK 0、C17 4。今回の差分では C17 責務は不変。入れ子 loop と腕の制御出口も原 g9e の公開診断だけでは排除できない別の既存境界。凍結 g9e の成否は独立リプレイに委ねる。

## コード所見

CHECK は lexical loan の適格性と真の通常 loop header を別々に維持し、両方のケースで loose な真正 Copy sum を要求する。腕は同じ normal frame に閉じ、別の Continue/Break/Return を足せない。C17 は CHECK の arm 親/id/index と実 package を再照合し、同じ lexical loan frame の時か両方が NULL の時だけ通常 loop frame を渡す。loop 中に別の明示 loan を開いた場合は CHECK が enclosing loop を一時切り離すので、C17 もそこに outer loop の腕資格を渡さない。borrowed match は元の read provenance と payload 単位の検査を使う。別の直接関数では CHECK/C17 共に新しい lexical frame を起こし、全実呼出しの形式位置・型・由来を確認する。

新しい権限、安全性、公開判断を止める所見は見つからなかった。ローカル Array の P3 と g9e の再測定は独立に残る。

固定入力は `current.sha256`。各判別の標準出力・診断と GCC 実測は `old-boundaries.txt`、`main-complete.txt`、`candidate-exact.txt`。Clang 実測は `candidate-clang-native.txt`。出力保全は `baseline-no-clobber.jsonl`、`candidate-no-clobber.jsonl`。破棄しない初回入力 `two-slots.nl` は Break の括弧で parse 停止したため、型差の根拠は `two-mixed-scalar-slots.nl`。
