"""
Import parsers — convert existing .claude/ directories, ZIPs, manifests,
and individual artifact files into the plugin session-state model.
"""
from __future__ import annotations
import io
import json
import os
import re
import zipfile
from utils.validation import parse_frontmatter


# ── Artifact type detection ───────────────────────────────────────────────────

def detect_artifact_key(path: str) -> str | None:
    """
    Given a file path from a .claude/ directory or ZIP, return the canonical
    artifact key (e.g. 'skills/review-pr.md'), or None if unrecognised.
    """
    # Normalise separators and strip leading path segments until .claude/ or root
    path = path.replace("\\", "/")
    # Strip leading .claude/, claude/, or project root markers
    for prefix in (".claude/", "claude/"):
        if prefix in path:
            path = path.split(prefix, 1)[1]
            break

    # Map common install paths to artifact key prefix
    for src, dst in [
        ("commands/", "skills/"),
        ("skills/",   "skills/"),
        ("rules/",    "rules/"),
        ("hooks/",    "hooks/"),
        ("memory/",   "memory/"),
    ]:
        if path.startswith(src):
            return dst + path[len(src):]

    # Top-level known files
    basename = path.split("/")[-1].lower()
    if basename in ("settings.json", "settings-preset.json"):
        return "settings.json"
    if basename == "claude.md":
        return "CLAUDE.md"
    if basename in ("manifest.json",):
        return "manifest.json"
    if basename in (".mcp.json", "mcp.json", "claude_desktop_config.json"):
        return "claude_desktop_config.json"
    if path.endswith(".md") and "/" not in path:
        return path  # root-level markdown

    return None


# ── Individual file parsers ───────────────────────────────────────────────────

def parse_skill_file(content: str) -> dict:
    """Parse a skill .md file into structured fields."""
    fm, body = parse_frontmatter(content)
    return {
        "description": str(fm.get("description", "")).strip(),
        "allowed_tools": fm.get("allowed-tools") or fm.get("allowed_tools") or [],
        "model": fm.get("model", ""),
        "body": body.strip(),
        "raw": content,
    }


def parse_rule_file(content: str) -> dict:
    """Parse a rule .md file into structured fields."""
    fm, body = parse_frontmatter(content)
    return {
        "paths": fm.get("paths") or [],
        "scope": "path-scoped" if fm.get("paths") else "unconditional",
        "body": body.strip(),
        "raw": content,
    }


def parse_settings_file(content: str) -> dict:
    """Parse a settings.json into structured fields."""
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return {}


def parse_manifest_file(content: str) -> dict:
    """Parse a manifest.json and return a partial plugin model."""
    try:
        obj = json.loads(content)
    except json.JSONDecodeError:
        return {}
    return {
        "name": obj.get("name", ""),
        "version": obj.get("version", "0.1.0"),
        "author": obj.get("author", ""),
        "description": obj.get("description", ""),
        "category": obj.get("category", "General"),
        "tags": ", ".join(obj.get("tags") or []),
    }


def parse_claude_md(content: str) -> dict:
    """
    Parse a CLAUDE.md file into {overview, sections: [{heading, body}]}.
    """
    lines = content.splitlines()
    overview_lines: list[str] = []
    sections: list[dict] = []
    current_heading = ""
    current_body: list[str] = []
    in_header = True

    for line in lines:
        if re.match(r"^#{1,3} ", line):
            if in_header:
                in_header = False
            else:
                if current_heading:
                    sections.append({"heading": current_heading, "body": "\n".join(current_body).strip()})
            current_heading = line.strip()
            current_body = []
        elif in_header:
            overview_lines.append(line)
        else:
            current_body.append(line)

    if current_heading:
        sections.append({"heading": current_heading, "body": "\n".join(current_body).strip()})

    return {
        "overview": "\n".join(overview_lines).strip(),
        "sections": sections,
        "raw": content,
    }


# ── Directory/ZIP importer ────────────────────────────────────────────────────

def parse_zip(zip_bytes: bytes) -> dict:
    """
    Parse a ZIP archive containing a .claude/ directory (or plugin bundle).
    Returns a plugin model dict with 'artifacts' populated.
    """
    artifacts: dict[str, str] = {}
    meta: dict = {}

    try:
        with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
            names = zf.namelist()
            for name in names:
                if name.endswith("/"):
                    continue  # directory entry

                try:
                    raw = zf.read(name).decode("utf-8", errors="replace")
                except Exception:
                    continue

                # Try manifest first for plugin metadata
                basename = name.split("/")[-1].lower()
                if basename == "manifest.json":
                    meta = parse_manifest_file(raw)
                    continue  # don't stage manifest as artifact

                key = detect_artifact_key(name)
                if key and key not in ("manifest.json",):
                    artifacts[key] = raw

    except zipfile.BadZipFile:
        raise ValueError("File is not a valid ZIP archive")

    plugin = {
        "name": meta.get("name", ""),
        "version": meta.get("version", "0.1.0"),
        "author": meta.get("author", ""),
        "description": meta.get("description", ""),
        "category": meta.get("category", "General"),
        "tags": meta.get("tags", ""),
        "artifacts": artifacts,
    }
    return plugin


def parse_flat_files(files: dict[str, str]) -> dict:
    """
    Parse a dict of {filename: content} into a plugin model.
    Filename can be a relative path (e.g. '.claude/commands/review-pr.md').
    """
    artifacts: dict[str, str] = {}
    meta: dict = {}

    for name, content in files.items():
        basename = name.split("/")[-1].lower()
        if basename == "manifest.json":
            meta = parse_manifest_file(content)
            continue

        key = detect_artifact_key(name)
        if key and key not in ("manifest.json",):
            artifacts[key] = content

    return {
        "name": meta.get("name", ""),
        "version": meta.get("version", "0.1.0"),
        "author": meta.get("author", ""),
        "description": meta.get("description", ""),
        "category": meta.get("category", "General"),
        "tags": meta.get("tags", ""),
        "artifacts": artifacts,
    }


# ── Merge helpers ─────────────────────────────────────────────────────────────

def merge_into_plugin(existing: dict, imported: dict, strategy: str = "overlay") -> dict:
    """
    Merge an imported plugin model into an existing one.

    strategy:
      "overlay"  — imported artifacts overwrite matching keys, new keys are added
      "fill"     — only import keys that don't exist in the current plugin
      "replace"  — replace everything (identity + artifacts)
    """
    if strategy == "replace":
        return imported

    result = dict(existing)
    result["artifacts"] = dict(existing.get("artifacts", {}))

    if strategy == "overlay":
        result["artifacts"].update(imported.get("artifacts", {}))
        # Update identity fields only if they were empty
        for field in ("name", "version", "author", "description", "category", "tags"):
            if not result.get(field) and imported.get(field):
                result[field] = imported[field]

    elif strategy == "fill":
        for k, v in imported.get("artifacts", {}).items():
            if k not in result["artifacts"]:
                result["artifacts"][k] = v

    return result


# ── Summary helper ────────────────────────────────────────────────────────────

def import_summary(plugin: dict) -> str:
    """Return a human-readable summary of what was imported."""
    artifacts = plugin.get("artifacts", {})
    counts: dict[str, int] = {}
    for k in artifacts:
        prefix = k.split("/")[0] if "/" in k else "config"
        counts[prefix] = counts.get(prefix, 0) + 1

    parts = [f"{v} {k}" for k, v in sorted(counts.items())]
    name = plugin.get("name") or "unnamed plugin"
    return f"**{name}** v{plugin.get('version', '?')} — " + ", ".join(parts) if parts else "empty plugin"
