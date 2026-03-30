"""
Export: download all staged artifacts as a ZIP.
"""

import streamlit as st
from utils.export import build_zip

st.title("Export Staged Artifacts")
st.caption("Download all artifacts you've staged across builder pages as a single ZIP file.")

artifacts: dict[str, str] = st.session_state.get("artifacts", {})

if not artifacts:
    st.info("No artifacts staged yet. Use the builder pages to create and stage artifacts.")
else:
    st.subheader(f"{len(artifacts)} staged artifact(s)")

    for filename, content in artifacts.items():
        with st.expander(filename):
            ext = filename.rsplit(".", 1)[-1] if "." in filename else "txt"
            lang = {"md": "markdown", "json": "json", "toml": "toml"}.get(ext, "text")
            st.code(content, language=lang)

            col1, col2 = st.columns([1, 5])
            with col1:
                if st.button("Remove", key=f"remove_{filename}"):
                    del st.session_state["artifacts"][filename]
                    st.rerun()

    st.divider()

    zip_bytes = build_zip(artifacts)
    st.download_button(
        label="Download all as ZIP",
        data=zip_bytes,
        file_name="agent_artifacts.zip",
        mime="application/zip",
    )

    if st.button("Clear all staged artifacts"):
        st.session_state["artifacts"] = {}
        st.rerun()
