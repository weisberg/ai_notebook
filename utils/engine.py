"""
Skill template engine — Jinja2-based rendering with SkillContext.
Falls back gracefully when jinja2 is not installed.
"""
from __future__ import annotations
from dataclasses import dataclass, field

try:
    from jinja2 import Environment, DebugUndefined, TemplateSyntaxError
    _JINJA2_AVAILABLE = True
except ImportError:
    _JINJA2_AVAILABLE = False
    TemplateSyntaxError = Exception  # type: ignore[misc,assignment]


@dataclass
class SkillContext:
    skill_name: str = ""
    preamble_tier: int = 2
    platform: str = "none"          # snowflake | bigquery | postgres | duckdb | none
    language: str = "python"        # python | typescript | go | rust | java | none
    framework: str = "none"         # fastapi | nextjs | rails | django | none
    test_runner: str = "pytest"     # pytest | jest | vitest | go test | cargo test | none
    include_anti_slop: bool = False # inject analytics anti-slop checklist
    extra: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        d = {
            "skill_name": self.skill_name,
            "preamble_tier": self.preamble_tier,
            "platform": self.platform,
            "language": self.language,
            "framework": self.framework,
            "test_runner": self.test_runner,
            "include_anti_slop": self.include_anti_slop,
        }
        d.update(self.extra)
        return d


# ── Platform / language / framework options ──────────────────────────────────

PLATFORM_OPTIONS = ["none", "snowflake", "bigquery", "postgres", "duckdb", "mysql", "redshift"]
LANGUAGE_OPTIONS = ["python", "typescript", "javascript", "go", "rust", "java", "ruby", "none"]
FRAMEWORK_OPTIONS = ["none", "fastapi", "django", "flask", "nextjs", "react", "rails", "spring"]
TEST_RUNNER_OPTIONS = ["pytest", "jest", "vitest", "go test", "cargo test", "rspec", "junit", "none"]


def jinja2_available() -> bool:
    return _JINJA2_AVAILABLE


def render_skill(template_body: str, context: SkillContext) -> tuple[str, list[str]]:
    """
    Render a Jinja2 template body with the given context.

    Returns (rendered_output, error_list).
    On success error_list is empty. On failure rendered_output is the original template.
    """
    if not _JINJA2_AVAILABLE:
        return template_body, ["jinja2 is not installed — run `pip install jinja2` to enable the template engine"]

    errors: list[str] = []
    ctx = context.to_dict()

    # Inject preamble if requested via {{ PREAMBLE }} token
    if "{{ PREAMBLE }}" in template_body or "{{PREAMBLE}}" in template_body:
        from utils.preamble import get_preamble
        ctx["PREAMBLE"] = get_preamble(context.preamble_tier)

    try:
        env = Environment(undefined=DebugUndefined)
        tmpl = env.from_string(template_body)
        rendered = tmpl.render(**ctx)
        return rendered, []
    except TemplateSyntaxError as e:
        errors.append(f"Template syntax error at line {e.lineno}: {e.message}")
        return template_body, errors
    except Exception as e:
        errors.append(f"Render error: {e}")
        return template_body, errors


def extract_placeholders(template_body: str) -> list[str]:
    """
    Return a list of Jinja2 variable names referenced in the template.
    E.g., '{{ platform }}' → ['platform']
    """
    if not _JINJA2_AVAILABLE:
        # Naive regex fallback
        import re
        return list(dict.fromkeys(
            re.findall(r"\{\{\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\}\}", template_body)
        ))
    try:
        env = Environment(undefined=DebugUndefined)
        ast = env.parse(template_body)
        from jinja2 import meta
        return sorted(meta.find_undeclared_variables(ast))
    except Exception:
        return []
