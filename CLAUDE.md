# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A Streamlit-based design studio for Claude Code plugins — think "Figma for Claude Code skills." Users compose, preview, validate, and package plugin artifacts (skills, rules, hooks, settings, MCP configs, memory files, CLAUDE.md sections) into distributable bundles. The app ships with starter templates, a component library, best-practices enforcement, a Jinja2 template engine, and marketplace-ready multi-host packaging.

## Development Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run ai_notebook.py
```

Dependencies: `streamlit>=1.55`, `PyYAML>=6.0`, `jinja2>=3.1`, `pandas>=2.0`.
No test suite or linter is configured.

## Architecture

### Entry point

`ai_notebook.py` — sets page config, initialises `st.session_state["plugin"]` (the canonical plugin model), keeps a backward-compat shim `st.session_state["artifacts"] = plugin["artifacts"]`, and wires all pages into `st.navigation()` with four groups.

### Plugin model

The single cross-page state object stored at `st.session_state["plugin"]`:

```python
{
  "name": str,
  "version": str,          # semver, e.g. "0.1.0"
  "author": str,
  "description": str,
  "tags": str,             # comma-separated
  "category": str,
  "artifacts": dict[str, str],  # key → content, e.g. "skills/review-pr.md" → "---\n..."
}
```

Artifact keys are canonical paths relative to `.claude/`:
- `skills/<name>.md` → `.claude/commands/<name>.md`
- `rules/<name>.md` → `.claude/rules/<name>.md`
- `hooks/<name>.sh` → `.claude/hooks/<name>.sh`
- `memory/<name>.md` → `.claude/memory/<name>.md`
- `settings.json` → `.claude/settings.json`
- `CLAUDE.md` → project `CLAUDE.md`

### Navigation groups

| Group | Pages |
|-------|-------|
| Plugin | Workspace, Package Builder |
| Builders | Skill, Rule, Hook Script, CLAUDE.md, Memory, Settings, MCP Server, System Prompt |
| Library | Components, Skill Reference |
| Tools | Preview, Export ZIP |

### Pages (`pages/`)

| File | Purpose |
|------|---------|
| `workspace.py` | Dashboard: template gallery, import panel (ZIP/JSON), artifact grid with token budget bars, validation summary |
| `package_builder.py` | Manifest → README → install script → multi-host ZIP export; version history + changelog generator; domain packs |
| `3_Skill.py` | Skill builder with section editor, preamble tier picker, Import tab, Advanced tab (Jinja2 + freshness check) |
| `rule.py` | Rule builder: scope toggle, glob quick-add chips, inline validation |
| `hook.py` | Hook builder + simulator (runs script in subprocess with mock env vars, shows exit code interpretation) |
| `component_library.py` | Preamble tiers, hook templates (auto-wired), permission presets, rule templates, CLAUDE.md migration advisor |
| `skill_library.py` | Reference catalog from `templates/skills/`, resolver reference table |
| `plugin_preview.py` | Installed-files tree, rules load map (glob matching), token budget dashboard, permission matrix, wiring validation report |
| `1_CLAUDE_md.py` | CLAUDE.md section builder |
| `2_System_Prompt.py` | System prompt builder |
| `4_Memory.py` | Memory file builder (maintains MEMORY.md index) |
| `5_Settings.py` | Settings.json builder |
| `6_MCP_Server.py` | MCP server config builder |
| `7_Export.py` | Simple ZIP of all staged artifacts |

### Utils (`utils/`)

| Module | Purpose |
|--------|---------|
| `validation.py` | Structural validators for skills, rules, settings, memory, plugins. `validate_artifact(key, content)` router. `parse_frontmatter(content)` YAML splitter. |
| `best_practices.py` | Opinionated warnings beyond validation: completion criteria, Bash-without-hook, rule budget, hook exit-code, analytics anti-slop. `get_best_practice_warnings(key, content, plugin)`. |
| `wiring.py` | Cross-artifact checks: permission alignment, hook wiring, memory index, duplicate hook matchers, rule budget overflow, rule overlap, MCP deps, manifest completeness. `run_wiring_checks(plugin)` → `list[CheckResult]`. `matching_rules(file_path, artifacts)` for rules load map. |
| `preamble.py` | T1–T4 preamble tier system. `get_preamble(tier)` returns assembled Markdown. 9 composable sections. |
| `library.py` | `StarterTemplate` dataclass, `STARTERS` list (6 templates), `COMMON_GLOB_PATTERNS`, `PERMISSION_PRESETS`. |
| `parsing.py` | Import parsers: `parse_zip(bytes)`, `parse_flat_files(dict)`, `detect_artifact_key(path)`, `merge_into_plugin(existing, imported, strategy)`. Handles ZIP archives and JSON plugin manifests. |
| `engine.py` | Jinja2 template engine. `SkillContext` dataclass, `render_skill(template, ctx)`, `extract_placeholders(template)`. Graceful no-jinja2 fallback. |
| `packaging.py` | `build_manifest`, `build_readme`, `build_install_script`, `build_bundle(plugin, host)`. `transform_for_host(artifacts, host)` for claude_code / cursor / codex targets. |
| `export.py` | `to_download_bytes(text)`, `build_zip(artifacts)` — used by the legacy Export page. |
| `templates.py` | Original `str.format()` templates for v0.1 builders (CLAUDE.md, system prompt, memory, settings, MCP). |
| `resolvers/` | Sub-package: `constants.py` (tool lists, anti-slop patterns), `preamble.py` (static blocks), `analytics.py` (6 data-science blocks), `__init__.py` (registry + `resolve(name, tier)`). |

### Templates (`templates/`)

Source files for the Skill Library browser. Not loaded at runtime except by `skill_library.py`.

```
templates/
  skills/        15 skill .md files (eda, experiment, validate-sql, privacy-audit, …)
  rules/         7 rule .md files
  hooks/         3 hook .sh files
  preambles/     6 preamble .md files
  tools/         2 tool .md files (probe, chart)
  reference/     5 architecture .md files
  anti-slop-analytics.md
