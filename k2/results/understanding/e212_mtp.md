# E212: the 4B writing with its own MTP head (6 dev videos, first 300 s, 826 looks; objective)

| | plain | with the MTP head |
|---|---|---|
| reading + writing, median s | 1.70 | 1.61 |

- Same answer, character for character: 80.9% of looks.
- Time saved on reading + writing (per-video medians): 5.2% (4.8% … 5.6%).
- The image preparation (about 0.01 s) is the same for both and left out.

Rule (EXPERIMENTS.md E212, fixed before): the MTP head is proposed as a pure speed change if ≥ 99 % of answers are the same and the time saved has a lower end ≥ 10 %: not met.

First differing answers (plain → MTP):
- P03-20240216-084005 12 s: 'Food: none visible\nAction: pouring\nThing: bowl: half full of water, on the rack = new' → 'Food: none visible\n\nAction: pouring\n\nThing: bowl: half full of water, on the stove = new'
- P03-20240216-084005 24 s: 'Food: none visible\n\nAction: holding, the bowl\n\nThing: bowl: white with green leaves, on the counter = new' → 'Food: none visible\n\nAction: holding, the bowl\n\nThing: bowl: white, in the sink = new'
- P03-20240216-084005 32 s: 'Food: none visible\n\nAction: washing, the dishes\n\nThing: dish rack: holding a sponge, on the window sill = new' → 'Food: none visible\nAction: washing, the dishes\nThing: dish rack: holding a sponge, on the window sill = new'
- P03-20240216-084005 36 s: 'Food: none visible\n\nAction: holding, the small container\n\nThing: small container: in hands, near sink = new' → 'Food: none visible\nAction: holding, the small container\nThing: small container: in hands, near sink = new'
- P03-20240216-084005 40 s: 'Food: none visible\n\nAction: holding, the small container\n\nThing: small container: half full of oil, on the counter = 1' → 'Food: none visible\n\nAction: holding, the small container\n\nThing: small container: in hand, near sink = new'
