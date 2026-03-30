---
name: Model Deployment Gate
type: hook
event: PreToolUse
matcher: Bash
description: Prevents model deployment commands unless a model card exists and evaluation metrics are documented.
source: GSTACK_FOR_ANALYTICS.md
---

## Purpose
Reject model deployment commands unless proper documentation exists.

## Blocked commands (without model card)
- `mlflow models serve`
- `sagemaker deploy`
- `vertex ai deploy`
- `bentoml serve`

## Required before deployment
- A model card file exists (MODEL_CARD.md or model_card.md)
- Evaluation metrics are documented in the model card
- Intended use and limitations are stated

## Script template

```bash
#!/usr/bin/env bash
# model-deploy-gate.sh — PreToolUse hook for Bash
# Blocks model deployment unless a model card exists.

INPUT="$CLAUDE_TOOL_INPUT"

# Check if this is a model deployment command
if echo "$INPUT" | grep -iE '(mlflow models serve|sagemaker deploy|vertex ai deploy|bentoml serve)' > /dev/null 2>&1; then
    # Look for a model card in the current directory tree
    MODEL_CARD=$(find . -maxdepth 3 -iname 'model_card*' -o -iname 'MODEL_CARD*' 2>/dev/null | head -1)

    if [ -z "$MODEL_CARD" ]; then
        echo "BLOCKED: No model card found." >&2
        echo "Create a MODEL_CARD.md before deploying. Use /model-card to generate one." >&2
        exit 2
    fi

    # Check that the model card has minimum required sections
    if ! grep -qi 'intended use\|performance\|limitations' "$MODEL_CARD" 2>/dev/null; then
        echo "BLOCKED: Model card exists but is incomplete." >&2
        echo "Ensure it documents: intended use, performance metrics, and limitations." >&2
        exit 2
    fi
fi

exit 0
```
