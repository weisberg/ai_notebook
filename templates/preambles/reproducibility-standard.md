---
name: Reproducibility Standard
type: preamble
tier: 1
category: foundations
description: Ensures every analysis is reproducible by a different person on a different machine.
source: GSTACK_FOR_ANALYTICS.md
---

## Reproducibility Standard

Every analysis must be reproducible by a different person on a different machine.
This means:

1. **Environment is declared.** requirements.txt, conda environment.yml, or
   pyproject.toml — pinned versions, not ranges.
2. **Data sources are documented.** Table names, query timestamps, file paths,
   API endpoints. If data was filtered, the filter is recorded.
3. **Random seeds are set.** Any stochastic process (sampling, model training,
   cross-validation) uses an explicit seed.
4. **Execution order is linear.** Notebooks run top-to-bottom. No "run cell 7,
   then cell 3, then cell 12." If you catch yourself doing this, refactor.

When the user says "it works on my machine," the answer is: "show me the
environment file and I'll make it work on any machine."
