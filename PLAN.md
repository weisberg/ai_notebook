# PLAN.md — Claude Code Plugin Studio

## Product Vision

A design studio for Claude Code plugins — like Figma for skills. Users compose, preview, and package plugin artifacts into distributable marketplace bundles. The studio provides starter templates, a component library, best-practices enforcement, and multi-host packaging.

---

## Status: v0.6 complete (all planned versions shipped)

---

## Full Artifact Taxonomy

Claude Code plugins are composed of:

| Artifact | Location | Purpose |
|----------|----------|---------|
| Skill | `.claude/commands/*.md` | Slash commands (`/review-pr`, `/eda`) |
| Rule | `.claude/rules/*.md` | Always-loaded or path-scoped instructions |
| Hook | `.claude/hooks/*.sh` | PreToolUse / PostToolUse / Stop / Notification / SubagentStop scripts |
| Settings | `.claude/settings.json` | Permissions allow/deny, hook wiring |
| Memory | `.claude/memory/*.md` | User/feedback/project/reference memory files |
| CLAUDE.md | `CLAUDE.md` | Project-level guidance (overview, build commands) |
| MCP config | `.mcp.json` | MCP server declarations |
| System prompt | `.claude/system_prompt.md` | Custom system prompt override |

---

## Figma Analogy

| Figma | Plugin Studio |
|-------|--------------|
| Canvas | Plugin Workspace |
| Component library | Preamble tiers, hook templates, permission presets, rule templates |
| Frames / artboards | Individual builder pages |
| Auto-layout | Section editor (Iron Law → Phases → Completion Criteria) |
| Prototype preview | Plugin Preview (rules load map, permission matrix, token budget) |
| Export | Package Builder (manifest, README, install.sh, ZIP, multi-host) |
| Templates | Starter templates + domain packs |

---

## Design Principles

1. **Composable over monolithic** — small focused files over one giant CLAUDE.md
2. **Validation at every layer** — structural (validation.py), opinionated (best_practices.py), cross-artifact (wiring.py)
3. **Token budget awareness** — every artifact shows its cost; the studio enforces the ~150 instruction cap
4. **Path-scoped by default** — unconditional rules are a deliberate choice, not the default
5. **Marketplace-ready output** — every plugin produces manifest, README, install script, and multi-host bundle

---

## Shipped Versions

### ✅ v0.1 — Core Builders (original)

Seven builder pages: CLAUDE.md, System Prompt, Skill, Memory, Settings, MCP Server, Export.
Simple `st.session_state["artifacts"]` flat dict. No plugin model.

### ✅ v0.2 — Plugin Workspace

- Plugin project model: `{name, version, author, description, tags, category, artifacts}`
- `pages/workspace.py` — template gallery (6 starters), artifact grid, per-artifact validation, plugin-level validation, reset
- `pages/rule.py` — Rules Builder: scope toggle (unconditional / path-scoped), glob quick-add chips, inline validation
- `utils/library.py` — `StarterTemplate` dataclass, `STARTERS`, `COMMON_GLOB_PATTERNS`, `PERMISSION_PRESETS`
- `utils/validation.py` — `validate_skill`, `validate_rule`, `validate_settings`, `validate_memory`, `validate_plugin`, `validate_artifact` router, `parse_frontmatter`
- `st.navigation()` with Plugin / Builders groups
- Backward-compat shim: `st.session_state["artifacts"]` mirrors `plugin["artifacts"]`

### ✅ v0.3 — Component Library & Best Practices

- `utils/preamble.py` — T1–T4 tier system; 9 composable sections (Voice, Completion, Proactive, Ask-User, Completeness Rubric, Repo Ownership, Search-Before-Build, Test Triage, Adversarial Review)
- `utils/best_practices.py` — opinionated warnings: completion criteria, unrestricted tools, Bash-without-hook, phase structure, hook exit-code quality, rule path quality, instruction budget, analytics anti-slop
- `pages/component_library.py` — 5 tabs: Preamble Tiers, Hook Templates (6, auto-wired into settings.json), Permission Presets (4), Rule Templates (7), CLAUDE.md Migration Advisor
- `pages/3_Skill.py` updated — section editor mode: preamble tier picker, Iron Law, Phases, Safety Checks, Completion Criteria, Anti-patterns
- Navigation: Library group added (Components, Skill Reference)

