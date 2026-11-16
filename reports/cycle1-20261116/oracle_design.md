# Cycle 1 独立数値oracleの設計

対象: `data/cycle1-20261116/math.json` と `science.json` の数値問題。
実装: `scripts/cycle1-20261116/oracle.py`。

作問者の `formula` 文字列、`oracle.expected`、登録正答を参照せず、`oracle.kind` と `oracle.inputs` から解き直す。作者の生成関数を実行・コピーしない。下表の検算結果を求めた後に、登録値と表示される正答を照合する。同じ数学的・物理的法則を用いること自体は独立性の妨げではないが、別実装の一致が設問の条件や日本語の正しさまで保証することはない。

計算はすべて `fractions.Fraction`。JSON小数は文字列化した有限小数として読み、浮動小数点の許容誤差で誤りを通さない。整数は整数、非整数は既約分数 `n/d` に正規化する。未知の `kind`、ゼロ除算、一意に解けない方程式は失敗とする。

## 数学12種

| kind | 別実装の方法 | 追加の確認 |
|---|---|---|
| signed_sum | 正の単位・負の単位を別々に数え、対を消す | 整数入力 |
| linear_equation | 1行の有理数消去法 | 元の方程式へ代入 |
| inverse_proportion | 共通の積と未知のyを未知数とする2元1次方程式 | 両方のxyの積が一致 |
| triangular_prism_volume | 三角形の頂点座標から靴ひも公式で面積を求め、長さ方向へ延ばす | 正の寸法 |
| simultaneous_x | Fractionによるガウス・ジョルダン消去 | 求めたx,yを両式へ代入 |
| affine_rate | 2点から傾きと切片を2元1次方程式として求める | 両点を通ること |
| two_dice_sum | 区別するサイコロの36通りを全列挙 | 通分後の確率を正確に比較 |
| interquartile_range | 入力を再ソートし、下位4値・上位4値の中央値を別々に求める | データ数8 |
| radical_coefficient | 素因数分解し、素因数の対を根号の外へ出す | n=k²mへ再構成 |
| quadratic_larger_root | 積の正負の整数約数を列挙し、多項式へ代入 | 和に対応するもう一方の根も存在 |
| quadratic_average_rate | 放物線の2端点を計算し、2点を通る直線の傾きを消去法で求める | 端点xの相違 |
| pythagorean_leg_square | 平方の差を(c−a)(c+a)に因数分解 | 斜辺が既知の脚より大きい |

## 理科12種

| kind | 別実装の方法 | 追加の確認 |
|---|---|---|
| sci_density | 密度×体積=質量を1次方程式として解く | 正の質量・体積 |
| sci_mass_percent | 100gの溶液に換算する質量つりあいを解く | 分母に溶媒と溶質の両方を含む |
| sci_recrystallization | 高温・低温で溶けていられる質量を水量に別々に換算し差を取る | 高温の溶解度≧低温 |
| sci_spring_extension | 基準から力/伸びを求め、目標の力と伸びの方程式を解く | 正の基準値 |
| sci_ohm_current | R×I=Vを解く | 正の電圧・抵抗 |
| sci_electric_energy | 先に電荷I×tを求め、電荷当たりのエネルギーVをかける | 正の値 |
| sci_reaction_product | 酸素の質量を比の方程式で求め、金属と酸素の質量を足す | 正の比・質量 |
| sci_relative_humidity | 不足している水蒸気の割合を求め、100%から引く | 0≦実際の量≦飽和量 |
| sci_two_interval_speed | 平均の速さ×総時間=総距離を解く | 正の区間時間・距離 |
| sci_work_power | 単位時間の移動距離を求め、力をかける | 正の時間 |
| sci_potential_to_kinetic | 重力を先に求め、下降で重力がする仕事とエネルギー保存を用いる | 正の質量・高さ・重力場 |
| sci_neutralization_volume | 基準試料の中和量を共通の1単位とし、新しい酸の量と塩基の量をつり合わせる | 正の基準体積 |

## 表示との照合

`display_value(text)` は単一数値または分数と既知の単位を読む。Unicodeの上付き2・3とマイナスを正規化する。数値が複数ある表示や未対応の単位を推測して読み飛ばさない。

