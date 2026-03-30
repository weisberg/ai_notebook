---
name: Resolver Pattern
type: reference
domain: general
description: How resolver functions map placeholder names to content generators, including the TemplateContext object and the resolver registry.
source: GSTACK_TEMPLATE_SCRIPTS.md
---

## Resolver registry

A dictionary mapping placeholder names to content-generating functions:

```python
RESOLVERS: dict[str, Callable[[TemplateContext], str]] = {
    "PREAMBLE":                generate_preamble,
    "BASE_BRANCH_DETECT":      generate_base_branch_detect,
    "TEST_FAILURE_TRIAGE":     generate_test_failure_triage,
    "DESIGN_METHODOLOGY":      generate_design_methodology,
    "COMMAND_REFERENCE":       generate_command_reference,
    # ...
}
```

Each function takes a `TemplateContext` and returns a Markdown string.

## TemplateContext

```python
@dataclass
class TemplateContext:
    skill_name: str            # e.g., "ship", "investigate"
    tmpl_path: str             # filesystem path to the .tmpl file
    benefits_from: list[str]   # prerequisite skills
    host: str                  # "claude" or "codex"
    paths: HostPaths           # filesystem paths for the target host
    preamble_tier: int         # 1-4, controls which preamble sections appear
```

## Analytics TemplateContext (extended)

```python
@dataclass
class AnalyticsTemplateContext(TemplateContext):
    platform: str              # snowflake | bigquery | postgres | duckdb
    orchestrator: str          # airflow | dagster | prefect | none
    notebook_runtime: str      # jupyter | colab | databricks | hex
    bi_tool: str               # looker | tableau | metabase | streamlit | none
    ml_framework: str          # sklearn | pytorch | xgboost | none
```

## Resolver organization

| Module | Generates | Key functions |
|--------|-----------|---------------|
| preamble | Shared preamble, voice, philosophy | `generate_preamble`, `generate_test_failure_triage` |
| browse | Browser CLI reference, snapshot flags | `generate_command_reference`, `generate_snapshot_flags` |
| design | Design methodology, AI slop detection | `generate_design_methodology`, `generate_design_hard_rules` |
| review | Review dashboards, adversarial steps | `generate_review_dashboard`, `generate_adversarial_step` |
| testing | Test bootstrap, coverage audits | `generate_test_bootstrap`, `generate_test_coverage_audit` |
| utility | Base branch detect, deploy bootstrap | `generate_base_branch_detect`, `generate_deploy_bootstrap` |
| constants | Shared arrays (slop blacklist, litmus checks) | Exported data, not functions |

## Source code as documentation

The most powerful pattern: resolvers that **import live source code** to generate docs.

```python
# The command registry in browse/src/commands.py is the source of truth.
# The resolver imports it and transforms it into a Markdown table.
# Add a command to the registry → docs update automatically.

def generate_command_reference(ctx: TemplateContext) -> str:
    from browse.commands import COMMAND_DESCRIPTIONS
    # Group by category, render as Markdown tables
    ...
```
