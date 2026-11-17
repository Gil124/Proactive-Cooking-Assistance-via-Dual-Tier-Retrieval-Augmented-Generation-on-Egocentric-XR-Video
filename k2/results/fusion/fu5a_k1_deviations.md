# FU5a — dev errors on K1 steps that K1 itself would call deviations

Order errors: 1 of 26 break a K1 REQUIRES edge. Missing steps: 0 of 11 are a step whose K1 REQUIRES child was done.

| Video | Tag | K1 class | K1 deviation | CaptainCook4D description |
|---|---|---|---|---|
| 16_40 | Order Error | heat_fat | no | Step performed before preparing the ingredients. |
| 16_40 | Order Error | crack | no | Step performed after heating the pan |
| 16_40 | Order Error | mix_eggs | no | Step performed after heating the pan and before mixing milk and salt. |
| 16_40 | Order Error | season | no | Step performed after whisking the bowl and heating the pan. |
| 16_40 | Order Error | eggs_into_pan | no | Step performed before adding turmeric and garlic to the pan. |
| 16_40 | Order Error | cook | no | Step performed before adding turmeric and garlic to the pan. |
| 16_40 | Order Error | plate | no | Step performed before adding turmeric and garlic to the pan. |
| 16_40 | Missing Step | season | no | Skipped this step |
| 16_44 | Order Error | heat_fat | no | Step performed before preparing ingredients |
| 16_44 | Order Error | season | no | Step performed before preparing ingredients |
| 16_44 | Order Error | crack | no | Step performed after heating the pan |
| 16_44 | Order Error | mix_eggs | no | Step performed after heating the pan |
| 16_44 | Missing Step | season | no | Skipped this step |
| 22_26 | Missing Step | season | no | Skipped this step |
| 22_26 | Missing Step | mix_eggs | no | Skipped this step |
| 22_30 | Order Error | heat_fat | no | Step performed before beating the egg mixture |
| 22_30 | Order Error | season | no | Step performed after heating the pan |
| 22_30 | Order Error | crack | no | Step performed after cooking the tomatoes |
| 22_30 | Order Error | mix_eggs | no | Step performed after cooking the tomatoes |
| 22_31 | Order Error | heat_fat | no | Step performed before egg mixture is ready |
| 22_31 | Order Error | season | no | Step performed after preparing tomatoes |
| 22_31 | Missing Step | plate | no | Skipped this step |
| 22_31 | Missing Step | mix_eggs | no | Skipped this step |
| 22_37 | Order Error | heat_fat | no | Step performed before beating the egg mixture |
| 22_37 | Order Error | crack | no | Step performed after cooking the tomatoes |
| 22_37 | Order Error | mix_eggs | no | Step performed after cooking the tomatoes and before adding cilantro t |
| 22_41 | Order Error | heat_fat | no | Step performed before preparing egg mixture |
| 22_41 | Order Error | mix_eggs | yes | Step performed after cooking the tomatoes and before adding cilantro,  |
| 22_41 | Order Error | crack | no | Step performed after transferring tomatoes to the plate |
| 22_41 | Order Error | season | no | Step performed after transferring tomatoes to the plate |
| 22_137 | Order Error | heat_fat | no | Step performed before preparing egg mixture |
| 22_137 | Order Error | crack | no | Step performed after cooking tomatoes |
| 22_137 | Missing Step | mix_eggs | no | Skipped this step |
| 22_137 | Missing Step | eggs_into_pan | no | Skipped this step |
| 22_137 | Missing Step | cook | no | Skipped this step |
| 22_137 | Missing Step | cook | no | Skipped this step |
| 22_137 | Missing Step | plate | no | Skipped this step |

Gold K1-class sequences:

- 16_3: crack → season → mix_eggs → heat_fat → season → eggs_into_pan → cook → plate
- 16_40: heat_fat → crack → mix_eggs → season → eggs_into_pan → cook → plate
- 22_2: crack → season → mix_eggs → heat_fat → eggs_into_pan → cook → cook → plate
- 22_31: crack → heat_fat → season → eggs_into_pan → cook → cook
- 22_37: season → heat_fat → crack → mix_eggs → eggs_into_pan → cook → cook → plate
- 22_137: season → heat_fat → crack
- 16_17: crack → season → mix_eggs → heat_fat → season → eggs_into_pan → cook → plate
- 16_10: season → crack → mix_eggs → heat_fat → season → eggs_into_pan → cook → plate
- 16_44: heat_fat → season → crack → mix_eggs → eggs_into_pan → cook → plate
- 22_13: crack → season → mix_eggs → heat_fat → eggs_into_pan → cook → cook → plate
- 22_21: crack → season → mix_eggs → heat_fat → eggs_into_pan → cook → cook → plate
- 22_26: crack → heat_fat → eggs_into_pan → cook → cook → plate
- 22_30: heat_fat → season → crack → mix_eggs → eggs_into_pan → cook → cook → plate
- 22_41: heat_fat → mix_eggs → crack → season → eggs_into_pan → cook → cook → plate
