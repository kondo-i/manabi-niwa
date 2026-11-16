# 理科 cycle1 数値oracle契約

対象は60問、12ファミリー各5問。全問 `numeric_drill`。JSONの `oracle.inputs` には以下の有限数だけを渡す。文字列の数値でも同じ有理数として解釈できる。`expected` は計算結果の十進数または有理数文字列であり、選択肢の単位は含めない。制作者の生成計算と独立した実装で再計算する。選択肢は別工程でシャッフルされる。

| family_id | kind | inputsのキー | expectedの単位と計算上の意味 |
|---|---|---|---|
| C1-SCI-G1-F01 | sci_density | mass_g, volume_cm3 | g/cm³、質量÷体積 |
| C1-SCI-G1-F02 | sci_mass_percent | solute_g, solvent_g | %、溶質質量÷溶液質量×100 |
| C1-SCI-G1-F03 | sci_recrystallization | hot_solubility, cool_solubility, water_g | g、各溶解度は水100g当たり。水量一定で冷やしたときに析出する固体 |
| C1-SCI-G1-F04 | sci_spring_extension | reference_force_N, reference_extension_cm, target_force_N | cm、弾性範囲内、原長からの伸びが力に比例 |
| C1-SCI-G2-F01 | sci_ohm_current | voltage_V, resistance_ohm | A、温度一定の抵抗に流れる電流 |
| C1-SCI-G2-F02 | sci_electric_energy | voltage_V, current_A, time_s | J、電圧・電流一定時の電力量 |
| C1-SCI-G2-F03 | sci_reaction_product | metal_mass_g, metal_ratio, oxygen_ratio | g、金属:酸素の質量比、十分な酸素と完全反応させた酸化物の質量 |
| C1-SCI-G2-F04 | sci_relative_humidity | actual_g_per_m3, saturation_g_per_m3 | %、同じ温度での水蒸気量÷飽和水蒸気量×100 |
| C1-SCI-G3-F01 | sci_two_interval_speed | first_distance_m, first_time_s, second_distance_m, second_time_s | m/s、休止なしの2区間全体の道のり÷総時間 |
| C1-SCI-G3-F02 | sci_work_power | force_N, distance_m, time_s | W、移動方向と同じ向きの一定の力がした仕事÷時間 |
| C1-SCI-G3-F03 | sci_potential_to_kinetic | mass_kg, height_m, gravity_N_per_kg | J、静止から下降し摩擦・空気抵抗・回転なし、基準面の運動エネルギー |
| C1-SCI-G3-F04 | sci_neutralization_volume | reference_acid_mL, reference_base_mL, target_acid_mL | mL、各濃度を一定に保ち塩酸の体積だけを変えた完全中和に必要な水酸化ナトリウム水溶液の体積 |

作問者の計算実装は独立oracleとはみなさない。全60問は Claude 未監査、`unaudited` / `not_frozen` のままアプリへ組み込まない。

## 表示と誤概念の別計算

choices は `有限十進数 + 半角空白 + 単位`。分数・指数表示・桁区切りなし。末尾の小数ゼロは省く。単位は上表どおり。以下は wrong choice を作る計算。数字の大小による消去が家族内で固定しないかも要点検とする。`parameters` には prompt の補助条件も入り、oracle.inputs の外の補助値がある。

| kind | tag 1 / 誤計算 | tag 2 / 誤計算 |
|---|---|---|
| sci_density | final_reading_as_volume / mass_g ÷ parameters.water_after_cm3 | initial_reading_as_volume / mass_g ÷ parameters.water_before_cm3 |
| sci_mass_percent | solvent_denominator / solute_g ÷ solvent_g × 100 | percent_factor_omitted / solute_g ÷ (solute_g+solvent_g)、または solvent_fraction / solvent_g ÷ (solute_g+solvent_g) × 100（Q01・Q03、parameters.distractor_modeで識別） |
| sci_recrystallization | water_scale_omitted / hot_solubility-cool_solubility | dissolved_remainder_as_crystals / cool_solubility×water_g÷100 |
| sci_spring_extension | total_length_as_extension / 正しい伸び+parameters.natural_length_cm | inverse_proportion / reference_extension_cm×reference_force_N÷target_force_N |
| sci_ohm_current | ohm_multiply / voltage_V×resistance_ohm | ohm_inverted / resistance_ohm÷voltage_V |
| sci_electric_energy | current_factor_omitted / voltage_V×time_s | power_as_energy / voltage_V×current_A |
| sci_reaction_product | oxygen_only / metal_mass_g×oxygen_ratio÷metal_ratio | ratio_reversed_total または oxygen_subtracted / 前者はmetal_mass_g+metal_mass_g×metal_ratio÷oxygen_ratio、後者はmetal_mass_g-metal_mass_g×oxygen_ratio÷metal_ratio（parameters.distractor_modeで選ぶ） |
| sci_relative_humidity | vapor_deficit_as_humidity / (saturation_g_per_m3-actual_g_per_m3)÷saturation_g_per_m3×100 | percent_factor_omitted / actual_g_per_m3÷saturation_g_per_m3 |
| sci_two_interval_speed | unweighted_mean_of_speeds / (first_distance_m÷first_time_s+second_distance_m÷second_time_s)÷2 | second_interval_time_omitted / (first_distance_m+second_distance_m)÷first_time_s |
| sci_work_power | work_as_power / force_N×distance_m | speed_inverted / force_N×time_s÷distance_m |
| sci_potential_to_kinetic | mass_as_weight / mass_kg×height_m | height_divisor / mass_kg×gravity_N_per_kg÷height_m |
| sci_neutralization_volume | reference_volume_unchanged / reference_base_mL | inverse_volume_proportion / reference_base_mL×reference_acid_mL÷target_acid_mL |
