"""
Shared constants: canonical tool lists, anti-slop blacklists, tier metadata.
"""
from __future__ import annotations

# ── Canonical Claude Code tool list ──────────────────────────────────────────

CLAUDE_CODE_TOOLS: list[str] = [
    "Bash",
    "Read",
    "Edit",
    "Write",
    "Glob",
    "Grep",
    "Agent",
    "WebFetch",
    "WebSearch",
    "NotebookEdit",
    "TodoRead",
    "TodoWrite",
]

# Common tool subsets for permission presets
TOOLS_READONLY = ["Read", "Glob", "Grep", "Bash(git log *)", "Bash(git diff *)", "Bash(git status)"]
TOOLS_GIT_SAFE = ["Read", "Edit", "Write", "Glob", "Grep", "Bash(git *)"]
TOOLS_DATA_SCIENCE = [
    "Read", "Glob", "Grep", "NotebookEdit",
    "Bash(python *)", "Bash(jupyter *)", "Bash(dbt *)", "Bash(git *)",
]
TOOLS_FULL = ["Bash", "Read", "Edit", "Write", "Glob", "Grep", "WebFetch", "WebSearch"]

DANGEROUS_DENY = [
    "Bash(rm -rf *)",
    "Bash(git push --force *)",
    "Bash(git reset --hard *)",
    "Bash(DROP *)",
    "Bash(DELETE *)",
]

# ── Analytics anti-slop patterns ─────────────────────────────────────────────

ANALYTICS_ANTI_SLOP: list[dict] = [
    {
        "id": "correlation-causation",
        "name": "Correlation-causation leap",
        "description": "Observational correlation stated as causal. Requires experiment to establish causality.",
        "detection": r"correlat.*\b(cause|leads? to|drives?|results? in)\b",
    },
    {
        "id": "pie-chart-reflex",
        "name": "Pie chart reflex",
        "description": "Default to bar charts. Pie charts only valid for 2-3 parts of a whole where proportion > value.",
        "detection": r"\bpie\s+chart\b",
    },
    {
        "id": "rainbow-dashboard",
        "name": "Rainbow dashboard",
        "description": "No more than 3 colors. Color should encode meaning, not decorate.",
        "detection": r"color(?:ful|s)|rainbow|palette",
    },
    {
        "id": "vanity-metric",
        "name": "Vanity metric highlight",
        "description": "Show rates, not raw totals. 'Total users' is not interesting; 'active users' is.",
        "detection": r"\btotal\s+(?:users?|count|number)\b",
    },
    {
        "id": "missing-denominator",
        "name": "Missing denominator",
        "description": "Always show context: rates, baselines, comparisons. Absolute numbers without context mislead.",
        "detection": r"\b\d+\s+(?:tickets?|issues?|events?)\b(?!.*\bper\b|\brate\b|%)",
    },
    {
        "id": "unqualified-average",
        "name": "Unqualified average",
        "description": "Mean without median or distribution shape. Skewed distributions make mean misleading.",
        "detection": r"\baverage\b(?!.*(?:median|p50|percentile|std|deviation|distribution))",
    },
    {
        "id": "cherry-picked-range",
        "name": "Cherry-picked time range",
        "description": "Always show enough history to establish representative context.",
        "detection": r"last\s+(?:week|month|quarter)\b(?!.*(?:year|history|trend|previous))",
    },
    {
        "id": "p-value-parade",
        "name": "P-value parade",
        "description": "Report effect sizes and confidence intervals, not just p-values. Correct for multiple comparisons.",
        "detection": r"\bp[-–]value|statistically significant\b(?!.*effect size|confidence interval)",
    },
    {
        "id": "false-precision",
        "name": "False precision",
        "description": "Report to the precision your data supports. 4.2873% when noise is ±2% is false confidence.",
        "detection": r"\d+\.\d{3,}%",
    },
    {
        "id": "insight-free-summary",
        "name": "Insight-free summary",
        "description": "Every finding must answer: what would someone do differently? If nothing, cut it.",
        "detection": r"\bwas\s+\$[\d,]+\b.*\bup from\b|\bincreased\s+(?:by|to)\s+[\d,]+\b(?!.*because|therefore|which means)",
    },
    {
        "id": "spaghetti-chart",
        "name": "Spaghetti line chart",
        "description": "More than 3-4 lines: use small multiples or highlight one and gray the rest.",
        "detection": r"(?:8|9|10|eleven|twelve|\d{2,})\s+(?:lines?|series|metrics?)\s+(?:on|in)\s+(?:one|a\s+single|the\s+same)\s+chart",
    },
    {
        "id": "interesting-not-actionable",
        "name": "'Interesting' without 'actionable'",
        "description": "Before including a finding, answer: what would someone do differently? If nothing, cut it.",
        "detection": r"\binteresting\b(?!.*(?:because|therefore|which means|suggests|recommend|action|next step))",
    },
]

# ── Hook event names ──────────────────────────────────────────────────────────

HOOK_EVENTS: list[str] = [
    "PreToolUse",
    "PostToolUse",
    "Notification",
    "Stop",
    "SubagentStop",
]

# ── Memory types ──────────────────────────────────────────────────────────────

MEMORY_TYPES: list[str] = ["user", "feedback", "project", "reference"]

# ── Token budget thresholds ───────────────────────────────────────────────────

TOKEN_THRESHOLDS = {
    "lightweight_warn": 2000,
    "skill_warn": 3000,
    "skill_error": 8000,
    "effective_instruction_cap": 150,  # after Claude Code system prompt
    "instruction_warn": 100,
}
