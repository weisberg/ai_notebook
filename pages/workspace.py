"""
Plugin Workspace — the main dashboard.
Shows the active plugin, all staged artifacts, and validation summary.
Supports importing existing plugins from ZIP, manifest, or pasted JSON.
"""
from __future__ import annotations

import streamlit as st
from utils.library import STARTERS, StarterTemplate
from utils.validation import validate_artifact, validate_plugin
from utils.parsing import parse_zip, parse_manifest_file, import_summary, merge_into_plugin

# ── Page header ───────────────────────────────────────────────────────────────

st.title("Plugin Workspace")
st.caption("Design, validate, and manage your Claude Code plugin.")

# ── Session state ─────────────────────────────────────────────────────────────

_DEFAULT_PLUGIN: dict = {
    "name": "",
    "version": "0.1.0",
    "author": "",
    "description": "",
    "tags": "",
    "category": "General",
    "artifacts": {},
}

if "plugin" not in st.session_state:
    st.session_state["plugin"] = dict(_DEFAULT_PLUGIN)

plugin: dict = st.session_state["plugin"]
artifacts: dict[str, str] = plugin["artifacts"]
st.session_state["artifacts"] = artifacts  # backward-compat shim


# ── Helpers ───────────────────────────────────────────────────────────────────

def _artifact_meta(key: str) -> tuple[str, str]:
    if key.startswith("skills/"):  return "⚡", "Skill"
    if key.startswith("rules/"):   return "📏", "Rule"
    if key.startswith("hooks/"):   return "🪝", "Hook"
    if key.startswith("memory/"): return "🧠", "Memory"
    if key.endswith(".json"):      return "⚙️", "Settings"
    if key == "CLAUDE.md" or "claude-md" in key: return "📋", "CLAUDE.md"
    return "📄", "Config"


