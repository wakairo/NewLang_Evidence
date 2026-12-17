## R 最初の意味ある結果 — #2305 修復 HEAD

固定 HEAD `9d48de463a7220e63347696bc581576e067d7063` の LLVM 無効 Release で FIRST の01 `01-div-order-copy.nl` を、契約オプションなしの通常 CHECK で初回実行しました。2026-12-17T06:32:11.010032+00:00 に終了値 **3**、stdout **0 bytes**、stderr **137 bytes** でした。既定 check での静的受理予測との差です。

```text
command	timeout --kill-after=2s 30s compiler-build/newlangc --check first/01-div-order-copy.nl
status	3
stdout	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
stderr	137	917addcf14f2f1192023471a081fba9a4aab263146673be9b5d1e341cf447155
```

```text
first/01-div-order-copy.nl:21:30-21:34: error(unsupported)[LOCAL-LOAN-PROFILE]: requires a supported current lexical root or fixed field
```

この時点で残りのモード、発行、strict C17、native は未実行です。 [ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7797408023)
