# FU28: branch-aware omission / order alerts from K1's rules (K1 k1-final; oracle labels, no perception)

7 recipe paths (continente 5, jamie_oliver 9, love_and_lemons 8, pingo_doce 8, recipe_tin_eats 9, the_kitchn_soft_creamy 7, tudo_gostoso 7 steps), 79 one-node swaps within a REQUIRES rule's role; 38 REQUIRES edges, 8 rules: cook_before_plate: cook_egg_white, cook_eggs, cook_eggs_folding_and_stirring, finish_cooking_eggs, push_spatula_through_eggs, stir_eggs_to_incorporate_butter, stir_with_a_spatula; cook_before_removing: cook_eggs, cook_eggs_folding_and_stirring, push_spatula_through_eggs, stir_with_a_spatula; crack_before_mix: crack_the_eggs_into_a_bowl; crack_before_pan: crack_the_eggs_into_a_bowl; eggs_in_pan_before_cook: pour_eggs_in_pan; fat_before_eggs: heat_pan_with_oil_or_butter, melt_butter, spread_butter_in_pan; heat_before_cook: heat_pan_with_oil_or_butter, melt_butter, move_pan_to_heat_source; residual_heat_after_removing: remove_pan_from_heat.

| Rule | valid paths with an alert (of 86) | alerts on valid paths (all false) | real-omission deletions alerted |
|---|---|---|---|
| naive | 86 | 416 | 463 / 463 |
| edge groups | 80 | 192 | 463 / 463 |
| role groups | 59 | 121 | 463 / 463 |

Rule (EXPERIMENTS.md FU28, fixed before): role groups raise 0 alerts on every valid path and alert on every real-omission deletion: not met.

