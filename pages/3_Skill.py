"""
Builder: Claude Code Skill
v0.3+: section editor with preamble tier picker
v0.4+: Import mode and Advanced (Jinja2 template engine) tab
"""
from __future__ import annotations

import streamlit as st
from utils.export import to_download_bytes
from utils.validation import validate_skill
from utils.best_practices import check_skill
from utils.preamble import list_tiers, get_preamble
from utils.engine import (
    SkillContext, render_skill, jinja2_available,
    PLATFORM_OPTIONS, LANGUAGE_OPTIONS, FRAMEWORK_OPTIONS, TEST_RUNNER_OPTIONS,
)

st.title("Skill Builder")
st.caption(
    "Skills are Markdown files stored in `.claude/commands/` (project) or "
    "`~/.claude/commands/` (user-global). Invoked as slash commands, e.g. `/my-skill`."
)

# ── Plugin state shim ─────────────────────────────────────────────────────────

if "plugin" not in st.session_state:
    st.session_state["plugin"] = {"name": "", "version": "0.1.0", "author": "",
                                   "description": "", "tags": "", "category": "General",
                                   "artifacts": {}}
st.session_state["artifacts"] = st.session_state["plugin"]["artifacts"]

# ── Top-level tabs ────────────────────────────────────────────────────────────

tab_build, tab_import, tab_advanced = st.tabs(["Build", "Import", "Advanced (Template Engine)"])


# ══════════════════════════════════════════════════════════════════════════════
# Tab: Build
# ══════════════════════════════════════════════════════════════════════════════

with tab_build:
    col_form, col_preview = st.columns([1, 1], gap="large")

    with col_form:
        skill_name = st.text_input("Skill filename (no extension)", placeholder="review-pr",
                                    key="build_skill_name")
        description = st.text_area(
            "Description (shown in `/help`)",
            height=68,
            placeholder="Review a GitHub PR: fetch the diff, summarize changes, flag potential issues.",
            key="build_description",
        )

        # Allowed tools
        allowed_tools_raw = st.text_input(
            "Allowed tools (comma-separated, leave blank for unrestricted)",
            placeholder="Bash, Read, Glob, Grep",
            key="build_allowed_tools",
        )

        st.markdown("---")
        st.markdown("**Section mode** — build the skill body from structured sections")

        use_sections = st.toggle("Use section editor", value=False, key="build_use_sections")

        if use_sections:
            # Preamble tier
            tiers = list_tiers()
            tier_options = ["None (no preamble)"] + [desc for _, desc, _ in tiers]
            tier_choice = st.selectbox("Preamble tier", tier_options, key="build_tier")

            iron_law = st.text_area(
                "Iron Law (non-negotiable constraint)",
                height=68,
                placeholder="NO FIXES WITHOUT ROOT CAUSE INVESTIGATION FIRST.",
                key="build_iron_law",
            )
            phases = st.text_area(
                "Phases / Steps",
                height=160,
                placeholder=(
                    "## Phase 1: Understand\n\n"
                    "1. Read the problem description\n"
                    "2. Identify the scope\n\n"
                    "## Phase 2: Execute\n\n"
                    "3. Apply the fix\n"
                    "4. Verify it works"
                ),
                key="build_phases",
            )
            safety_checks = st.text_area(
                "Safety Checks (optional)",
                height=80,
                placeholder="Before editing: confirm file is version-controlled.",
                key="build_safety",
            )
            completion_criteria = st.text_area(
                "Completion Criteria",
                height=80,
                placeholder="Task is complete when all tests pass and PR is created.",
                key="build_completion",
            )
            anti_patterns = st.text_area(
                "Anti-patterns (optional)",
                height=80,
                placeholder="Do not apply fixes without understanding root cause.",
                key="build_anti",
            )

            # Assemble body from sections
            body_parts: list[str] = []

            if tier_choice != "None (no preamble)":
                tier_num = tiers[tier_options.index(tier_choice) - 1][0]
                body_parts.append(get_preamble(tier_num))

            if iron_law.strip():
                body_parts.append(f"**{iron_law.strip()}**\n")

            if phases.strip():
                body_parts.append(phases.strip())

            if safety_checks.strip():
                body_parts.append(f"## Safety Checks\n\n{safety_checks.strip()}")

            if completion_criteria.strip():
                body_parts.append(f"## Completion Criteria\n\n{completion_criteria.strip()}")

            if anti_patterns.strip():
                body_parts.append(f"## Anti-patterns\n\n{anti_patterns.strip()}")

            assembled_body = "\n\n".join(body_parts) or "<skill body>"
        else:
            assembled_body = st.text_area(
                "Skill body",
                height=350,
                placeholder=(
                    "You have been asked to review a pull request.\n\n"
                    "1. Run `gh pr view $ARGUMENTS --json title,body,files` to get the PR.\n"
                    "2. Read each changed file.\n"
                    "3. Summarize what changed and why.\n"
                    "4. List any concerns or required follow-ups.\n"
                ),
                key="build_body",
            )

    # Build output
    fm_lines: list[str] = [f"description: {description or '<description>'}"]
    if allowed_tools_raw.strip():
        tools = [t.strip() for t in allowed_tools_raw.split(",") if t.strip()]
        tools_yaml = "\n".join(f"  - {t}" for t in tools)
        fm_lines.append(f"allowed-tools:\n{tools_yaml}")

    build_output = f"---\n{chr(10).join(fm_lines)}\n---\n\n{assembled_body}\n"

    with col_preview:
        st.subheader("Preview")

        # Validation + best practices
        val_warnings = validate_skill(build_output)
        bp_warnings = check_skill(build_output)
        all_warnings = val_warnings + bp_warnings
        if all_warnings:
            with st.expander(f"Warnings ({len(all_warnings)})", expanded=len(all_warnings) > 0):
                for w in all_warnings:
                    st.warning(w)

        # Token estimate
        tokens = len(build_output) // 4
        color = "green" if tokens < 2000 else "orange" if tokens < 8000 else "red"
        st.markdown(
            f"<small style='color:{color}'>~{tokens:,} tokens</small>",
            unsafe_allow_html=True,
        )

        st.code(build_output, language="markdown")

        safe_name = (skill_name or "skill").lower().replace(" ", "-")
        filename = f"{safe_name}.md"

        col_dl, col_stage = st.columns(2)
        with col_dl:
            st.download_button(
                label="Download",
                data=to_download_bytes(build_output),
                file_name=filename,
                mime="text/markdown",
            )
        with col_stage:
            if st.button("Stage to plugin", type="primary", key="build_stage"):
                key = f"skills/{filename}"
                st.session_state["plugin"]["artifacts"][key] = build_output
                st.success(f"Staged as `{key}`.")


