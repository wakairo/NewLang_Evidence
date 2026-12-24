# span の引数の試作（途中、2026-12-24。第10回の準備）

第9回には入れない。基点は PR #2500 の `6ecb120c`。`git apply span.patch` で当てる。

- **動く**: `span<mode,T>` の引数。`examples/` の two、weak、relay、er、ew は実行まで通り、alias、alias2、effect、out、ret、field、nested、optel、loan は拒否される。
- **重なりの対**: `spanarg-guard.py` は Track F の `f2495/spanarg.py` に `GUARD=1`（本体の先頭で長さを確かめる）を足したもの。`FORM=new GUARD=1 COMPILER=… python3 spanarg-guard.py`。同じ場所の `lib.py` が要る。壊した例の受理は0。正しい例のうち5つ（elem-ref、elem-write、whole-array、field-ref、nested-row）は通らない。`FORM=now` でも同じ5つが通らない。`FORM=now` は試作のcompilerで流した結果で、元のcompilerとの比較はしていない。
- **途中**: `Option<span<mode,T>>`。型、`None`／`Some`、`match`、C17の出力まで書いた。`op`（`None` の呼出しの後の P8-EXIT-DEPENDENCY）と `none`（`Some` の腕の SPAN-ELEMENT-BOUNDS）はまだ拒否される。
- **条件2の読み方が未決**: `ref` の引数と span の重なりは、本体1回の検査でなく、実際の値での呼出しごとの検査で見る。Cの条件の文は本体の中でも求めている。
- **まだ無い**: 仕様の文、CTest、ASan、前後比較、乱数、速さの測定。