Valid paths that still alert under role groups (K1 data gaps):
- continente (recipe): whisk_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- continente (recipe): cook_eggs needs eggs_in_pan_before_cook from pour_eggs_in_pan
- continente (recipe): cook_eggs needs heat_before_cook from heat_pan_with_oil_or_butter, melt_butter, move_pan_to_heat_source
- recipe_tin_eats (recipe): whisk_salt_and_pepper_in_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- recipe_tin_eats (recipe): pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy (recipe): whisk_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy (recipe): whisk_salt_and_pepper_in_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy (recipe): pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- tudo_gostoso (recipe): pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- continente: cook_eggs → cook_egg_white: whisk_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- continente: cook_eggs → cook_egg_white: cook_egg_white needs eggs_in_pan_before_cook from pour_eggs_in_pan
- continente: cook_eggs → cook_egg_white: cook_egg_white needs heat_before_cook from heat_pan_with_oil_or_butter, melt_butter, move_pan_to_heat_source
- continente: cook_eggs → cook_eggs_folding_and_stirring: whisk_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- continente: cook_eggs → cook_eggs_folding_and_stirring: cook_eggs_folding_and_stirring needs eggs_in_pan_before_cook from pour_eggs_in_pan
- continente: cook_eggs → cook_eggs_folding_and_stirring: cook_eggs_folding_and_stirring needs heat_before_cook from heat_pan_with_oil_or_butter, melt_butter, move_pan_to_heat_source
- continente: cook_eggs → finish_cooking_eggs: whisk_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- continente: cook_eggs → finish_cooking_eggs: finish_cooking_eggs needs residual_heat_after_removing from remove_pan_from_heat
- continente: cook_eggs → push_spatula_through_eggs: whisk_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- continente: cook_eggs → push_spatula_through_eggs: push_spatula_through_eggs needs eggs_in_pan_before_cook from pour_eggs_in_pan
- continente: cook_eggs → push_spatula_through_eggs: push_spatula_through_eggs needs heat_before_cook from heat_pan_with_oil_or_butter, melt_butter, move_pan_to_heat_source
- continente: cook_eggs → stir_eggs_to_incorporate_butter: whisk_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- continente: cook_eggs → stir_eggs_to_incorporate_butter: stir_eggs_to_incorporate_butter needs eggs_in_pan_before_cook from pour_eggs_in_pan
- continente: cook_eggs → stir_eggs_to_incorporate_butter: stir_eggs_to_incorporate_butter needs heat_before_cook from heat_pan_with_oil_or_butter, melt_butter, move_pan_to_heat_source
- continente: cook_eggs → stir_with_a_spatula: whisk_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- continente: cook_eggs → stir_with_a_spatula: stir_with_a_spatula needs eggs_in_pan_before_cook from pour_eggs_in_pan
- continente: cook_eggs → stir_with_a_spatula: stir_with_a_spatula needs heat_before_cook from heat_pan_with_oil_or_butter, melt_butter, move_pan_to_heat_source
- jamie_oliver: stir_with_a_spatula → finish_cooking_eggs: finish_cooking_eggs needs residual_heat_after_removing from remove_pan_from_heat
- jamie_oliver: cook_eggs → finish_cooking_eggs: finish_cooking_eggs needs residual_heat_after_removing from remove_pan_from_heat
- love_and_lemons: heat_pan_with_oil_or_butter → spread_butter_in_pan: cook_eggs needs heat_before_cook from heat_pan_with_oil_or_butter, melt_butter, move_pan_to_heat_source
- love_and_lemons: heat_pan_with_oil_or_butter → spread_butter_in_pan: cook_eggs_folding_and_stirring needs heat_before_cook from heat_pan_with_oil_or_butter, melt_butter, move_pan_to_heat_source
- love_and_lemons: heat_pan_with_oil_or_butter → move_pan_to_heat_source: pour_eggs_in_pan needs fat_before_eggs from heat_pan_with_oil_or_butter, melt_butter, spread_butter_in_pan
- love_and_lemons: cook_eggs → finish_cooking_eggs: finish_cooking_eggs needs residual_heat_after_removing from remove_pan_from_heat
- love_and_lemons: cook_eggs_folding_and_stirring → finish_cooking_eggs: finish_cooking_eggs needs residual_heat_after_removing from remove_pan_from_heat
- pingo_doce: melt_butter → spread_butter_in_pan: push_spatula_through_eggs needs heat_before_cook from heat_pan_with_oil_or_butter, melt_butter, move_pan_to_heat_source
- pingo_doce: melt_butter → move_pan_to_heat_source: pour_eggs_in_pan needs fat_before_eggs from heat_pan_with_oil_or_butter, melt_butter, spread_butter_in_pan
- pingo_doce: push_spatula_through_eggs → cook_egg_white: remove_pan_from_heat_source needs cook_before_removing from cook_eggs, cook_eggs_folding_and_stirring, push_spatula_through_eggs, stir_with_a_spatula
- pingo_doce: push_spatula_through_eggs → finish_cooking_eggs: finish_cooking_eggs needs residual_heat_after_removing from remove_pan_from_heat
- pingo_doce: push_spatula_through_eggs → finish_cooking_eggs: remove_pan_from_heat_source needs cook_before_removing from cook_eggs, cook_eggs_folding_and_stirring, push_spatula_through_eggs, stir_with_a_spatula
- pingo_doce: push_spatula_through_eggs → stir_eggs_to_incorporate_butter: remove_pan_from_heat_source needs cook_before_removing from cook_eggs, cook_eggs_folding_and_stirring, push_spatula_through_eggs, stir_with_a_spatula
- recipe_tin_eats: melt_butter → heat_pan_with_oil_or_butter: whisk_salt_and_pepper_in_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- recipe_tin_eats: melt_butter → heat_pan_with_oil_or_butter: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- recipe_tin_eats: melt_butter → spread_butter_in_pan: whisk_salt_and_pepper_in_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- recipe_tin_eats: melt_butter → spread_butter_in_pan: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- recipe_tin_eats: melt_butter → spread_butter_in_pan: push_spatula_through_eggs needs heat_before_cook from heat_pan_with_oil_or_butter, melt_butter, move_pan_to_heat_source
- recipe_tin_eats: melt_butter → spread_butter_in_pan: cook_eggs needs heat_before_cook from heat_pan_with_oil_or_butter, melt_butter, move_pan_to_heat_source
- recipe_tin_eats: melt_butter → move_pan_to_heat_source: whisk_salt_and_pepper_in_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- recipe_tin_eats: melt_butter → move_pan_to_heat_source: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- recipe_tin_eats: melt_butter → move_pan_to_heat_source: pour_eggs_in_pan needs fat_before_eggs from heat_pan_with_oil_or_butter, melt_butter, spread_butter_in_pan
- recipe_tin_eats: push_spatula_through_eggs → cook_egg_white: whisk_salt_and_pepper_in_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- recipe_tin_eats: push_spatula_through_eggs → cook_egg_white: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- recipe_tin_eats: push_spatula_through_eggs → cook_eggs_folding_and_stirring: whisk_salt_and_pepper_in_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- recipe_tin_eats: push_spatula_through_eggs → cook_eggs_folding_and_stirring: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- recipe_tin_eats: push_spatula_through_eggs → stir_eggs_to_incorporate_butter: whisk_salt_and_pepper_in_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- recipe_tin_eats: push_spatula_through_eggs → stir_eggs_to_incorporate_butter: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- recipe_tin_eats: push_spatula_through_eggs → stir_with_a_spatula: whisk_salt_and_pepper_in_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- recipe_tin_eats: push_spatula_through_eggs → stir_with_a_spatula: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- recipe_tin_eats: cook_eggs → cook_egg_white: whisk_salt_and_pepper_in_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- recipe_tin_eats: cook_eggs → cook_egg_white: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- recipe_tin_eats: cook_eggs → cook_eggs_folding_and_stirring: whisk_salt_and_pepper_in_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- recipe_tin_eats: cook_eggs → cook_eggs_folding_and_stirring: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- recipe_tin_eats: cook_eggs → stir_eggs_to_incorporate_butter: whisk_salt_and_pepper_in_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- recipe_tin_eats: cook_eggs → stir_eggs_to_incorporate_butter: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- recipe_tin_eats: cook_eggs → stir_with_a_spatula: whisk_salt_and_pepper_in_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- recipe_tin_eats: cook_eggs → stir_with_a_spatula: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- recipe_tin_eats: finish_cooking_eggs → cook_egg_white: whisk_salt_and_pepper_in_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- recipe_tin_eats: finish_cooking_eggs → cook_egg_white: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- recipe_tin_eats: finish_cooking_eggs → cook_eggs_folding_and_stirring: whisk_salt_and_pepper_in_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- recipe_tin_eats: finish_cooking_eggs → cook_eggs_folding_and_stirring: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- recipe_tin_eats: finish_cooking_eggs → stir_eggs_to_incorporate_butter: whisk_salt_and_pepper_in_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- recipe_tin_eats: finish_cooking_eggs → stir_eggs_to_incorporate_butter: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- recipe_tin_eats: finish_cooking_eggs → stir_with_a_spatula: whisk_salt_and_pepper_in_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- recipe_tin_eats: finish_cooking_eggs → stir_with_a_spatula: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy: melt_butter → heat_pan_with_oil_or_butter: whisk_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy: melt_butter → heat_pan_with_oil_or_butter: whisk_salt_and_pepper_in_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy: melt_butter → heat_pan_with_oil_or_butter: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy: melt_butter → spread_butter_in_pan: whisk_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy: melt_butter → spread_butter_in_pan: whisk_salt_and_pepper_in_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy: melt_butter → spread_butter_in_pan: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy: melt_butter → spread_butter_in_pan: cook_eggs needs heat_before_cook from heat_pan_with_oil_or_butter, melt_butter, move_pan_to_heat_source
- the_kitchn_soft_creamy: melt_butter → move_pan_to_heat_source: whisk_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy: melt_butter → move_pan_to_heat_source: whisk_salt_and_pepper_in_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy: melt_butter → move_pan_to_heat_source: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy: melt_butter → move_pan_to_heat_source: pour_eggs_in_pan needs fat_before_eggs from heat_pan_with_oil_or_butter, melt_butter, spread_butter_in_pan
- the_kitchn_soft_creamy: cook_eggs → cook_egg_white: whisk_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy: cook_eggs → cook_egg_white: whisk_salt_and_pepper_in_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy: cook_eggs → cook_egg_white: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy: cook_eggs → cook_egg_white: remove_eggs_from_heat needs cook_before_removing from cook_eggs, cook_eggs_folding_and_stirring, push_spatula_through_eggs, stir_with_a_spatula
- the_kitchn_soft_creamy: cook_eggs → cook_eggs_folding_and_stirring: whisk_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy: cook_eggs → cook_eggs_folding_and_stirring: whisk_salt_and_pepper_in_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy: cook_eggs → cook_eggs_folding_and_stirring: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy: cook_eggs → finish_cooking_eggs: whisk_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy: cook_eggs → finish_cooking_eggs: whisk_salt_and_pepper_in_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy: cook_eggs → finish_cooking_eggs: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy: cook_eggs → finish_cooking_eggs: finish_cooking_eggs needs residual_heat_after_removing from remove_pan_from_heat
- the_kitchn_soft_creamy: cook_eggs → finish_cooking_eggs: remove_eggs_from_heat needs cook_before_removing from cook_eggs, cook_eggs_folding_and_stirring, push_spatula_through_eggs, stir_with_a_spatula
- the_kitchn_soft_creamy: cook_eggs → push_spatula_through_eggs: whisk_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy: cook_eggs → push_spatula_through_eggs: whisk_salt_and_pepper_in_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy: cook_eggs → push_spatula_through_eggs: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy: cook_eggs → stir_eggs_to_incorporate_butter: whisk_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy: cook_eggs → stir_eggs_to_incorporate_butter: whisk_salt_and_pepper_in_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy: cook_eggs → stir_eggs_to_incorporate_butter: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy: cook_eggs → stir_eggs_to_incorporate_butter: remove_eggs_from_heat needs cook_before_removing from cook_eggs, cook_eggs_folding_and_stirring, push_spatula_through_eggs, stir_with_a_spatula
- the_kitchn_soft_creamy: cook_eggs → stir_with_a_spatula: whisk_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy: cook_eggs → stir_with_a_spatula: whisk_salt_and_pepper_in_eggs needs crack_before_mix from crack_the_eggs_into_a_bowl
- the_kitchn_soft_creamy: cook_eggs → stir_with_a_spatula: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- tudo_gostoso: spread_butter_in_pan → heat_pan_with_oil_or_butter: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- tudo_gostoso: spread_butter_in_pan → melt_butter: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- tudo_gostoso: move_pan_to_heat_source → heat_pan_with_oil_or_butter: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- tudo_gostoso: move_pan_to_heat_source → melt_butter: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- tudo_gostoso: cook_egg_white → cook_eggs: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- tudo_gostoso: cook_egg_white → cook_eggs_folding_and_stirring: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- tudo_gostoso: cook_egg_white → finish_cooking_eggs: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- tudo_gostoso: cook_egg_white → finish_cooking_eggs: finish_cooking_eggs needs residual_heat_after_removing from remove_pan_from_heat
- tudo_gostoso: cook_egg_white → push_spatula_through_eggs: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- tudo_gostoso: cook_egg_white → stir_with_a_spatula: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- tudo_gostoso: stir_eggs_to_incorporate_butter → cook_eggs: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- tudo_gostoso: stir_eggs_to_incorporate_butter → cook_eggs_folding_and_stirring: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- tudo_gostoso: stir_eggs_to_incorporate_butter → finish_cooking_eggs: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- tudo_gostoso: stir_eggs_to_incorporate_butter → finish_cooking_eggs: finish_cooking_eggs needs residual_heat_after_removing from remove_pan_from_heat
- tudo_gostoso: stir_eggs_to_incorporate_butter → push_spatula_through_eggs: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl
- tudo_gostoso: stir_eggs_to_incorporate_butter → stir_with_a_spatula: pour_eggs_in_pan needs crack_before_pan from crack_the_eggs_into_a_bowl