# ══════════════════════════════════════════════════════════════════════════════
# Tab: Import
# ══════════════════════════════════════════════════════════════════════════════

with tab_import:
    st.markdown(
        "Paste an existing skill `.md` file below — the parser will split the frontmatter "
        "and pre-populate the Build tab fields. You can also load a skill from the "
        "**Skill Library** using the 'Duplicate' button."
    )

    # Check if a skill was loaded from the library
    if st.session_state.get("skill_import_content"):
        st.info(
            f"Skill `/{st.session_state.get('skill_import_slug', '')}` loaded from the library. "
            "Click **Parse** to import it into the Build tab."
        )
        import_raw = st.text_area(
            "Skill content",
            value=st.session_state["skill_import_content"],
            height=300,
            key="import_text",
        )
    else:
        import_raw = st.text_area(
            "Paste skill content",
            height=300,
            placeholder="---\ndescription: My skill\nallowed-tools:\n  - Bash\n---\n\nSkill body here.",
            key="import_text",
        )

    if st.button("Parse & load into Build tab", type="primary") and import_raw.strip():
        from utils.validation import parse_frontmatter as _pfm
        fm, body = _pfm(import_raw)

        # Extract allowed-tools
        raw_tools = fm.get("allowed-tools") or fm.get("allowed_tools") or []
        tools_str = ", ".join(str(t) for t in raw_tools)

        # Clear lib import state
        if "skill_import_content" in st.session_state:
            del st.session_state["skill_import_content"]
        if "skill_import_slug" in st.session_state:
            del st.session_state["skill_import_slug"]

        # Populate Build tab fields via session state
        desc = str(fm.get("description", "")).strip()
        fname_guess = desc.lower()[:20].replace(" ", "-").rstrip("-") if desc else "imported-skill"

        st.session_state["build_skill_name"] = fname_guess
        st.session_state["build_description"] = desc
        st.session_state["build_allowed_tools"] = tools_str
        st.session_state["build_body"] = body
        st.session_state["build_use_sections"] = False

        st.success("Parsed! Switch to the **Build** tab to edit and stage.")
        st.rerun()

    # Show current staged skills for quick reference
    staged_skills = {
        k: v for k, v in st.session_state["plugin"]["artifacts"].items()
        if k.startswith("skills/")
    }
    if staged_skills:
        st.markdown("---")
        st.markdown("**Staged skills in this plugin:**")
        for k in staged_skills:
            st.markdown(f"- `{k}`")


# ══════════════════════════════════════════════════════════════════════════════
# Tab: Advanced — Jinja2 template engine
# ══════════════════════════════════════════════════════════════════════════════

