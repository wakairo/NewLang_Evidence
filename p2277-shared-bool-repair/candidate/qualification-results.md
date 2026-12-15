# #2277 共有 Bool 修復の旧新比較

旧 HEAD `f6c68e6da9ab41116391de5cee1e251c3371a119` と修復版 `1586cb907437986637ff2b163d7678b305733917` を比較しました。

| 測定 | 旧 CHECK 左／右 | 新 CHECK 左／右 | 旧 C17 再検査 左／右 | 新 C17 再検査 左／右 |
| --- | --- | --- | --- | --- |
| shared-bool | 325／325 | 306／306 | 1275／810 | 804／685 |
| independent | 36／36 | 36／36 | 49／49 | 49／49 |

## 局所対照

| 入力 | SHA-256 | 旧新の実測 |
| --- | --- | --- |
| shared-bool | `07c3de08e311fa6df477057fbcf34ec7ce8c7284042141d9dd81cb11bb59fb28` | CHECK / owned / C17 → 252 |
| independent | `eba472f14ab9e7a712414969f6daf4f775cd541bb352e626f988b261d68df6fb` | CHECK / owned / C17 → 252 |
| width-fallback | `3583107f2b359044cc4a84c9edfe26864c5d170fc801e58687330169414f5380` | CHECK 0 / C17 4 / no-clobber |
| room-fallback | `343e03c63a283ea5f4e2812b8d9db4cce72a8fc1495784baec3b50819b1aeca3` | CHECK / owned / C17 → 0 |
| weaker-room | `063717d50297586e40f83dc06424b4ab189467bb99fb5d71373dfeb574bc894b` | CHECK 3 / INTEGER-ARITHMETIC-PRECISION |
| weaker-width | `89b315b29f08703a5d3b3f2fa75feeb516af9626afb4410a6ce0ccb824b3d6f5` | CHECK 3 / INTEGER-ARITHMETIC-PRECISION |
| continuing-assert | `657f8242b01bcc998615eb2119319a480ec005a161cd782bd005c5c926b4032b` | CHECK / owned / C17 → expected assertion stop |

## 既存の固定40入力

