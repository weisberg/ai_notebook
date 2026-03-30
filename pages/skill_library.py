"""
Skill Library — reference catalog of skills from the gstack ecosystem.
Browse, preview, and duplicate skills into the active plugin.
"""
from __future__ import annotations
import os
import re

import streamlit as st
from utils.validation import parse_frontmatter

st.title("Skill Library")
st.caption(
    "Reference skills derived from the gstack ecosystem. "
    "Study and adapt — duplicate any skill to open it in the Skill Builder."
)

# Ensure plugin state exists
if "plugin" not in st.session_state:
    st.session_state["plugin"] = {"name": "", "version": "0.1.0", "author": "",
                                   "description": "", "tags": "", "category": "General",
                                   "artifacts": {}}
st.session_state["artifacts"] = st.session_state["plugin"]["artifacts"]


# ── Load skills from templates/skills/ ───────────────────────────────────────

TEMPLATES_DIR = os.path.join(os.path.dirname(__file__), "..", "templates", "skills")

_SKILL_CATEGORY_MAP: dict[str, str] = {
    "eda": "Data Science",
    "experiment": "Data Science",
    "lineage": "Data Science",
    "model-card": "Data Science",
    "validate-sql": "Data Science",
    "data-quality": "Data Science",
    "regression-detect": "Data Science",
    "drift-monitor": "Data Science",
    "viz-review": "Data Science",
    "stakeholder-review": "Data Science",
    "peer-review": "Data Science",
    "privacy-audit": "Security",
    "root-cause": "Debugging",
    "methodology-review": "Planning",
    "publish": "Shipping",
}


def _load_library_skills() -> list[dict]:
    skills = []
    if not os.path.isdir(TEMPLATES_DIR):
        return skills

    for fname in sorted(os.listdir(TEMPLATES_DIR)):
        if not fname.endswith(".md"):
            continue
        slug = fname[:-3]
        path = os.path.join(TEMPLATES_DIR, fname)
        try:
            with open(path, encoding="utf-8") as f:
                raw = f.read()
        except OSError:
            continue

        fm, body = parse_frontmatter(raw)
        skills.append({
            "slug": slug,
            "filename": fname,
            "path": path,
            "raw": raw,
            "name": fm.get("name") or slug.replace("-", " ").title(),
            "description": fm.get("description") or "",
            "category": fm.get("category") or _SKILL_CATEGORY_MAP.get(slug, "General"),
            "tier": fm.get("tier"),
            "domain": fm.get("domain"),
            "allowed_tools": fm.get("allowed_tools") or fm.get("allowed-tools") or [],
            "body": body,
            "token_estimate": len(raw) // 4,
        })

    return skills


def _token_color(tokens: int) -> str:
    if tokens < 2000:
        return "green"
    if tokens < 8000:
        return "orange"
    return "red"


_LIBRARY = _load_library_skills()

# ── Sidebar filters ───────────────────────────────────────────────────────────

categories = sorted({s["category"] for s in _LIBRARY})
selected_cats = st.multiselect(
    "Filter by category",
    categories,
    default=categories,
    key="lib_cats",
)

search_query = st.text_input("Search skills", placeholder="eda, privacy, sql...", key="lib_search")

visible = [
    s for s in _LIBRARY
    if s["category"] in selected_cats
    and (
        not search_query
        or search_query.lower() in s["slug"]
        or search_query.lower() in s["name"].lower()
        or search_query.lower() in s["description"].lower()
    )
]

st.caption(f"Showing {len(visible)} of {len(_LIBRARY)} skills")
st.divider()

# ── Skill cards ───────────────────────────────────────────────────────────────

if not visible:
    st.info("No skills match the current filters.")
else:
    # Group by category
    by_cat: dict[str, list[dict]] = {}
    for s in visible:
        by_cat.setdefault(s["category"], []).append(s)

    for cat, skills in sorted(by_cat.items()):
        st.subheader(cat)

        for skill in skills:
            with st.container(border=True):
                col_info, col_meta, col_btn = st.columns([3, 1, 1])

                with col_info:
                    tier_badge = f" `T{skill['tier']}`" if skill["tier"] else ""
                    st.markdown(f"**`/{skill['slug']}`** — {skill['name']}{tier_badge}")
                    if skill["description"]:
                        st.caption(skill["description"])
                    if skill["allowed_tools"]:
                        tools_str = ", ".join(f"`{t}`" for t in skill["allowed_tools"][:5])
                        st.markdown(f"Tools: {tools_str}")

                with col_meta:
                    tokens = skill["token_estimate"]
                    color = _token_color(tokens)
                    st.markdown(
                        f"<span style='color:{color}'>~{tokens:,} tokens</span>",
                        unsafe_allow_html=True,
                    )

                with col_btn:
                    if st.button("Duplicate", key=f"dup_{skill['slug']}", use_container_width=True):
                        # Store in session state for Skill Builder to pick up
                        st.session_state["skill_import_content"] = skill["raw"]
                        st.session_state["skill_import_slug"] = skill["slug"]
                        st.success(
                            f"Loaded `/{skill['slug']}` — open the **Skill Builder** "
                            "and click 'Import' to edit it."
                        )

                with st.expander("Preview"):
                    st.code(skill["raw"], language="markdown")

        st.markdown("")

# ── Resolver reference ────────────────────────────────────────────────────────

st.divider()
st.subheader("Resolver Library")
st.caption(
    "Resolver blocks are reusable Markdown sections you can inject into any skill body "
    "using `{{ RESOLVER_NAME }}` tokens when the template engine is enabled."
)

from utils.resolvers import RESOLVER_DESCRIPTIONS, RESOLVER_CATEGORIES

for cat, names in RESOLVER_CATEGORIES.items():
    st.markdown(f"**{cat}**")
    rows = []
    for name in names:
        rows.append({"Resolver": f"`{{{{{name}}}}}`", "Description": RESOLVER_DESCRIPTIONS.get(name, "")})

    import pandas as pd
    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)
