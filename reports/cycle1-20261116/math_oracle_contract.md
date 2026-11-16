# Mathematics oracle contract — cycle 1, 2026-11-16

All 60 questions are numeric drills (12 families × 5). `oracle.expected` is an integer JSON number, or a reduced rational string `n/d` for nonintegral results. Choices add the unit specified in the question; oracle compares the mathematical value, not display strings. Inputs below are the complete numerical inputs. Implement the verification independently of author formulas; suggested alternate methods are suggestions only.

| Grade / family | `oracle.kind` | `oracle.inputs` | Expected value / alternate verification |
|---|---|---|---|
| G1-F01 | `signed_sum` | `{a,b}` integers, opposite signs | a+b; number-line or integer arithmetic |
| G1-F02 | `linear_equation` | `{a,b,c}` for ax+b=c | x; substitute candidate into ax+b=c |
| G1-F03 | `inverse_proportion` | `{x1,y1,x2}` nonzero positive integers | y2; test x1*y1=x2*y2 |
| G1-F04 | `triangular_prism_volume` | `{base,height,length}` positive integers, cm | volume; halve rectangular-prism volume |
| G2-F01 | `simultaneous_x` | `{a,b,c,d,e,f}` for ax+by=e and cx+dy=f | x; independently solve equations with rational Gaussian elimination or verify elimination |
| G2-F02 | `affine_rate` | `{x1,y1,x2,y2}` with distinct x | (y2-y1)/(x2-x1); verify both points against linear relation |
| G2-F03 | `two_dice_sum` | `{target}` fair distinguishable six-sided dice | count ordered pairs summing target / 36; enumerate 36 pairs |
| G2-F04 | `interquartile_range` | `{data:[sorted integers]}` length 8 | Q3−Q1, median of each four-item half; sort independently and compute half medians |
| G3-F01 | `radical_coefficient` | `{n}` positive integer | k in sqrt(n)=k*sqrt(m), m squarefree; prime-factorize n |
| G3-F02 | `quadratic_larger_root` | `{sum,product}` for x²−sum*x+product=0 | larger real root; independently enumerate integer factors of product |
| G3-F03 | `quadratic_average_rate` | `{a,x1,x2}` for y=a*x² | average rate on [x1,x2]; independently calculate endpoint y values and divide changes |
| G3-F04 | `pythagorean_leg_square` | `{hypotenuse,leg}` positive integer cm, hypotenuse>leg | square of other leg; hypotenuse²−leg² |

No minimum/maximum-over-real-domain tasks. No SVG in these questions. All probability answers reduced rational strings. The quartile definition is stated in each prompt to remove convention ambiguity. No registration in student app before content audit. Mathematical oracle does not establish wording quality, answer uniqueness across the displayed options, or curriculum completeness.

## Distractor computation contract

`misconceptions[].choice_index` identifies the displayed option for the corresponding computation. Parent may shuffle options and remap indices; the tag follows the same choice. Use exact rational arithmetic and compare mathematical values after stripping ` cm³` or ` cm²`.

| kind | misconception tag | Distractor mathematical value |
|---|---|---|
| signed_sum | add_absolute_values | abs(a)+abs(b) |
| signed_sum | sign_of_smaller_magnitude | -(a+b) (all inputs opposite signs, unequal magnitudes) |
| linear_equation | same_sign_transposition | (c+b)/a |
| linear_equation | omit_dividing_coefficient | c-b |
| inverse_proportion | use_direct_proportion | y1*x2/x1 |
| inverse_proportion | assume_constant_sum | x1+y1-x2 |
| triangular_prism_volume | omit_triangle_half | base*height*length |
| triangular_prism_volume | stop_at_base_area | base*height/2 (numeric area incorrectly treated as volume; display still cm³) |
| simultaneous_x | swap_x_and_y | solved y from the same two simultaneous equations |
| simultaneous_x | ignore_y_term | e/a (all author inputs a=1) |
| affine_rate | use_delta_y_only | y2-y1 |
| affine_rate | invert_rate | (x2-x1)/(y2-y1) |
| two_dice_sum | merge_dice_order | number of unordered pairs {r,b} with r,b in1..6 and r+b=target, divided by36 (deliberately wrong denominator model) |
| two_dice_sum | equiprobable_sums | 1/11 |
| interquartile_range | use_full_range | max(data)-min(data) |
| interquartile_range | use_median | mean of the two middle values in sorted data |
| radical_coefficient | extract_square_without_root | k² where independently simplified sqrt(n)=k*sqrt(m) with squarefree m |
| radical_coefficient | swap_coefficient_and_radicand | m from that same simplification |
| quadratic_larger_root | choose_smaller_root | smaller real root of x²-sum*x+product=0 |
| quadratic_larger_root | use_sum_as_root | sum |
| quadratic_average_rate | use_a_times_delta_x | a*(x2-x1) |
| quadratic_average_rate | omit_dividing_delta_x | a*(x2²-x1²) |
| pythagorean_leg_square | add_squared_lengths_for_leg | hypotenuse²+leg² |
| pythagorean_leg_square | square_difference_of_lengths | (hypotenuse-leg)² |

Authored correct-answer displays: integers and reduced fractions in ASCII (`-3`, `5/36`); only the volume family appends ` cm³`, and the Pythagorean squared-length family appends ` cm²`. All other choices use a bare number, including the radical coefficient, requested alone as k. No root symbol appears in the choices.