### ✅ v0.4 — The Skill Forge

- `utils/resolvers/` — 4-file package: `constants.py` (tool lists, anti-slop patterns, thresholds), `preamble.py` (tier generator + BASE_BRANCH_DETECT, TEST_FAILURE_TRIAGE), `analytics.py` (6 blocks: Reproducibility, Data Quality Reflex, Statistical Rigor, Visualization Standards, Stakeholder Communication, Data Governance), `__init__.py` (registry + `resolve()`)
- `utils/engine.py` — `SkillContext` dataclass, Jinja2 `render_skill()` with `{{ PREAMBLE }}` injection, `extract_placeholders()`, graceful fallback
- `pages/skill_library.py` — reference catalog from `templates/skills/`; category filter + search; token cost; "Duplicate" → loads into Import tab; resolver reference table
- `pages/3_Skill.py` updated — Import tab (parse existing skills, library integration); Advanced tab (SkillContext form + live render + "Bake to static")
- `requirements.txt` — added `jinja2>=3.1`, `pandas>=2.0`

### ✅ v0.5 — Preview & Validation

- `utils/wiring.py` — 8 cross-artifact checks: permission alignment, hook wiring, memory index sync, duplicate hook matchers, rule instruction budget (~150 cap), rule pattern overlap, MCP dependencies, manifest completeness. `matching_rules(file_path, artifacts)` for glob-based rules load map.
- `pages/plugin_preview.py` — 5 tabs: Installed Files tree, Rules Load Map (live glob matching), Token Budget (per-artifact costs, context-window bar, instruction cap bar), Permission Matrix (skill × tool ✅/🚫/⬜), Validation Report (health score + per-check pass/warn/fail with fix guidance)
- `pages/hook.py` — Hook builder: event picker, matcher, starter scripts, auto-wiring into settings.json. Simulator tab: run hook in subprocess with mock `CLAUDE_TOOL_NAME`/`CLAUDE_TOOL_INPUT`/`CLAUDE_TOOL_OUTPUT`, show exit code interpretation (0=allow, 1=warn, 2=block)
- Navigation: Tools group added (Preview, Export ZIP)

### ✅ v0.6 — Packaging & Distribution

- `utils/packaging.py` — `build_manifest`, `build_readme` (full marketplace README), `build_install_script` (handles all artifact types, settings merge, CLAUDE.md append with dedup), `transform_for_host` (claude_code / cursor / codex), `build_bundle` (ZIP with all generated files)
- `pages/package_builder.py` — 6 tabs:
  - Manifest: editable JSON preview, stage/download
  - README: auto-generated + live Markdown preview, stage/download
  - Install Script: editable bash + "what this does" explanation
  - Export Bundle: host selector (Claude Code / Cursor / Codex), bundle contents preview, ZIP download
  - Version History: bump major/minor/patch (snapshots artifacts), changelog note, `CHANGELOG.md` generator with added/changed/removed diff, snapshot history table
  - Domain Packs: 4 pre-built configurations (Analytics, Security, Documentation, Code Quality) that load a complete plugin
- Navigation: Package Builder replaces Export in Plugin group

### ✅ v0.6.1 — Import & Freshness (finishing pass)