| 入力 | SHA-256 | 旧新の実測 |
| --- | --- | --- |
| u8-difference | `7668f5824d84da569f24635a662cb3254be65c08a65d7453e12fcc8f2ed4dedd` | CHECK / owned / C17 → 5 |
| u8-difference-weaker-y | `4b4d92fc4cff453257cdb9b3bb9565c4f2d7698814c84c3a96eb59373c99c905` | CHECK 3 / INTEGER-ARITHMETIC-PRECISION |
| u8-product | `55c4bee52668ed19fdcc7d934da8fc1113fc3c79c41629a64d733e80a40a8ddf` | CHECK / owned / C17 → 126 |
| u8-product-weaker-y | `476bf55cb848042ce5c2b750cdf811e68bd7eab609fe147a076f3b4d6750bd8c` | CHECK / owned / C17 → 110 |
| u8-sum | `23324e0315e00b8402e333c68e46b7406b06038b6cad02a03b9c5ebd3ff32992` | CHECK / owned / C17 → 23 |
| u8-sum-weaker-y | `e8f510497b4b2b5f72e004ffcf27159de332c24008172d83ed1bf1b108c447d7` | CHECK / owned / C17 → 21 |
| shared-facts | `71c082e92f1f1b3b63b4939b0e031decbe670b02e80b2b9185c9aee7d3ce5df7` | CHECK / owned / C17 → 23 |
| u8-product-overflow | `036a81e1997d91124bdad5811ef66f28f16e32107953e1cd6c1092bf2f754c97` | CHECK 3 / INTEGER-ARITHMETIC-PRECISION |
| u8-sum-overflow | `92507c45e38ecdf0f951469a61e84bd88650602639fbdd0ce98966366c844356` | CHECK 3 / INTEGER-ARITHMETIC-PRECISION |
| u16-sum-max | `c8205bd83dd6a6cc6c5dc753ae6e454de341b8fb63695bdc96e2e41f2f34b2ef` | CHECK / owned / C17 → 65535 |
| u16-product | `c6c4eadee2a473c43038bda317cb946c8fe101b705eacc7e224e6c3758a74673` | CHECK / owned / C17 → 65280 |
| usize-difference | `03323bfd397980d6183ba5472473561c2880bb84626f3e51896b2e50fdbd25c6` | CHECK / owned / C17 → 0 |
| usize-product | `980472932c4453191ee711d44b219bb1a6153aa0cc81ab620188345c7fc960fa` | CHECK / owned / C17 → 16384 |
| usize-sum | `c82f749dee168915a20d2c04a38012fe2b62b85eaf9084f220303e4e4c697eba` | CHECK / owned / C17 → 1280 |
| u64-sum-max | `4d094a3e284197333c1cf6402bbdbbc77c0e307b3ae42ba697466543447a7493` | CHECK / owned / C17 → 1 |
| i8-sum-min | `432a64594092ddb3916ec2da28982d586e02e1d665e864c89bb74ad388287429` | CHECK / owned / C17 → -128 |
| i8-difference-underflow | `9c12f8d00c41fff5f00bc522b0a50e8e5cd72e96f134084525472e4def039a6d` | CHECK 3 / INTEGER-ARITHMETIC-PRECISION |
| i16-difference | `515c4be25a28ea989167d1ae668820bc6c5edb5ccbefce30eaeac62a96ee82a4` | CHECK / owned / C17 → 150 |
| i8-mixed-product | `119afcfd76fe86fab075e7e93550ba2d2aceb8b2efc414787389e99a6e3f8032` | CHECK / owned / C17 → -120 |
| i8-product-cross-corner | `5fcdb521236fad4cf5866dd2be6a60ef47c117ed4c14a4e980234252982dbb52` | CHECK 3 / INTEGER-ARITHMETIC-PRECISION |
| i8-negative-product-overflow | `77517738d39f653ba6850697e5a58601757472bc0b805129bb1c1cf5aed56628` | CHECK 3 / INTEGER-ARITHMETIC-PRECISION |
| i64-product-min | `fd9086f37ce6124c4950e065ad349b7361872b5bef5a5e23d51c31a98e89c345` | CHECK / owned / C17 → 1 |
| i64-product-min-negated | `50ed828dc90b3ea46a81c6b588c2f29988469b1e6d457df8be9ad076fd5bbdaf` | CHECK 3 / INTEGER-ARITHMETIC-PRECISION |
| u8-reversed-false-edge | `7ff843cfb5687d88383e37546356d6fc28bf0435a228cf5936276d799bcd6e2d` | CHECK / owned / C17 → 0 |
| u8-reversed-fallback | `52a7cadcbbd9b02746533a194a5b921532a69b08d1836fbe2bb20b74195dbe5e` | CHECK / owned / C17 → 7 |
| u8-real-copy | `befa03ee27fa7ef53a0ed8a3ac4f14857e076290932d444c7a3384e166120109` | CHECK / owned / C17 → 5 |
| u8-different-value | `a4344b5266f32e29c73fb146f1d5cc8841958cfd8b3787b92273dec48a85c208` | CHECK 3 / INTEGER-ARITHMETIC-PRECISION |
| u8-different-type | `41a71b3b264db46449b7d08fb9eecaa78b92b2e9218428c82d8d6099221bedd4` | CHECK 3 / INTEGER-OPERAND-TYPE |
| u8-join-hull | `4edd8eca46fb98a6123574bfba53a398e275ff44baf45685c61b755e825e8077` | CHECK / owned / C17 → 0 |
| u8-join-unproved | `4a851b5adfd3005d1fa5dc1564774aa99725d34df95736231ec904ea9e55f5ca` | CHECK 3 / INTEGER-ARITHMETIC-PRECISION |
| u8-sole-normal | `11d3efb549c441918bae932aff7e9794568f44bc0eb844e9742b8836a56ec572` | CHECK / owned / C17 → 5 |
| u8-return-arm-only | `2d697e7ccd98e0c3a72e3c6d6933d4f9527c76df8676e069a63aa6fdaa47b7ec` | CHECK 3 / INTEGER-ARITHMETIC-PRECISION |
| u8-reached-rhs | `75d4f9205cb534ee3e551053337be4ebe5da923e134de4e7168fcec0e171e287` | CHECK / owned / C17 → 14 |
| u8-reached-rhs-too-weak | `d24aa27f96bef622e3ca3356597b8ad2c10d99910477abc39d0f63750657c776` | CHECK 3 / INTEGER-ARITHMETIC-PRECISION |
| u8-trapped-premise | `44115bf78e57702209923f1c943c4e65306905fe1781baf817b4c0a5d9fe448f` | CHECK / owned / C17 → expected assertion stop |
| u8-excluded-endpoint | `a6a5f94b7f4922f96523b3e041db75af7c6712633437423b31bfa00662351275` | CHECK / owned / C17 → 255 |
| u8-excluded-interior | `11d9bb773056a7356f7a5c4678bae7c8687fa2fe9fbce26902577e9527a74106` | CHECK 3 / INTEGER-ARITHMETIC-PRECISION |
| field-saved-copy | `8ada493c4c722f5c6c89f0782350bdbf522a0d7f9229ce00d073d5227a710c02` | CHECK / owned / C17 → 5 |
| field-expired | `32195a8dab1803d191d76916635c40ddbabbc5a77901eb613aac434904f6eada` | CHECK 3 / INTEGER-ARITHMETIC-PRECISION |
| field-reproved | `dd3a04f5ed2f2b28b8aaedb062fb5f0c13902baf0d4827467618b5208bee89dd` | CHECK / owned / C17 → 5 |
