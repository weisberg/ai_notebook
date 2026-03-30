---
name: Preamble Tier Composition
type: reference
domain: general
description: How the preamble tier system composes sections — a layer cake where higher tiers include everything from lower tiers plus additional content.
source: GSTACK_TEMPLATE_SCRIPTS.md
---

## Tier system overview

The preamble is the most sophisticated resolver. It **composes** different sections
based on the skill's `preamble-tier` setting. Higher tiers include everything from
lower tiers:

```
Tier 1 (lightweight: browse, benchmark, setup)
+-- Session setup bash
+-- Upgrade check instructions
+-- Completeness intro ("Boil the Lake")
+-- Telemetry opt-in prompt
+-- Proactive behavior prompt
+-- Voice directive (trimmed — just tone rules)
+-- Contributor mode
+-- Completion status protocol

Tier 2 (mid-complexity: investigate, retro, canary, cso)
+-- Everything from Tier 1
+-- Voice directive (FULL — 2 pages)
+-- AskUserQuestion format standard
+-- Completeness Principle (effort tables, scoring guide)

Tier 3 (complex workflows: autoplan, codex, office-hours)
+-- Everything from Tier 2
+-- Repo Ownership (solo vs collaborative handling)
+-- Search Before Building (three-layer knowledge, eureka logging)

Tier 4 (mission-critical: ship, review, qa, design-review)
+-- Everything from Tier 3
+-- (TEST_FAILURE_TRIAGE is a separate placeholder, not in preamble)
```

## Composition logic

```python
def generate_preamble(ctx: TemplateContext) -> str:
    tier = ctx.preamble_tier or 4

    sections = [
        generate_preamble_bash(ctx),     # always
        generate_upgrade_check(ctx),      # always
        generate_lake_intro(),            # always
        generate_telemetry_prompt(ctx),   # always
        generate_proactive_prompt(ctx),   # always
        generate_voice_directive(tier),   # content varies by tier
    ]

    if tier >= 2:
        sections += [
            generate_ask_user_format(ctx),
            generate_completeness_section(),
        ]

    if tier >= 3:
        sections += [
            generate_repo_mode_section(),
            generate_search_before_building(ctx),
        ]

    sections += [
        generate_contributor_mode(),      # always
        generate_completion_status(),     # always
    ]

    return "\n\n".join(sections)
```

## Analytics tier system (adapted)

| Tier | Web gstack adds | Analytics gstack adds |
|------|-----------------|----------------------|
| T1 | Voice, completeness, session setup | Reproducibility standard, data quality reflex |
| T2 | + AskUserQuestion, Completeness Principle | + Statistical rigor, visualization standards |
| T3 | + Repo ownership, Search-before-building | + Stakeholder communication, uncertainty framing |
| T4 | + (test failure triage is separate) | + Data governance, lineage, PII, model cards |

## Token budget

After generating all files, the build prints a summary:

```
Token Budget (claude host)
============================
  ship              520 lines  ~12400 tokens
  autoplan          480 lines  ~11500 tokens
  cso               410 lines  ~10200 tokens
  investigate       150 lines   ~3800 tokens
  ...
----------------------------
  TOTAL            4200 lines  ~98000 tokens
```

Every token in a SKILL.md consumes context window space. The budget makes bloat visible.
