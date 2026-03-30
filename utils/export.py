"""
Utilities for exporting and downloading generated artifacts.
"""

import json
import zipfile
import io
from typing import Dict


def to_download_bytes(content: str) -> bytes:
    return content.encode("utf-8")


def build_zip(files: Dict[str, str]) -> bytes:
    """Pack multiple {filename: content} entries into an in-memory ZIP."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, content in files.items():
            zf.writestr(name, content)
    return buf.getvalue()


def pretty_json(obj: dict) -> str:
    return json.dumps(obj, indent=2)


def format_list_as_json_array(items: list[str]) -> str:
    cleaned = [i.strip() for i in items if i.strip()]
    return json.dumps(cleaned, indent=4)
