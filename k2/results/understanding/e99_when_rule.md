# E99 — *when* from the step log by rule (MiniLM match of the asked step to the 7 step phrases)

111 *when* questions; hybrid threshold = median cosine 0.47. Within ±10 s of the gold start (objective).

| Memory | reader | rule | hybrid | rule answered from the step log | rule − reader (95 % interval) | hybrid − reader (95 % interval) |
|---|---|---|---|---|---|---|
| e70_trig_step | 21.6% | 15.3% | 18.0% | 101 / 111 | -6.3 (-13.4 … +0.9) | -3.6 (-8.0 … +0.9) |
| e93_live | 15.3% | 16.2% | 15.3% | 101 / 111 | +0.9 (-6.2 … +8.3) | +0.0 (-5.4 … +5.5) |
| e70_dense_step | 27.9% | 15.3% | 20.7% | 101 / 111 | -12.6 (-22.3 … -4.5) | -7.2 (-13.5 … -0.9) |

Matched phrase per asked step (cosine), for reading:

- Pour the egg mixture into the pan → pouring the eggs into the pan (0.87)
- Slowly pour the whisked eggs into the pan → pouring the eggs into the pan (0.80)
- Crack one egg in a bowl → cracking eggs (0.80)
- Put tomatoes on a serving plate → putting the food on a plate / serving (0.76)
- Stir gently with a wooden spoon so the egg that sets on the base of the pan moves to enable the uncooked egg to flow into the space → pouring the eggs into the pan (0.71)
- Keep mixing with a spatula for 3 minutes or until the eggs are almost cooked → pouring the eggs into the pan (0.63)
- Transfer omelette to the plate and serve with the tomatoes → putting the food on a plate / serving (0.58)
- Add chopped onions to the pan → pouring the eggs into the pan (0.50)
- Garnish with 1 tbsp chopped cilantro and serve → putting the food on a plate / serving (0.47)
- Add the chopped cilantro to the bowl → adding salt or pepper (0.45)
- 1/2 tsp ground black pepper to the bowl → adding salt or pepper (0.41)
- Peel 2 garlic cloves → adding salt or pepper (0.37)
- Mince peeled garlic cloves → adding salt or pepper (0.36)
- Cut tomato into two pieces → putting the food on a plate / serving (0.33)
- Cook the tomatoes cut-side down until they start to soften and colour → putting the food on a plate / serving (0.28)
- Take a tomato → putting the food on a plate / serving (0.27)

Rule (EXPERIMENTS.md E99, fixed before): adopt the rule for *when* if, on `e70_trig_step`, rule − reader ≥ +4 points with the interval excluding 0: not met (-6.3, -13.4 … +0.9).