- `utils/parsing.py` — `detect_artifact_key(path)` (maps `.claude/commands/x.md` → `skills/x.md`), `parse_zip(bytes)`, `parse_flat_files(dict)`, `parse_manifest_file`, `parse_claude_md`, `merge_into_plugin(existing, imported, strategy)` (overlay / fill / replace), `import_summary`
- `pages/workspace.py` updated — empty state "Import existing plugin" tab (ZIP upload or paste JSON); active state "📥 Import / merge plugin" button with merge strategy selector; token budget bars on every artifact card (thin 4px color-coded bar); conditional vs always-loaded label per artifact
- `pages/3_Skill.py` updated — freshness check: SHA-256 hash of `(template_body + SkillContext)` stored at stage time; stale warning if context/template changed since last stage
- `pages/package_builder.py` updated — version management tab complete with bump buttons, changelog notes, and full CHANGELOG.md generator

---

## Next Phase: v0.7 — Marketplace & Sharing

These features are unbuilt. Prioritise based on what users need next.

### v0.7 — Distribution & Discovery

**Publish to gist / GitHub**
- "Publish" button in Package Builder → creates a GitHub Gist or repo via `gh` CLI
- Plugin URL returned for sharing
- One-line installer: `bash <(curl -sL <url>/install.sh)`

**Plugin import from URL**
- Accept GitHub Gist URL, raw ZIP URL, or `anthropic-plugins://` deep link
- `utils/parsing.py` already has `parse_zip` — just needs a URL fetch layer

**Marketplace index** (local, file-based)
- `~/.claude/marketplace/index.json` listing installed plugins with version + source
- Workspace shows "installed" badge for plugins already in `.claude/`
- Uninstall: remove staged artifacts from `.claude/`

**Plugin diff view**
- Side-by-side diff of any two version snapshots
- Highlighted changed lines within artifact content (not just which files changed)

---

### v0.8 — Collaboration & Templates

**Template authoring mode**
- Mark any plugin as a template; parameterise with `{{ variable }}` tokens
- Template registry stored in `templates/user/`
- "Instantiate template" flow similar to current starter gallery

**Export as gstack resolver**
- Generate `utils/resolvers/<domain>.py` from staged skill + preamble content
- Closes the loop: studio → resolver library → skill forge → studio

**CLAUDE.md live linter**
- Paste or load an existing CLAUDE.md
- Real-time issue list: duplicate sections, missing build commands, oversized unconditional rules
- One-click "Extract to rules" for flagged sections (extends existing migration advisor)

---

### v0.9 — IDE Integration

**VS Code extension stub**
- Read `.claude/` from workspace root, surface plugin in VS Code sidebar
- "Stage to active plugin" context menu on `.md` files
- Opens the Streamlit studio at the current plugin

**Claude Code hooks as CI checks**
- Export hook scripts as GitHub Actions workflow steps
- `bash-safety` → `pre-commit` hook
- `pii-scan` → CI job that scans PR diff

---

## Architecture Notes

### Adding a new builder page

1. Create `pages/<name>.py`
2. Add the plugin state shim at the top: `st.session_state["artifacts"] = st.session_state["plugin"]["artifacts"]`
3. Render two-column layout: form on left, `st.code(output, language="markdown")` on right
4. Add inline `validate_artifact(key, content)` + `get_best_practice_warnings(key, content)` warnings
5. Stage button: `plugin["artifacts"][key] = output`
6. Add `st.Page(...)` to the appropriate navigation group in `ai_notebook.py`

### Adding a new validator

- Structural check → add to `utils/validation.py` and call from `validate_artifact`
- Opinionated check → add to `utils/best_practices.py` and call from `get_best_practice_warnings`
- Cross-artifact check → add to `utils/wiring.py` and register in `run_wiring_checks`

### Adding a new resolver block

1. Add the Markdown string to `utils/resolvers/analytics.py` (or a new domain file)
2. Import and register in `utils/resolvers/__init__.py` `RESOLVER_REGISTRY` and `RESOLVER_DESCRIPTIONS`
3. It will automatically appear in the Skill Library resolver reference table

### Adding a new starter template

Add a `StarterTemplate` entry to `STARTERS` in `utils/library.py` with inline artifact content.
It will automatically appear in the Workspace template gallery and the Domain Packs tab.