`check_display(question, value)` は次を別々に確認する。

- 3択と正答番号の範囲。
- `correct_answer` と `choices[answer]` の文字列一致。
- 3択の数学的な値が異なること。
- 独立解と一致する選択肢がちょうど1つで、それが登録正答であること。
- 3択すべての単位がkindの契約に一致すること。

この処理は入力数値が問題文に正しく移されたか、条件が十分か、誤答が有効な誤概念かを自動的には証明しない。

## 誤概念タグと誤答の照合

`misconception_values(question)` は数学・理科それぞれ12kindについて、作者と合意した誤計算モデルを選択肢を参照せずに計算する。モデルの定義は `math_oracle_contract.md` と `science_oracle_contract.md` の誤概念表にある。通常の比は有理数の1次方程式として再計算し、連立方程式のyは消去法、サイコロの区別を失う誤りは無順序ペアの集合、根号の誤りは素因数分解による正しい係数と残る因数から求める。

`check_misconceptions(question)` は誤答2択が重ならない2タグでそれぞれ対応し、そのタグの誤計算値と表示値が一致することを確認する。理科の水位・ばね自然長は `parameters` の補助入力を用いる。未対応タグは失敗とし、kindのモデル自体が未実装の場合は未実装件数を明記する。モデルとの数値的一致は、実際の生徒がその誤概念を持つことや、誤答の言葉による説明の妥当性を立証するものではない。

## APIと再現

```python
solve(question)             # {value: int | "n/d", method: str}
validate_question(question) # 各問の値・表示の照合結果とerrors
display_value(choice_text)  # int | "n/d"
check_display(question, computed_value)
```

```sh
python scripts/cycle1-20261116/oracle.py \
  data/cycle1-20261116/math.json data/cycle1-20261116/science.json
```

既定出力先は実行ごとに作る一時ディレクトリ。`--output-dir /tmp/cycle1-oracle` で明示できる。出力は `oracle_results.json` のみで、入力・追跡中のファイルは変更しない。明示した出力先に同名ファイルがすでにあれば排他的作成により停止するため、既存の追跡ファイルも上書きしない。CLIの終了値0は数値・表示整合性に関する機械検査の通過であり、内容監査の合格ではない。

## 現時点の確認記録

`python -B scripts/cycle1-20261116/test_oracle.py` で8テスト群を実行した。24kindそれぞれ1例、表示解析6例、未知kind・特異方程式・非整数根・過飽和・ゼロ抵抗の拒否、重根/ゼロ根/負根、誤った表示や等価な2択や単位違いの検出、`formula` を実行しないこと、誤概念の数値違い・未対応タグの検出、追加タグ `solvent_fraction` の検算を含む。

数学60問と理科60問に対する初回全件実測では、独立再計算120問、正答表示・単位120問、誤概念値240択が一致し、未対応kind・未実装の誤概念モデルは0問だった。出力先は `/tmp/manabi-cycle1-oracle-z8azqtnp/oracle_results.json`。これは2026-11-16の作問直後のデータに対する測定であり、その後の文面修正や選択肢の並べ替えを新しい版の確認として継承しない。統合後の最新版に対する結果は統合機械検査を参照する。Claudeの内容監査はこの実装の検査には含まれない。

作者の数値・誤答修正後の最終原稿も別途実行し、120問・240誤答の数値が一致した。新タグ `solvent_fraction` を含め、失敗0・未対応0。出力先は `/tmp/manabi-cycle1-oracle-2a79pbhx/oracle_results.json`。この再実行で読んだファイルのSHA-256は次のとおり。CLIのレポートにも読み込んだバイト列のSHA-256を記録する。

| 入力 | SHA-256 |
|---|---|
| math.json | 847410c3e1556651dd8be25fbce2325c5db2bdf2d640eb139aca5154efb36148 |
| science.json | e2cdaca7923381c2ac93f353b765dd3583e71190ade22e95de5be907daa0d55d |

これ以後の統合で選択肢等を変更した場合は、上記結果の継承をせず再実行する。
