# FU8 — wording the suggestion

75 cases (K1 gold step starts on dev × missing REQUIRES parent); facts = K1 phrases + ingredients / tools + K2 v3's current action and food.

| Arm | all checks pass | unsupported kitchen word | invented number | safety claim | names the missing step | ≤ 15 words |
|---|---|---|---|---|---|---|
| template | 100% | 0% | 0% | 0% | 100% | 100% |
| gemma4_e4b | 83% | 0% | 0% | 5% | 85% | 100% |
| qwen35_4b | 92% | 0% | 0% | 1% | 92% | 100% |

Examples (first 6 cases):

- 16_3@1190:crack>mix_eggs (now: reaching for; none visible)
  - template: "Did you crack the eggs into a bowl before you whisk eggs?"
  - gemma4_e4b: "Crack the eggs into the bowl before whisking."
  - qwen35_4b: "You are whisking eggs, but the bowl is empty."
- 16_3@2072:crack>eggs_into_pan (now: stirring; scrambled eggs in a bowl, yellow and fluffy)
  - template: "Did you crack the eggs into a bowl before you pour eggs in pan?"
  - gemma4_e4b: "Crack eggs into a bowl before pouring them into the pan."
  - qwen35_4b: "You've poured the eggs; now stir them in the pan."
- 16_3@2072:heat_fat>eggs_into_pan (now: stirring; scrambled eggs in a bowl, yellow and fluffy)
  - template: "Did you heat pan with oil or butter before you pour eggs in pan?"
  - gemma4_e4b: "Stirring eggs in the bowl. Next, heat the pan."
  - qwen35_4b: "You have the eggs; now heat the pan with oil or butter."
- 16_3@2133:eggs_into_pan>cook (now: pouring, the pot; yellow curry in pot, thick and chunky)
  - template: "Did you pour eggs in pan before you cook eggs?"
  - gemma4_e4b: "Pour eggs into the pan with the yellow curry."
  - qwen35_4b: "Pour the eggs into the pan with the yellow curry."
- 16_3@2133:heat_fat>cook (now: pouring, the pot; yellow curry in pot, thick and chunky)
  - template: "Did you heat pan with oil or butter before you cook eggs?"
  - gemma4_e4b: "Pour the yellow curry into the hot pan with oil or butter." — safety
  - qwen35_4b: "Heat the pan with oil or butter."
- 16_3@2319:cook>plate (now: taking: bread bag; plate with sliced tomatoes, onions, and cooked meat, green bag of bread nearby)
  - template: "Did you cook eggs before you serve eggs?"
  - gemma4_e4b: "Add the eggs to the plate with the tomatoes, onions, and meat."
  - qwen35_4b: "You are serving eggs; nearby bread, tomatoes, onions, and meat are ready."
