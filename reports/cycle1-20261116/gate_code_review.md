# Cycle 1 検査コード独立レビュー（2026-11-16）

対象は `scripts/cycle1-20261116/prepare.py`、`verify.py`、`oracle.py` のみ。問題文の内容監査、正答の意味上の一意性、学年適合、Claude監査は行っていない。共有検査コード・原稿データは変更していない。本報告はルートによる修正が始まる前のコードを対象にした再現結果であり、以下の修正指摘を修正後の合格として扱わない。

初回判定は **修正必要**。既定の一時出力、300問の生成再現、空セル/欠如/nullの往復、数値solverの作者formula非依存は確認できた。一方、検査に通ってはいけない入力が通る経路を確認した。

**最新の再確認結果:** ルートの追加修正後、今回指摘した全負例が拒否されることを確認した（末尾参照）。最終blind統合正本に対する全体機械ゲートと300問の内容監査は本報告では未確認。

| 確認項目 | 結果・範囲 |
|---|---|
| 既定出力と追跡ファイル | `prepare.py`、`verify.py --data-dir <一時生成先>`、`oracle.py <questions.json>` の既定レポート先はそれぞれ新しい `/tmp/manabi-cycle1-*`。`git diff --stat` は空。追跡ファイルの変更なし。`-B` で実行。 |
| 300問再現 | `prepare.py` を2回実行。各300問・60family・140抽出。全20生成ファイルのSHA-256が一致。未付与のblind結果は生成できないので、完全な最終正本の再現合格は未判定。 |
| JSON/CSVの空値契約 | 欠如、`null`、`""`、0、false を持つ5行を往復し区別できた。ただし真偽値/数値の混同と重複ヘッダー見落としがあり、全フィールド一致の一般保証は不可。 |
| 作成差分 | 300問×24フィールド=7,200行を生成。ID/field集合、重複行、`before`欠如表現、`after`と現行値を照合する。比較元コミットにCycle1ディレクトリがないことも確認。ただし型混同により誤った`before`が通る。 |
| 数値oracle独立性 | 全120数値問で`solve()`結果を記録後、`formula`、`oracle.expected`、登録正答、正答位置、全選択肢を壊しても`solve()`結果は不変。作者formulaを評価/importする経路なし。120正答と240誤概念値が一致、既存8テスト群も成功。意味・条件・日本語は未監査。 |
| 周期1〜5 | 長さ1〜5のブロックを3連続させた負例すべてを`periods()`が検出。subject順とpack順を検査し、存在時はfailにする。閾値は「3連続」であり、2反復や推測不能性の保証はしていない。 |
| 近似重複 | 3-gram候補と数値マスク構造を出力。今回の再生成では166近似ペア、うち153が同familyの申告数値ドリル。意味重複ゼロや候補の文脈確認済みとはしていない。旧教材との照合は正規化完全一致だけ。 |
| 解説からの答え漏れ | 他問の答え文字列/数値の字面衝突を候補として出力し、内容合格とは区別。今回28候補。短い語や言い換え等を含む漏洩全体の否定は不可。旧定義検査には入力ディレクトリ依存の欠落あり（下記）。 |
| 解説の欠落 | 空文字の解説を拒否せずPASSにできた（下記）。 |

修正指摘と最小修正案:

1. **JSON/CSVと変更表の比較がJSON型の違いを見落とす。** 修正前`verify.py`の`csv_values == questions`、`change_csv == changes`、`c["before"] != MISSING`、`after`比較はPythonの`==`。Pythonでは`True == 1`なので、CSVだけの入れ子`matches_registered: true`を1に変えても`full_field_equal: true`、machine gate PASS/exit 0となった。また`changes[0].before`を`{"$field_absent":1}`にしてもPASS。最小修正は厳密なJSON比較関数を作り、3種の全フィールド比較とbefore/after比較に同じものを用いること。例えば`json.dumps(..., sort_keys=True, allow_nan=False)`同士の比較なら少なくともbool/numberを区別する。欠如/null/空文字の区別は保持する。

2. **CSV重複ヘッダーの先行セルが黙って捨てられる。** `read_csv()`が`csv.DictReader`の重複フィールド名を検証しない。`questions.csv`の先頭に重複`id`列を追加し、その全300セルを`"discarded-wrong-id"`にしても、後の本来の`id`列で上書きされて読込結果は元JSONと同一になった（列数25、読込JSONセル数は元の7,200のまま）。strict JSON比較だけでは直らない。最小修正はヘッダー非空・重複なしと各行の列数一致を読込前に検証し、違反時にfailにすること。

3. **実体のないblind solveを確認済みに数える。** 修正前`verify.py`は`blind_record`キーの有無、外側の`solved_answer`、`matches_registered`だけを確認する。全300問を`a={"solved_answer": correct_answer, "matches_registered":true, "blind_record":{}}`にした検査専用fixtureは、JSON/CSV/changesをそろえるとmachine gate PASS/exit 0。`hidden_answer_solved`も300と数えられる。これは実際のblind解答ではない。最小修正はrecordをobjectかつ非空とし、recordの`id`、`chosen_answer`、理由の実体を必須にして、IDと登録/外側解答を突合すること。`other_correct_options`/`missing_conditions`等の未解決指摘もfailにする。実際に答えを隠して解いたという来歴まではコードの整合性検査だけでは証明できない。

