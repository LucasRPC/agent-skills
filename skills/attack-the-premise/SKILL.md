---
name: attack-the-premise
description: "Apply when two or more fixes sharing one premise have failed the same gate. Write the shared premise down and test it directly before writing another fix."
disable-model-invocation: true
---

# Attack the Premise

When two or more fixes that share one premise have failed the same gate, suspect the premise — not the fixes.

1. **Write the premise down:** State in one plain sentence the assumption every failed fix relied on.
2. **Test the premise before editing again:** Design and make one observation that would come out differently if that premise were false. Look at *how* the failures are distributed across cases/subsystems, not only at the aggregate count.
3. **Fix the structure, not the symptom:** If the evidence contradicts the premise, identify what the failures share that the premise did not predict. If one component always lands on the losing side, change the mechanism putting it there instead of stacking another cleanup layer on top.

Do not write the next fix until the premise is written down and tested.
