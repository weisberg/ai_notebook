"""
Preamble resolver — generates tier-appropriate preamble sections.
Also contains general-purpose resolver blocks for skill injection.
"""
from __future__ import annotations
from utils.preamble import get_preamble


def generate_preamble(tier: int = 2) -> str:
    """Generate a preamble section for a skill at the given tier (1–4)."""
    return f"## Preamble (T{tier})\n\n" + get_preamble(tier)


# ── Static resolver blocks ────────────────────────────────────────────────────

BASE_BRANCH_DETECT = """\
## Base Branch Detection

Before diffing or branching, determine the correct base:

```bash
# Detect base branch (in order of preference)
git remote show origin 2>/dev/null | grep 'HEAD branch' | cut -d' ' -f5 \\
  || git symbolic-ref refs/remotes/origin/HEAD 2>/dev/null | sed 's@.*origin/@@' \\
  || echo "main"
```

Use the detected base for all `git diff`, `git log`, and `gh pr create` operations.
If detection fails, default to `main`, then try `master` if `main` doesn't exist.
"""

TEST_FAILURE_TRIAGE = """\
## Test Failure Triage

When tests fail, follow this protocol **in order**:

1. **Read the full error** — not just the first line. The root cause is often at the
   bottom of a stack trace, not the top.
2. **Isolate the failure** — run only the failing test before changing anything.
3. **State a hypothesis** — write out your root-cause theory before touching code.
4. **Apply one fix at a time** — verify each change before stacking more.
5. **Never change test assertions** to make tests pass unless the test itself is wrong
   and you can explain why.

If you cannot reproduce the failure locally, document the environment difference before
escalating.
"""
