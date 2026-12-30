# 第30回の公開台帳（先行HEAD）

固定基点 e165edcdaee105632f821ff88d74baec78dddc5b、先行候補 d7eeb9d9ff01217fe4b3480f509dae5658b54f35。通常CHECK、名前付きC17、厳格C17/nativeを別々に記録した。拒否では元の生成先への書換えと未作成先への生成がないことを確認。既存の公開9本と、助言役の単一所有者・Copy直和・入れ子の退出対照を照合した。この台帳の分母は公開例。

先行候補で新たに受理または生成できたのは o1/o3/a05/a06/i1/i2/i5 の7本。7本とも厳格C17/nativeで終了0。a07は所有者終端の形制限を越えた後、通常の整数算術精度の拒否。x01/x03/x04/x06は先行候補でも意図した責務違反で拒否した。 [先行PR](https://github.com/wakairo/NewLang_Compiler/pull/2651) · [一覧](first-head.tsv)

選ぶ元を左右で異なる値にしたh09の二本と、h07の非所有Rejectedタグを実行する一本も採用版の確認に使う。
別固定 a138e84e370ce24eceada0b029e7325b43e520b4（Release実体 1359020f4a18dd55525cddf14347d8c4a88d43e5dd5c2902b759da5c16f80cfc）では、通常合流のA2/B4正例はCHECK・名前付きC17・strict nativeを通過し、8負対照は両入口でSPAN-ELEMENT-BOUNDS、拒否に伴う出力を保全した。 [配列長修復固定版](heap-head.tsv)
公開 h07/m3/m4/h09/A2/B4 と a10 は先行HEADの台帳では修復待ち。A2で短い側を明示的に選ぶ、B4で反対側を選ぶ、無関係な真の条件を使う、実結果のBoolを別参照から上書きする、同じ真の値に長さ4と8の両方が対応する、同名の新しい所有者に置き替える、別の戻り値のBoolを使う、長さ4のsubspanを使う、の8点を負対照に追加した。基点と先行候補とも通常両入口で SPAN-ELEMENT-BOUNDS。採用候補でもこの8本を照合する。 [基点の一覧](baseline.tsv) · [Mの規範裁定](https://github.com/wakairo/NewLang_Evidence/blob/13f0ee7e8566309fd1ee07a9ee706bdf70b1aef3/cycle30_m/VERDICT.md)

## 統合候補の再実行

固定HEAD 3d4d65f584ccf6b8ac544f544421ad39faf4fd3b、tree 0f08e1c4a8bc2ce56892aa6b72dbb6820a3b33f2、固定Release SHA-256 0352aeb3d522406a3111f5b647adafd693579c4d19253aaa25d4d4c98cb5605b。38公開ソースで普通の両入口の結果が一致し、CHECK/C17/native 25本が0/0/0。残る6本、a10、単一所有者の終端・Copy直和、入れ子の3退出、およびh07の追加Rejectedタグとh09の左右別値を確認した。配列長8負対照を両入口ともSPAN-ELEMENT-BOUNDSで拒否し、以前の12対照の判定を維持。公開台帳の測定は採用候補の同一HEADでの独立F/Rと自然CIに加える。 [統合候補の一覧](final-head.tsv) · [固定RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8219770307)