Under the naive rule (FU12's), for comparison, the first 12 false alerts:
- continente (recipe): whisk_eggs needs crack_before_mix: missing crack_the_eggs_into_a_bowl
- continente (recipe): cook_eggs needs eggs_in_pan_before_cook: missing pour_eggs_in_pan
- continente (recipe): cook_eggs needs heat_before_cook: missing heat_pan_with_oil_or_butter, melt_butter
- continente (recipe): transfer_eggs_to_plate needs cook_before_plate: missing cook_egg_white, cook_eggs_folding_and_stirring, stir_eggs_to_incorporate_butter, stir_with_a_spatula
- jamie_oliver (recipe): pour_eggs_in_pan needs fat_before_eggs: missing heat_pan_with_oil_or_butter
- jamie_oliver (recipe): cook_eggs needs heat_before_cook: missing heat_pan_with_oil_or_butter
- jamie_oliver (recipe): remove_pan_from_heat needs cook_before_removing: missing cook_eggs_folding_and_stirring, push_spatula_through_eggs
- jamie_oliver (recipe): transfer_eggs_to_plate needs cook_before_plate: missing cook_egg_white, cook_eggs_folding_and_stirring, stir_eggs_to_incorporate_butter
- love_and_lemons (recipe): pour_eggs_in_pan needs fat_before_eggs: missing melt_butter, spread_butter_in_pan
- love_and_lemons (recipe): cook_eggs needs heat_before_cook: missing melt_butter
- love_and_lemons (recipe): remove_pan_from_heat needs cook_before_removing: missing push_spatula_through_eggs, stir_with_a_spatula
- love_and_lemons (recipe): transfer_eggs_to_plate needs cook_before_plate: missing cook_egg_white, stir_eggs_to_incorporate_butter, stir_with_a_spatula