def _token_estimate(content: str) -> int:
    return max(1, len(content) // 4)


def _budget_bar(tokens: int, max_tokens: int = 8000) -> None:
    """Render a thin color-coded token budget progress bar."""
    pct = min(tokens / max_tokens, 1.0)
    if tokens < 2000:
        color = "#22c55e"   # green
    elif tokens < 8000:
        color = "#f59e0b"   # amber
    else:
        color = "#ef4444"   # red

    bar_html = (
        f'<div style="background:#e5e7eb;border-radius:3px;height:4px;margin-top:4px">'
        f'<div style="background:{color};width:{pct*100:.1f}%;height:4px;border-radius:3px"></div>'
        f'</div>'
    )
    st.markdown(bar_html, unsafe_allow_html=True)


# ── Starter template gallery ──────────────────────────────────────────────────

def _render_template_card(tpl: StarterTemplate) -> None:
    with st.container(border=True):
        st.markdown(f"### {tpl.icon} {tpl.name}")
        st.caption(tpl.description)
        n = len(tpl.artifacts)
        st.markdown(f"`{tpl.category}` · {n} artifact{'s' if n != 1 else ''}")
        if st.button("Use template", key=f"tpl_{tpl.name}", use_container_width=True):
            st.session_state["plugin"] = {
                "name": tpl.plugin_name,
                "version": "0.1.0",
                "author": "",
                "description": tpl.description,
                "tags": tpl.category.lower(),
                "category": tpl.category,
                "artifacts": dict(tpl.artifacts),
            }
            st.session_state["artifacts"] = st.session_state["plugin"]["artifacts"]
            st.rerun()


def _render_empty_state() -> None:
    tab_templates, tab_import = st.tabs(["Start from template", "Import existing plugin"])

    with tab_templates:
        st.markdown(
            "Choose a starter to pre-fill your plugin with skills, rules, and settings. "
            "Customise everything after loading."
        )
        by_category: dict[str, list[StarterTemplate]] = {}
        for tpl in STARTERS:
            by_category.setdefault(tpl.category, []).append(tpl)

        for category, templates in by_category.items():
            st.markdown(f"**{category}**")
            cols = st.columns(min(len(templates), 3))
            for col, tpl in zip(cols, templates):
                with col:
                    _render_template_card(tpl)
            st.markdown("")

    with tab_import:
        _render_import_panel()


# ── Import panel ──────────────────────────────────────────────────────────────

def _apply_imported(imported: dict, strategy: str) -> None:
    current = st.session_state["plugin"]
    merged = merge_into_plugin(current, imported, strategy=strategy)
    st.session_state["plugin"] = merged
    st.session_state["artifacts"] = merged["artifacts"]


def _render_import_panel() -> None:
    st.markdown(
        "Import an existing plugin from a ZIP archive, a `manifest.json`, "
        "or a raw JSON block. Artifacts are mapped automatically from `.claude/` paths."
    )

    source = st.radio(
        "Import source",
        ["ZIP archive (.claude/ folder or plugin bundle)", "Paste JSON (manifest or artifact map)"],
        horizontal=True,
        key="import_source",
    )

    if source.startswith("ZIP"):
        uploaded = st.file_uploader(
            "Upload ZIP",
            type=["zip"],
            key="import_zip_upload",
            help="ZIP of a .claude/ directory or a plugin bundle (with manifest.json inside).",
        )
        if uploaded:
            try:
                imported = parse_zip(uploaded.read())
                _show_import_preview(imported)
            except ValueError as e:
                st.error(str(e))

    else:
        pasted = st.text_area(
            "Paste JSON",
            height=200,
            placeholder='{"name": "my-plugin", "artifacts": {"skills/review-pr.md": "---\\n..."}}',
            key="import_paste_json",
        )
        if pasted.strip():
            try:
                import json as _json
                obj = _json.loads(pasted)
                # Detect format
                if "artifacts" in obj:
                    # Full plugin model or manifest with artifacts map
                    imported = {
                        "name": obj.get("name", ""),
                        "version": obj.get("version", "0.1.0"),
                        "author": obj.get("author", ""),
                        "description": obj.get("description", ""),
                        "category": obj.get("category", "General"),
                        "tags": ", ".join(obj.get("tags") or []) if isinstance(obj.get("tags"), list) else obj.get("tags", ""),
                        "artifacts": obj["artifacts"] if isinstance(obj["artifacts"], dict) else {},
                    }
                else:
                    # Treat as a manifest without embedded artifact content
                    imported = parse_manifest_file(pasted)
                    imported["artifacts"] = {}
                _show_import_preview(imported)
            except Exception as e:
                st.error(f"Could not parse JSON: {e}")


def _show_import_preview(imported: dict) -> None:
    st.success(import_summary(imported))

    n_artifacts = len(imported.get("artifacts", {}))
    if n_artifacts:
        with st.expander(f"Artifacts to import ({n_artifacts})"):
            for k in sorted(imported.get("artifacts", {})):
                tokens = _token_estimate(imported["artifacts"][k])
                st.markdown(f"- `{k}` (~{tokens:,} tokens)")

    has_existing = bool(st.session_state["plugin"].get("name") or
                        st.session_state["plugin"].get("artifacts"))

    if has_existing:
        strategy = st.radio(
            "Merge strategy",
            ["overlay", "fill", "replace"],
            format_func=lambda s: {
                "overlay": "Overlay — imported artifacts overwrite matching keys",
                "fill": "Fill gaps — only import keys not already staged",
                "replace": "Replace — discard current plugin and load imported",
            }[s],
            key="import_strategy",
        )
    else:
        strategy = "replace"

    if st.button("Import", type="primary", key="do_import"):
        _apply_imported(imported, strategy)
        st.success("Imported! Review your plugin below.")
        st.rerun()


# ── Active state ──────────────────────────────────────────────────────────────

def _render_identity_editor(plugin: dict) -> None:
    with st.expander("Plugin Identity", expanded=not bool(plugin.get("name"))):
        c1, c2, c3 = st.columns([2, 1, 1])
        plugin["name"]    = c1.text_input("Plugin name",  value=plugin.get("name", ""))
        plugin["version"] = c2.text_input("Version",      value=plugin.get("version", "0.1.0"))
        plugin["author"]  = c3.text_input("Author",       value=plugin.get("author", ""))

        plugin["description"] = st.text_area(
            "Description", value=plugin.get("description", ""), height=68
        )
        c4, c5 = st.columns([2, 1])
        plugin["tags"] = c4.text_input(
            "Tags (comma-separated)", value=plugin.get("tags", ""),
            placeholder="code-review, git, typescript",
        )
        _CATEGORIES = ["General", "Code Quality", "Shipping", "Debugging", "Data Science", "Security"]
        plugin["category"] = c5.selectbox(
            "Category", _CATEGORIES,
            index=_CATEGORIES.index(plugin.get("category", "General")),
        )


def _render_artifact_card(key: str, content: str) -> bool:
    """Render one artifact card with token budget bar. Returns True if deleted."""
    icon, label = _artifact_meta(key)
    tokens = _token_estimate(content)
    warnings = validate_artifact(key, content)

    from utils.validation import parse_frontmatter as _pfm
    fm, _ = _pfm(content)
    paths = fm.get("paths") or []
    load_type = "conditional" if paths else "always"

    with st.container(border=True):
        h_col, badge_col, del_col = st.columns([4, 1, 1])
        with h_col:
            st.markdown(f"**{icon} `{key}`**")
            load_label = "📍 conditional" if load_type == "conditional" else "📌 always loaded"
            st.caption(f"{label} · ~{tokens:,} tokens · {load_label}")
        with badge_col:
            if warnings:
                st.markdown(
                    f"<span style='color:#e07b39;font-size:0.8rem'>⚠ {len(warnings)}</span>",
                    unsafe_allow_html=True,
                )
        with del_col:
            if st.button("✕", key=f"del_{key}", help=f"Remove {key}"):
                return True

        # Token budget bar
        _budget_bar(tokens)

        if warnings:
            with st.expander(f"Warnings ({len(warnings)})"):
                for w in warnings:
                    st.warning(w)

    return False


def _render_artifact_grid(artifacts: dict[str, str]) -> None:
    groups: dict[str, list[str]] = {
        "Skills": [], "Rules": [], "Hooks": [],
        "Memory": [], "Settings & Config": [], "CLAUDE.md": [],
    }

    def _group(k: str) -> str:
        if k.startswith("skills/"):        return "Skills"
        if k.startswith("rules/"):         return "Rules"
        if k.startswith("hooks/"):         return "Hooks"
        if k.startswith("memory/"):        return "Memory"
        if k == "CLAUDE.md" or "claude-md" in k: return "CLAUDE.md"
        return "Settings & Config"

    for k in artifacts:
        groups[_group(k)].append(k)

    to_delete: list[str] = []

    for group_name, keys in groups.items():
        if not keys:
            continue
        st.markdown(f"**{group_name}**")
        cols = st.columns(min(len(keys), 3))
        for col, key in zip(cols, keys):
            with col:
                if _render_artifact_card(key, artifacts[key]):
                    to_delete.append(key)

    for key in to_delete:
        del artifacts[key]
    if to_delete:
        st.rerun()


def _render_plugin_warnings(plugin: dict) -> None:
    warnings = validate_plugin(plugin)
    if not warnings:
        st.success("No plugin-level issues.")
        return
    with st.expander(f"Plugin validation — {len(warnings)} issue(s)", expanded=True):
        for w in warnings:
            st.warning(w)


def _render_active_state(plugin: dict, artifacts: dict[str, str]) -> None:
    _render_identity_editor(plugin)
    st.divider()

    if not artifacts:
        st.info(
            "No artifacts yet. Use the **Builders** in the sidebar to create skills, rules, "
            "settings, and more — then stage them here."
        )
    else:
        col_grid, col_summary = st.columns([3, 1])
        with col_grid:
            st.subheader(f"Artifacts ({len(artifacts)})")
            _render_artifact_grid(artifacts)

        with col_summary:
            st.subheader("Validation")
            _render_plugin_warnings(plugin)

            always_tokens = sum(
                _token_estimate(v) for k, v in artifacts.items()
                if not __import__("utils.validation", fromlist=["parse_frontmatter"])
                .parse_frontmatter(v)[0].get("paths")
            )
            total_tokens = sum(_token_estimate(v) for v in artifacts.values())
            st.metric("Always-loaded tokens", f"~{always_tokens:,}")
            st.metric("Total tokens", f"~{total_tokens:,}")
            _budget_bar(always_tokens, max_tokens=8000)

    st.divider()

    col_import, col_reset = st.columns(2)
    with col_import:
        if st.button("📥 Import / merge plugin", use_container_width=True):
            st.session_state["show_import_panel"] = True
    with col_reset:
        if st.button("🗑 Reset workspace", type="secondary", use_container_width=True):
            st.session_state["plugin"] = dict(_DEFAULT_PLUGIN)
            st.session_state["artifacts"] = st.session_state["plugin"]["artifacts"]
            st.session_state.pop("show_import_panel", None)
            st.rerun()

    if st.session_state.get("show_import_panel"):
        with st.expander("Import / merge plugin", expanded=True):
            _render_import_panel()


# ── Main ──────────────────────────────────────────────────────────────────────

has_plugin = bool(plugin.get("name") or artifacts)

if has_plugin:
    _render_active_state(plugin, artifacts)
else:
    _render_empty_state()
