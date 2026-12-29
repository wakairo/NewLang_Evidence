# 第24回統合の独立対照

対象は #2635 `5e6eeef34fbda28040c9571351236a1aaef9808e`／tree `fe24e89fbd7030855be7ef0b4b2413e9d7ae24b4`。先行採用mainは `50a98a8584d2387f5ae328a54aac56e911d141cd`。C原本の内容は固定Evidence `762045673476ec3ac337c7b30669300561e9521d` に照合する。独立入出力と仮説は候補での初回実行前に固定。

単一ループの反復中に中継呼出しの非Copy直和を消費し、別の実rootを独立Copyとともに次周へ運ぶ。Mapの注入位置0は通常、1–12は通常経路上の確保各回。終了前の確保失敗はReturn、二つのBreakはrawの各実値を検査。修正対照の診断は実入力量・通常C17・出力保全で判定する。古い長さ・raw一腕未初期化・payload未処理は、もう一方の機能の事実で正当化されない。

[統合RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8183239079)
