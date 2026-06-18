"""security_tools.py — agent tool for scanning skills/bundles with SkillSpector.

Exposes `scan_skill_security`: the agent can vet a skill in the library (by name)
or any path / git URL / zip for vulnerabilities and malicious patterns before
trusting or installing it. Delegates to services.security (which runs the
vendored scanner in its own venv), so this stays a thin, dependency-free wrapper.
"""

import json
import logging

logger = logging.getLogger(__name__)

MAX_FINDINGS_SHOWN = 50


class SkillScanTool:
    async def execute(self, content: str, ctx: dict) -> dict:
        raw = (content or "").strip()
        name = ""
        target = ""
        use_llm = False

        # Accept JSON ({"name": ...} / {"target": ...} / {"use_llm": ...}) or a
        # bare token (treated as a skill name, or a path/URL if it looks like one).
        if raw.startswith("{"):
            try:
                parsed = json.loads(raw)
                if isinstance(parsed, dict):
                    name = str(parsed.get("name") or "").strip()
                    target = str(parsed.get("target") or "").strip()
                    use_llm = bool(parsed.get("use_llm", False))
            except json.JSONDecodeError:
                pass
        if not name and not target and raw:
            if any(tok in raw for tok in ("/", "\\", "://")) or raw.endswith(".zip"):
                target = raw
            else:
                name = raw

        if not name and not target:
            return {
                "output": "Error: provide a skill name, or a target path/URL/zip to scan.",
                "exit_code": 1,
            }

        try:
            from services.security import get_skillspector_service
            service = get_skillspector_service()
            if name:
                from src.constants import DATA_DIR
                from services.memory.skills import SkillsManager
                skills_manager = SkillsManager(DATA_DIR)
                result = await service.scan_skill(
                    skills_manager, name, owner=ctx.get("owner"), use_llm=use_llm
                )
            else:
                result = await service.scan_path(target, use_llm=use_llm)
        except Exception as e:
            logger.warning("SkillSpector scan failed: %s", e)
            return {"output": f"Scan error: {type(e).__name__}: {e}", "exit_code": 1}

        return {"output": self._format(result), "exit_code": 0}

    @staticmethod
    def _format(result: dict) -> str:
        if not result.get("available"):
            return f"SkillSpector unavailable: {result.get('error')}"
        if not result.get("ok"):
            return f"Scan failed: {result.get('error')}"

        score = result.get("risk_score")
        sev = result.get("risk_severity")
        rec = (result.get("risk_recommendation") or "").replace("_", " ")
        findings = result.get("findings") or []
        target = result.get("skill_name") or result.get("target")

        lines = [
            f"SkillSpector report — {target}",
            f"Risk: {score}/100 ({sev}) → {rec}",
            f"Findings: {len(findings)}",
        ]
        for f in findings[:MAX_FINDINGS_SHOWN]:
            loc = f.get("file") or ""
            if f.get("line"):
                loc = f"{loc}:{f['line']}"
            lines.append(
                f"  [{f.get('severity')}] {f.get('rule_id') or '?'} — {f.get('message')}"
                + (f" ({loc})" if loc else "")
            )
        if len(findings) > MAX_FINDINGS_SHOWN:
            lines.append(f"  ... and {len(findings) - MAX_FINDINGS_SHOWN} more")
        if not findings:
            lines.append("  No issues detected.")
        return "\n".join(lines)
