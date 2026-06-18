# services/security/skillspector_service.py
"""Thin wrapper around the vendored SkillSpector scanner.

SkillSpector (integrations/skillspector) is a LangGraph-based security scanner
for AI agent skills. It carries a heavy dependency tree (langgraph, langchain,
yara-python, openai) that we deliberately keep OUT of the Odysseus environment.
Instead it lives in its own virtualenv under
`integrations/skillspector/.venv` and we invoke its CLI as a subprocess,
asking for `--format json` and parsing the structured result.

Run `scripts/setup_skillspector.ps1` (Windows) or `scripts/setup_skillspector.sh`
(POSIX) once to create that venv. Until then `is_available()` returns False and
every scan returns a structured "unavailable" result rather than raising.

Default mode is STATIC-ONLY (`--no-llm`): fast, fully offline, no API key. Pass
`use_llm=True` (or set ODYSSEUS_SKILLSPECTOR_USE_LLM=1) to also run the semantic
analyzers — that path needs a provider key configured for SkillSpector
(SKILLSPECTOR_PROVIDER + the matching *_API_KEY); see integrations/skillspector.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
from typing import Any, Dict, List, Optional

from src.constants import BASE_DIR

logger = logging.getLogger(__name__)

# Where the scanner is vendored, and its isolated interpreter.
INTEGRATION_DIR = os.path.join(BASE_DIR, "integrations", "skillspector")


def _truthy(val: str) -> bool:
    return str(val or "").strip().lower() in ("1", "true", "yes", "on")


class SkillSpectorUnavailable(RuntimeError):
    """Raised only by callers that opt into strict mode; the service itself
    prefers to return a structured unavailable result."""


class SkillSpectorService:
    """Locate and drive the SkillSpector CLI in its own venv."""

    # Risk score above this is the CLI's own "suspicious" threshold (exit 1).
    SUSPICIOUS_SCORE = 50

    def __init__(self, integration_dir: str = INTEGRATION_DIR):
        self.integration_dir = integration_dir
        self.default_timeout = int(os.getenv("ODYSSEUS_SKILLSPECTOR_TIMEOUT", "180"))
        self.default_use_llm = _truthy(os.getenv("ODYSSEUS_SKILLSPECTOR_USE_LLM", ""))

    # ------------------------------------------------------------------
    # Discovery
    # ------------------------------------------------------------------

    def _venv_python(self) -> Optional[str]:
        """Absolute path to the scanner's venv interpreter, or None.

        Honors ODYSSEUS_SKILLSPECTOR_PYTHON for non-standard layouts.
        """
        override = os.getenv("ODYSSEUS_SKILLSPECTOR_PYTHON", "").strip()
        if override:
            return override if os.path.isfile(override) else None
        candidates = [
            os.path.join(self.integration_dir, ".venv", "Scripts", "python.exe"),  # Windows
            os.path.join(self.integration_dir, ".venv", "bin", "python"),           # POSIX
        ]
        for c in candidates:
            if os.path.isfile(c):
                return c
        return None

    def is_available(self) -> bool:
        return self._venv_python() is not None

    def status(self) -> Dict[str, Any]:
        py = self._venv_python()
        return {
            "available": py is not None,
            "integration_dir": self.integration_dir,
            "python": py,
            "default_use_llm": self.default_use_llm,
            "hint": None if py else (
                "Run scripts/setup_skillspector.ps1 (Windows) or "
                "scripts/setup_skillspector.sh (POSIX) to install the scanner."
            ),
        }

    # ------------------------------------------------------------------
    # Scanning
    # ------------------------------------------------------------------

    async def scan_path(
        self,
        target: str,
        *,
        use_llm: Optional[bool] = None,
        timeout: Optional[int] = None,
        yara_rules_dir: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Scan a directory, file, zip, or URL. Always returns a result dict
        (never raises for an ordinary scan failure)."""
        py = self._venv_python()
        if py is None:
            return self._unavailable_result(target)

        if use_llm is None:
            use_llm = self.default_use_llm
        timeout = timeout or self.default_timeout

        # The subprocess runs with cwd=integration_dir, so a relative local path
        # would resolve against the wrong root. Make local targets absolute;
        # leave URLs (git/http/file://) untouched.
        scan_target = str(target)
        if "://" not in scan_target and os.path.exists(scan_target):
            scan_target = os.path.abspath(scan_target)

        args = [py, "-m", "skillspector.cli", "scan", scan_target, "--format", "json"]
        if not use_llm:
            args.append("--no-llm")
        if yara_rules_dir:
            args += ["--yara-rules-dir", yara_rules_dir]

        # The scanner resolves its package relative to cwd/PYTHONPATH; run it
        # from its own root so `-m skillspector.cli` and its .env resolve.
        env = dict(os.environ)
        env.setdefault("SKILLSPECTOR_LOG_LEVEL", "ERROR")

        try:
            proc = await asyncio.create_subprocess_exec(
                *args,
                cwd=self.integration_dir,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env=env,
            )
        except (OSError, ValueError) as e:
            logger.warning("SkillSpector launch failed: %s", e)
            return self._error_result(target, f"Could not launch scanner: {e}")

        try:
            stdout_b, stderr_b = await asyncio.wait_for(proc.communicate(), timeout=timeout)
        except asyncio.TimeoutError:
            try:
                proc.kill()
                await proc.wait()
            except Exception:
                pass
            return self._error_result(target, f"Scan timed out after {timeout}s")

        stdout = (stdout_b or b"").decode("utf-8", "replace")
        stderr = (stderr_b or b"").decode("utf-8", "replace")
        # Exit codes: 0 = clean, 1 = risk_score > 50 (still a valid report),
        # 2 = error. Only treat 2 (or unparseable output) as a hard failure.
        data = self._extract_json(stdout)
        if data is None:
            detail = (stderr.strip() or stdout.strip() or "no output")[:500]
            return self._error_result(target, f"Scanner produced no JSON report. {detail}")
        return self._normalize(target, data)

    async def scan_skill(
        self,
        skills_manager,
        name: str,
        *,
        owner: Optional[str] = None,
        use_llm: Optional[bool] = None,
        timeout: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Resolve a skill by name in the library and scan its whole directory
        (SKILL.md plus any scripts/references)."""
        skill_dir = self._resolve_skill_dir(skills_manager, name, owner=owner)
        if not skill_dir:
            return self._error_result(name, f"Skill {name!r} not found", kind="not_found")
        result = await self.scan_path(skill_dir, use_llm=use_llm, timeout=timeout)
        result["skill_name"] = name
        return result

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _resolve_skill_dir(skills_manager, name: str, owner: Optional[str] = None) -> Optional[str]:
        """Find the on-disk directory for a named skill, owner-scoped."""
        try:
            from services.memory.skill_format import slugify
        except Exception:
            slugify = None
        for s in skills_manager.load(owner=owner):
            if s.get("name") != name:
                continue
            # Prefer the exact path the manager recorded, if present.
            path = s.get("path")
            if path and os.path.isfile(path):
                return os.path.dirname(path)
            if slugify is not None:
                cat = slugify(s.get("category") or "general", fallback="general")
                nm = slugify(name, fallback="skill")
                cand = os.path.join(skills_manager.skills_root, cat, nm)
                if os.path.isdir(cand):
                    return cand
        return None

    @staticmethod
    def _extract_json(text: str) -> Optional[Dict[str, Any]]:
        text = (text or "").strip()
        if not text:
            return None
        try:
            obj = json.loads(text)
            return obj if isinstance(obj, dict) else None
        except Exception:
            pass
        # Be forgiving if a stray log line slipped onto stdout: grab the
        # outermost {...} span and try that.
        a, b = text.find("{"), text.rfind("}")
        if a >= 0 and b > a:
            try:
                obj = json.loads(text[a:b + 1])
                return obj if isinstance(obj, dict) else None
            except Exception:
                return None
        return None

    def _normalize(self, target: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Flatten SkillSpector's JSON report into a stable Odysseus shape."""
        risk = data.get("risk_assessment") or {}
        issues = data.get("issues") or []
        findings: List[Dict[str, Any]] = []
        for f in issues:
            if not isinstance(f, dict):
                continue
            loc = f.get("location") if isinstance(f.get("location"), dict) else {}
            findings.append({
                "rule_id": f.get("id") or f.get("rule_id"),
                "severity": f.get("severity"),
                "confidence": f.get("confidence"),
                "category": f.get("category"),
                # SkillSpector calls the human-readable text "explanation";
                # "finding" carries a short label when present.
                "message": f.get("explanation") or f.get("finding") or f.get("message") or "",
                "file": loc.get("file") or f.get("file"),
                "line": loc.get("start_line") or f.get("start_line"),
                "remediation": f.get("remediation"),
            })
        # Highest severity first for display.
        order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
        findings.sort(key=lambda x: order.get(str(x.get("severity") or "").upper(), 9))

        score = int(risk.get("score") or 0)
        return {
            "available": True,
            "ok": True,
            "target": target,
            "skill": data.get("skill") or {},
            "risk_score": score,
            "risk_severity": risk.get("severity") or "LOW",
            "risk_recommendation": risk.get("recommendation") or "SAFE",
            "suspicious": score > self.SUSPICIOUS_SCORE,
            "findings": findings,
            "finding_count": len(findings),
            "components": data.get("components") or [],
            "metadata": data.get("metadata") or {},
        }

    def _unavailable_result(self, target: str) -> Dict[str, Any]:
        return {
            "available": False,
            "ok": False,
            "target": target,
            "error": (
                "SkillSpector is not installed. Run scripts/setup_skillspector.ps1 "
                "(Windows) or scripts/setup_skillspector.sh (POSIX) first."
            ),
            "risk_score": None,
            "findings": [],
            "finding_count": 0,
        }

    def _error_result(self, target: str, message: str, kind: str = "error") -> Dict[str, Any]:
        return {
            "available": True,
            "ok": False,
            "target": target,
            "error": message,
            "error_kind": kind,
            "risk_score": None,
            "findings": [],
            "finding_count": 0,
        }


# Module-level singleton — the scanner is stateless, so one instance is fine.
_service: Optional[SkillSpectorService] = None


def get_skillspector_service() -> SkillSpectorService:
    global _service
    if _service is None:
        _service = SkillSpectorService()
    return _service
