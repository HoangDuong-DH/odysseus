"""
skillspector_server.py

MCP server exposing SkillSpector — a security scanner for AI agent skills.
Lets the agent (or any MCP client) scan a skill from the library by name, or an
arbitrary path / git URL / zip, for vulnerabilities and malicious patterns
before trusting it.

Runs the vendored scanner from its own venv (see services/security) so its heavy
LangGraph/LangChain dependency tree never enters the Odysseus environment.
"""

import asyncio
import sys
from pathlib import Path

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

server = Server("skillspector")

# Late-initialized (set during first tool call).
_service = None
_skills_manager = None
_initialized = False


def _ensure_init():
    global _service, _skills_manager, _initialized
    if _initialized:
        return
    _initialized = True

    from services.security import get_skillspector_service
    _service = get_skillspector_service()

    try:
        from src.constants import DATA_DIR
        from services.memory.skills import SkillsManager
        _skills_manager = SkillsManager(DATA_DIR)
    except Exception:
        _skills_manager = None


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="scan_skill_security",
            description=(
                "Scan an AI agent skill for security vulnerabilities and malicious "
                "patterns (prompt injection, data exfiltration, privilege escalation, "
                "supply-chain risks, etc.) using SkillSpector. Provide EITHER a skill "
                "`name` from the library OR a `target` path / git URL / zip. Returns a "
                "0-100 risk score, severity, install recommendation, and findings. "
                "Static analysis runs offline with no API key; set use_llm=true for "
                "deeper semantic analysis (requires a configured provider key)."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Name of a skill in the library to scan.",
                    },
                    "target": {
                        "type": "string",
                        "description": "Path, directory, git URL, or zip to scan (alternative to name).",
                    },
                    "use_llm": {
                        "type": "boolean",
                        "description": "Run semantic LLM analyzers too (slower, needs provider key). Default false.",
                    },
                },
            },
        )
    ]


def _format_report(result: dict) -> str:
    if not result.get("available"):
        return f"⚠️ SkillSpector unavailable: {result.get('error')}"
    if not result.get("ok"):
        return f"❌ Scan failed: {result.get('error')}"

    score = result.get("risk_score")
    sev = result.get("risk_severity")
    rec = (result.get("risk_recommendation") or "").replace("_", " ")
    findings = result.get("findings") or []
    target = result.get("skill_name") or result.get("target")

    icon = {"LOW": "🟢", "MEDIUM": "🟡", "HIGH": "🟠", "CRITICAL": "🔴"}.get(str(sev).upper(), "⚪")
    lines = [
        f"{icon} SkillSpector report for: {target}",
        f"Risk score: {score}/100  ({sev})",
        f"Recommendation: {rec}",
        f"Findings: {len(findings)}",
    ]
    if findings:
        lines.append("")
        for f in findings[:40]:
            loc = f.get("file") or ""
            if f.get("line"):
                loc = f"{loc}:{f['line']}"
            rid = f.get("rule_id") or "?"
            lines.append(f"- [{f.get('severity')}] {rid} {f.get('message')}" + (f"  ({loc})" if loc else ""))
        if len(findings) > 40:
            lines.append(f"... and {len(findings) - 40} more")
    else:
        lines.append("\nNo issues detected by the configured analyzers.")
    return "\n".join(lines)


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    if name != "scan_skill_security":
        return [TextContent(type="text", text=f"Unknown tool: {name}")]

    _ensure_init()
    if _service is None:
        return [TextContent(type="text", text="Error: SkillSpector service not available")]

    skill_name = (arguments.get("name") or "").strip()
    target = (arguments.get("target") or "").strip()
    use_llm = bool(arguments.get("use_llm", False))

    if not skill_name and not target:
        return [TextContent(type="text", text="Error: provide a skill `name` or a `target` to scan.")]

    try:
        if skill_name:
            if _skills_manager is None:
                return [TextContent(type="text", text="Error: skills library not available")]
            result = await _service.scan_skill(_skills_manager, skill_name, use_llm=use_llm)
        else:
            result = await _service.scan_path(target, use_llm=use_llm)
    except Exception as e:
        return [TextContent(type="text", text=f"Error during scan: {type(e).__name__}: {e}")]

    return [TextContent(type="text", text=_format_report(result))]


async def run():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(run())