with tab_advanced:
    if not jinja2_available():
        st.warning(
            "`jinja2` is not installed — run `pip install jinja2` to enable the template engine."
        )
    else:
        st.markdown(
            "Write a skill body with Jinja2 syntax — conditional content, loops, and resolver "
            "tokens. Set the `SkillContext` fields below and see the rendered output live."
        )

    col_tpl, col_ctx = st.columns([3, 2])

    with col_ctx:
        st.subheader("SkillContext")
        adv_name = st.text_input("Skill name", placeholder="my-skill", key="adv_name")
        adv_tier = st.selectbox(
            "Preamble tier",
            [1, 2, 3, 4],
            index=1,
            format_func=lambda t: f"T{t}",
            key="adv_tier",
        )
        adv_platform = st.selectbox("Platform", PLATFORM_OPTIONS, key="adv_platform")
        adv_language = st.selectbox("Language", LANGUAGE_OPTIONS, key="adv_language")
        adv_framework = st.selectbox("Framework", FRAMEWORK_OPTIONS, key="adv_framework")
        adv_test_runner = st.selectbox("Test runner", TEST_RUNNER_OPTIONS, key="adv_test_runner")
        adv_anti_slop = st.toggle("Include analytics anti-slop", key="adv_anti_slop")

        st.markdown("---")
        st.markdown("**Available tokens:**")
        st.markdown(
            "- `{{ platform }}`, `{{ language }}`, `{{ framework }}`\n"
            "- `{{ test_runner }}`, `{{ skill_name }}`\n"
            "- `{{ PREAMBLE }}` — injects the selected tier\n"
            "- `{% if platform == 'snowflake' %}...{% endif %}`"
        )

    with col_tpl:
        st.subheader("Template body")
        adv_template = st.text_area(
            "Template",
            height=320,
            placeholder=(
                "{{ PREAMBLE }}\n\n"
                "Analyze the {{ platform }} database described in $ARGUMENTS.\n\n"
                "{% if platform == 'snowflake' %}\n"
                "Use `SHOW TABLES IN SCHEMA` to discover the schema.\n"
                "{% elif platform == 'bigquery' %}\n"
                "Query `INFORMATION_SCHEMA.TABLES` for schema discovery.\n"
                "{% else %}\n"
                "Use the appropriate schema introspection query for {{ platform }}.\n"
                "{% endif %}\n\n"
                "Language: {{ language }}. Test runner: {{ test_runner }}."
            ),
            key="adv_template",
        )

    ctx = SkillContext(
        skill_name=adv_name,
        preamble_tier=adv_tier,
        platform=adv_platform,
        language=adv_language,
        framework=adv_framework,
        test_runner=adv_test_runner,
        include_anti_slop=adv_anti_slop,
    )

    rendered_body, render_errors = render_skill(adv_template, ctx)

    if render_errors:
        for err in render_errors:
            st.error(err)

    adv_description = st.text_input(
        "Description (frontmatter)",
        placeholder="Analyze a database schema",
        key="adv_desc",
    )

    adv_output = f"---\ndescription: {adv_description or '<description>'}\n---\n\n{rendered_body}\n"

    # ── Freshness check ───────────────────────────────────────────────────────
    import hashlib as _hashlib, json as _json

    def _render_hash(template: str, context: SkillContext) -> str:
        payload = template + _json.dumps(context.to_dict(), sort_keys=True)
        return _hashlib.sha256(payload.encode()).hexdigest()[:12]

    adv_safe_name = (adv_name or "skill").lower().replace(" ", "-")
    staged_key = f"skills/{adv_safe_name}.md"
    current_hash = _render_hash(adv_template, ctx)
    stored_hashes: dict = st.session_state.setdefault("skill_render_hashes", {})
    staged_hash = stored_hashes.get(staged_key)

    if staged_hash and staged_hash != current_hash:
        st.warning(
            f"⚠️ **Stale** — the template or context has changed since `{staged_key}` "
            "was last staged. Re-stage to update."
        )
    elif staged_hash and staged_hash == current_hash:
        st.success(f"✅ `{staged_key}` is up-to-date with the current template and context.")
    # (no message if never staged)

    st.subheader("Rendered output")
    st.code(adv_output, language="markdown")

    col_bake, col_stage_adv = st.columns(2)
    with col_bake:
        if st.button("Bake (switch to static)", help="Renders template and switches to Build tab"):
            st.session_state["build_body"] = rendered_body
            st.session_state["build_description"] = adv_description
            st.session_state["build_skill_name"] = adv_name or "my-skill"
            st.session_state["build_use_sections"] = False
            st.success("Baked! Switch to the **Build** tab to review and stage.")

    with col_stage_adv:
        if st.button("Stage rendered skill", type="primary"):
            st.session_state["plugin"]["artifacts"][staged_key] = adv_output
            stored_hashes[staged_key] = current_hash
            st.success(f"Staged as `{staged_key}`.")
