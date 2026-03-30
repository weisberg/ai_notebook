"""
Resolver registry — maps resolver names to generator functions.
Each resolver produces a named Markdown section for injection into skills.
"""
from __future__ import annotations
from utils.resolvers.preamble import (
    generate_preamble,
    BASE_BRANCH_DETECT,
    TEST_FAILURE_TRIAGE,
)
from utils.resolvers.analytics import (
    REPRODUCIBILITY_STANDARD,
    DATA_QUALITY_REFLEX,
    STATISTICAL_RIGOR,
    VISUALIZATION_STANDARDS,
    STAKEHOLDER_COMMUNICATION,
    DATA_GOVERNANCE,
)

RESOLVER_REGISTRY: dict[str, str | None] = {
    # Dynamic (require args)
    "PREAMBLE": None,           # call generate_preamble(tier) instead
    # Static blocks
    "BASE_BRANCH_DETECT": BASE_BRANCH_DETECT,
    "TEST_FAILURE_TRIAGE": TEST_FAILURE_TRIAGE,
    "REPRODUCIBILITY_STANDARD": REPRODUCIBILITY_STANDARD,
    "DATA_QUALITY_REFLEX": DATA_QUALITY_REFLEX,
    "STATISTICAL_RIGOR": STATISTICAL_RIGOR,
    "VISUALIZATION_STANDARDS": VISUALIZATION_STANDARDS,
    "STAKEHOLDER_COMMUNICATION": STAKEHOLDER_COMMUNICATION,
    "DATA_GOVERNANCE": DATA_GOVERNANCE,
}

RESOLVER_CATEGORIES: dict[str, list[str]] = {
    "General": ["PREAMBLE", "BASE_BRANCH_DETECT", "TEST_FAILURE_TRIAGE"],
    "Analytics": [
        "REPRODUCIBILITY_STANDARD",
        "DATA_QUALITY_REFLEX",
        "STATISTICAL_RIGOR",
        "VISUALIZATION_STANDARDS",
        "STAKEHOLDER_COMMUNICATION",
        "DATA_GOVERNANCE",
    ],
}

RESOLVER_DESCRIPTIONS: dict[str, str] = {
    "PREAMBLE": "Tier-appropriate behavior preamble (voice, completeness, proactivity)",
    "BASE_BRANCH_DETECT": "Git base branch detection instructions (main vs master vs develop)",
    "TEST_FAILURE_TRIAGE": "Test failure debugging methodology (read error, isolate, hypothesize)",
    "REPRODUCIBILITY_STANDARD": "Data reproducibility requirements (seeds, versions, data sources)",
    "DATA_QUALITY_REFLEX": "60-second data profiling checklist before any analysis",
    "STATISTICAL_RIGOR": "Effect sizes, confidence intervals, multiple comparisons handling",
    "VISUALIZATION_STANDARDS": "Chart requirements and forbidden patterns (anti-slop)",
    "STAKEHOLDER_COMMUNICATION": "Headline → recommendation → methodology → appendix structure",
    "DATA_GOVERNANCE": "Lineage, PII handling, model cards, retention policy checks",
}


def resolve(name: str, tier: int = 2) -> str:
    """Return the resolved Markdown block for a given resolver name."""
    if name == "PREAMBLE":
        return generate_preamble(tier)
    block = RESOLVER_REGISTRY.get(name)
    if block is None:
        raise ValueError(f"Unknown resolver: {name!r}")
    return block
