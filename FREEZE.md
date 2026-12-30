# 第26回 Track F 確保の成否と返る実所有者

固定候補と直前親は identity.txt、範囲は C RELEASE 8207865321。初回実行前の原本と期待はこのコミットに保存する。独立対照は2バイトの実Chipを返すfactory、元ownerを消費するterminal、事前に別の1バイト領域が生存する場合を含む。通常・各失敗時のallocatorログと、成功値・空tag・第三tag・外側の実値を照合する。タグの宣言順と腕順も変える。順次2回は最初の結果を終了後に次を呼ぶ。二つの未確定ownerを同時に保持する形は別対照。

公開原本は Evidence 670e20b610de4e2890e234fa75a28b5d4037e07c の advisor-probes/compiler-569d7452/owner-sums。09、10、11、13 はGit blobを照合した。ランナーは前回独立Fの固定版 ee727001a713e4dec2f22e32a4512453c9fc1fae から復元。
