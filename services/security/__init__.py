# services/security/__init__.py
"""Security tooling services for Odysseus.

Currently wraps SkillSpector (vendored under integrations/skillspector) to scan
skills and arbitrary skill bundles for vulnerabilities and malicious patterns
before they are trusted by the agent.
"""

from .skillspector_service import (
    SkillSpectorService,
    SkillSpectorUnavailable,
    get_skillspector_service,
)

__all__ = [
    "SkillSpectorService",
    "SkillSpectorUnavailable",
    "get_skillspector_service",
]