4. **空の解説を構造上の欠落として拒否しない。** 1問の`explanation`だけを`""`にし、CSVとchangesをそろえたfixtureがmachine gate PASS/exit 0。`self_audit`の存在は解説本文の存在を保証しない。最小修正は`explanation`のstring型と`strip()`後非空をrequireすること。解説の正しさや十分さは別の内容監査に残す。

5. **一時再生成物の検査では旧定義検査が黙って欠落する。** `verify.py`が制作途中の変更を`args.data_dir.parent.glob("author_changes_*.json")`から読むため、既定`prepare.py`出力を`--data-dir /tmp/manabi-cycle1-prepare-...`で検査すると`/tmp`を探し、実際の`data/cycle1-20261116/author_changes_*.json`を読まない。`author_intermediate_edits:0`、`old_definition_candidates:0`となり、未実施を候補ゼロと紛らわしく表示する。最小修正は`--author-changes-dir`を設けるか生成manifestに原稿ディレクトリを残してそこから読むこと。想定ログがない場合は明示的な`SKIPPED`/未確認表示とし、確認済み扱いしない。

実測の再生成先は`/tmp/manabi-cycle1-prepare-019xkoen`と`/tmp/manabi-cycle1-prepare-dycwf2s5`。両者のquestions SHA-256は`98d97650282fab16e1492ba11cdfb6e9cda6363723441ac7ec3e178b21bc5018`。blind結果なしの通常生成を検査すると、300件の`Missing hidden-answer solve`でFAILになった。これは未確認を拒否する正常な動作であり、今回の原稿の内容不合格を意味しない。

負例プローブは`/tmp/cycle1_gate_review_probes.py`、結果は`/tmp/cycle1-gate-review-probes-8jldhmx5/probe_summary.json`に保存。すべて一時コピーだけを変更した。blindの空recordは検査経路の負例として意図的に作ったもので、実際の自己点検・内容監査の記録には使っていない。重複ヘッダーの再現CSVは`/tmp/cycle1-csv-duplicate-header-w0bodjfk/questions.csv`。

最終データのblind結果統合版はレビュー時点で制作中。ルートが上記修正を適用した後の再検査、最終questions/changes/CSV一式の一致、完成した5教科blind入力を含む再現は本報告のPASS範囲に含めない。

## 修正後コードの再確認（最終blind統合前）

ルートから5件の修正反映の連絡後、`verify.py` SHA-256 `418df22e668c26bcc914533f188cbc78227c2f6e8216864cc5b4343bdaea26c3`を再確認した。最終問題内容ではなく、前回の一時300問コピーに検査用の合成blind記録を付けたcontrol fixtureを使用。controlのPASSは実際のblind解答や内容監査の実施を意味しない。

| 負例 | 再確認結果 |
|---|---|
| questions CSVの入れ子trueだけを1に変更 | FAIL、JSON/CSV型不一致 |
| before欠如sentinelのtrueを1に変更 | FAIL、before/after不一致 |
| CSV重複ヘッダー、空ヘッダー | 両方ValueErrorで拒否 |
| CSV列不足、列過剰 | 両方ValueErrorで拒否 |
| 空blind_record | FAIL |
| 不一致input_sha256 | FAIL |
| 空解説 | FAIL |
| author changesログが0件 | FAIL |
| rationaleが空白だけ / 数値1 | **両方PASS：残存修正必要** |
| matches_registeredが数値1 | **PASS：残存修正必要** |
| author_changes_english.jsonをauthor_changes_extra.jsonに改名した5件セット | **PASS：残存修正必要** |

残存箇所の最小修正は、rationaleを`isinstance(value, str) and bool(value.strip())`で検証し、matches_registeredを`is True`で検証すること。変更ログは件数だけでなく`{author_changes_{subject}.json | subject in SUBJECTS}`の期待ファイル名集合と照合すること。

修正版の`exact_json`は入れ子bool/int、null/欠如、空文字/nullを区別した。blind入力digestはID・prompt・ソートした全choicesから作るため、選択肢の並べ替えだけでは変わらず、文字列や問題本文の変更は変化する設計。これは実際の元入力由来の記録と突合して初めて更新検出に使えるもので、blind実施来歴そのものを証明する機構ではない。

再確認スクリプトは`/tmp/cycle1_gate_review_recheck.py`、結果は`/tmp/cycle1-gate-recheck-_o4mlv5i/summary.json`。修正版の共有コードを直接変更していない。上記残存箇所の追加修正後と、最終5教科blind統合データに対する全体再現はまだ未確認。


## 追加修正後の再確認完了

ルートの追加修正後、`verify.py` SHA-256 `8782a8437045662fea8a254580c2d1d80c970050dfb2a7a91b0a9f80dabc9ddb`で負例を再実行した。

- `rationale="   "`と`rationale=1`はいずれもFAIL/exit 1。
- `matches_registered=1`はFAIL/exit 1。
- 必要なenglishログをextraログに改名した5件セットはFAIL/exit 1。
- 前回のCSV型違い、変更beforeの型違い、空record、不正digest、空解説、ログ0件も引き続きFAIL。
- 重複/空ヘッダーと列不足/列過剰は引き続きすべて拒否。
- 合成記録を持つcontrol fixture自体はPASS/exit 0で、負例のFAILが単なるcontrolの破損によるものではないことを確認。

結果は`/tmp/cycle1-gate-recheck-_vlgaq0y/summary.json`。今回指摘した経路の修正効果を確認済み。最終blind統合正本の機械ゲート・再生成一致はルートが別途行うため、ここでは合格としない。内容監査は全期間を通じて対象外。共有コードは変更していない。
