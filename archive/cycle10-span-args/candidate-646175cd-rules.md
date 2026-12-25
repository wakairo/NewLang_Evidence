| place | allowed twin | must be refused |
| --- | --- | --- |
| 結果型がspan | accepted | error(semantic)[SPAN-TYPE-POSITION] |
| 結果型がOption<span> | accepted | error(semantic)[SPAN-TYPE-POSITION] |
| structのfield | accepted | error(semantic)[SPAN-TYPE-POSITION] |
| sumの中身 | accepted | error(semantic)[SPAN-TYPE-POSITION] |
| 配列の要素がspan | accepted | error(semantic)[SPAN-TYPE-POSITION] |
| spanの束縛を貸す | accepted | error(unsupported)[LOCAL-LOAN-PROFILE] |
| spanの束縛を書込みで貸す | accepted | error(unsupported)[LOCAL-LOAN-PROFILE] |
| Option<span>の束縛を貸す | accepted | error(unsupported)[LOCAL-LOAN-PROFILE] |
| 再帰 | accepted | error(precision)[P11-RECURSIVE-ANALYSIS-PRECISION] |
| 要素がOption | accepted | error(semantic)[SPAN-PARAMETER-ELEMENT] |
| 要素がptr | accepted | error(semantic)[SPAN-PARAMETER-ELEMENT] |
| 要素の積の中にOption<ptr> | accepted | error(semantic)[SPAN-PARAMETER-ELEMENT] |
| Optionの中の配列から借りた範囲 | accepted | error(unsupported)[OPTION-TYPE-PROFILE] |
| readの範囲をwriteの引数へ渡す | accepted | error(semantic)[P3-TYPE-MISMATCH] |
