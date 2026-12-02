# G7: analysis pipeline validation on simulated agents

**SIMULATED DATA. These are not people and nothing here is a finding.** The check is whether the
pipeline recovers the reliance rates the agents were given (3000 agents per condition,
tolerance ±0.03).

| Condition | Measure | True | Recovered | Within tolerance |
|---|---|---|---|---|
| C1 | AAR | 0.90 | 0.900 | yes |
| C1 | AOR | 0.20 | 0.198 | yes |
| C2 | AAR | 0.85 | 0.852 | yes |
| C2 | AOR | 0.35 | 0.348 | yes |
| C3 | AAR | 0.80 | 0.801 | yes |
| C3 | AOR | 0.50 | 0.508 | yes |

Contrast recovery (true difference vs estimate, 95% bootstrap CI):

| Measure | Contrast | True | Estimate | 95% CI |
|---|---|---|---|---|
| AAR | C2 - C1 | -0.05 | -0.048 | [-0.052, -0.044] |
| AAR | C3 - C1 | -0.10 | -0.099 | [-0.103, -0.094] |
| AAR | C3 - C2 | -0.05 | -0.051 | [-0.056, -0.046] |
| AOR | C2 - C1 | +0.15 | +0.149 | [+0.140, +0.158] |
| AOR | C3 - C1 | +0.30 | +0.309 | [+0.301, +0.319] |
| AOR | C3 - C2 | +0.15 | +0.160 | [+0.150, +0.170] |

Exclusion rules (failed instructed item; incomplete) applied correctly: **yes**

**G7: PASS**