```

## Key Conventions

- **Session state**: `st.session_state["plugin"]` is the source of truth. `st.session_state["artifacts"]` is a live reference to `plugin["artifacts"]` — kept in sync by every page on load (`st.session_state["artifacts"] = st.session_state["plugin"]["artifacts"]`).

- **Builder page pattern**: each builder page (1) ensures the plugin shim is set, (2) renders a two-column layout (form | preview), (3) shows inline validation warnings, (4) provides a download button, and (5) offers a "Stage to plugin" button that writes to `plugin["artifacts"]`.

- **Artifact keys are paths**: the dict key encodes both the artifact type and filename. Parsers, validators, and the install script all key off the prefix (`skills/`, `rules/`, etc.). Never store artifacts with bare filenames.

- **Validators vs best practices**: `utils/validation.py` checks structural correctness (missing required fields, malformed frontmatter). `utils/best_practices.py` adds opinionated usage guidance (completion criteria, token budget, analytics anti-slop). Both are called in builder previews; only `validation.py` is called by `validate_plugin()` in the workspace.

- **Wiring checks**: `utils/wiring.py` runs cross-artifact analysis (does skill A request a tool that settings.json denies?). These run in Plugin Preview and Package Builder pre-flight, not on individual artifact save.

- **Freshness tracking** (Skill Builder → Advanced tab): a SHA-256 hash of `template_body + SkillContext.to_dict()` is stored at stage time in `st.session_state["skill_render_hashes"][artifact_key]`. On re-render, if the hash differs the UI shows a stale warning.

- **Version history**: stored in `st.session_state["version_history"]` as `list[{version, timestamp, artifacts: dict, changelog: str}]`. Snapshots are created by the bump-version buttons in Package Builder.

- **Multi-host transforms**: `packaging.transform_for_host(artifacts, host)` remaps artifact keys and strips Claude-specific metadata for `cursor` (→ `.cursor/rules/`) and `codex` (→ `.agents/`, rules merged, hooks converted to prose).
