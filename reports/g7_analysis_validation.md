# G7: analysis pipeline validation on simulated agents

**SIMULATED DATA. These are not people and nothing here is a finding.** The check is whether the
pipeline recovers the reliance rates the agents were given (3000 agents per condition,
tolerance ±0.03).

| Condition | Measure | True | Recovered | Within tolerance |
|---|---|---|---|---|
| C1 | AAR | 0.90 | 0.900 | yes |
| C1 | AOR | 0.20 | 0.205 | yes |
| C2 | AAR | 0.85 | 0.853 | yes |
| C2 | AOR | 0.35 | 0.350 | yes |
| C3 | AAR | 0.80 | 0.798 | yes |
| C3 | AOR | 0.50 | 0.500 | yes |

Contrast recovery (true difference vs estimate, 95% bootstrap CI):

| Measure | Contrast | True | Estimate | 95% CI |
|---|---|---|---|---|
| AAR | C2 - C1 | -0.05 | -0.047 | [-0.052, -0.043] |
| AAR | C3 - C1 | -0.10 | -0.102 | [-0.106, -0.097] |
| AAR | C3 - C2 | -0.05 | -0.054 | [-0.060, -0.049] |
| AOR | C2 - C1 | +0.15 | +0.145 | [+0.136, +0.154] |
| AOR | C3 - C1 | +0.30 | +0.295 | [+0.286, +0.305] |
| AOR | C3 - C2 | +0.15 | +0.150 | [+0.140, +0.161] |

Exclusion rules (failed instructed item; incomplete) applied correctly: **yes**

**G7: PASS**
