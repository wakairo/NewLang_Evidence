# Holdingと既知variantのループ運搬の組合せ

元の `tests/p2557/holding/exact-native.nl` の2回成功の枝を使う。2回目の実backing・ptr・Domainを含んだ保管先を、同じ実値として一度Continueで運び、Breakで全体を受け取ってから終了する。元の分岐テストは維持し、第二の所有者の値が23のまま、確保失敗時はここを通らない。

予測はCHECK/C17受理、nativeの正常と第1/第2の確保失敗で元の確保・解放列と一致。Continueで `Empty` を渡し元の `holding` を残す対照は拒否し、既存の名前付き出力を変更しない。
